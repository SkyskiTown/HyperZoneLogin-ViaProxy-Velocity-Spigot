#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Start the exact real HZL, Velocity and original Spigot on loopback.
No public listener, no third-party jar or secret publication, no simulated auth claim.
"""
import argparse
import hashlib
import json
import pathlib
import re
import secrets
import shutil
import socket
import struct
import subprocess
import time
import uuid
import zipfile

from prepare_hzl_runtime import HZL_SHA, sha256, verify_cache

SPIGOT_SHA = "bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5"
VELOCITY_SHA = {
    "4.4.1": "b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78",
    "4.4.2": "14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d"}
OWN_VELOCITY_SHA = "cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f"
OWN_SPIGOT_SHA = "5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9"
NAME = "FixtureUser"
PEER_NAME = "FixturePeer"
def offline_uuid(name):
    return uuid.UUID(bytes=hashlib.md5(("OfflinePlayer:"+name).encode()).digest(),version=3)
UUID = offline_uuid(NAME)
PROTOCOL = 778

def check(condition, label):
    if not condition: raise RuntimeError(label)
    print("PASS " + label, flush=True)

def vint(n):
    result=bytearray()
    while n>=128: result.append((n&127)|128); n>>=7
    result.append(n); return bytes(result)

def string(s):
    b=s.encode(); return vint(len(b))+b

def exact(sock,n):
    b=bytearray()
    while len(b)<n:
        part=sock.recv(n-len(b))
        if not part: raise EOFError()
        b+=part
    return bytes(b)

def read_vint(sock):
    v=0
    for i in range(5):
        b=exact(sock,1)[0]; v|=(b&127)<<(i*7)
        if b<128: return v
    raise ValueError("long varint")

def packet(sock,body):
    sock.sendall(vint(len(body))+body)

def status(port,delay=0,timeout=5):
    with socket.create_connection(("127.0.0.1",port),timeout=timeout) as s:
        packet(s,b"\0"+vint(PROTOCOL)+string("localhost")+struct.pack(">H",port)+b"\1")
        if delay: time.sleep(delay)
        packet(s,b"\0")
        length=read_vint(s)
        if not 0<length<1048576: raise ValueError("status frame")
        if exact(s,1)!=b"\0": raise ValueError("status packet id")
        size=read_vint(s)
        if not 0<size<length: raise ValueError("status size")
        return json.loads(exact(s,size).decode())

def reserve():
    sockets=[socket.socket() for _ in range(3)]
    try:
        for s in sockets: s.bind(("127.0.0.1",0))
        return [s.getsockname()[1] for s in sockets]
    finally:
        for s in sockets: s.close()

def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s); p.chmod(0o600)

def path_args(p):
    for name in ("spigot","velocity","hzl","own_velocity","own_spigot","cache","java_home","scratch"):
        p.add_argument("--"+name.replace("_","-"),type=pathlib.Path,required=True)
    p.add_argument("--version",choices=VELOCITY_SHA,required=True)
    p.add_argument("--diagnostics",action="store_true",help="private native DEBUG logging for isolated network diagnosis")
    p.add_argument("--gameplay",action="store_true",help="allow only a second known synthetic user for concurrent gameplay fixture")
    g=p.add_mutually_exclusive_group()
    g.add_argument("--connection-debug",action="store_true",help="private loopback-only proxy JDI capture")
    g.add_argument("--backend-debug",action="store_true",help="private loopback-only backend JDI capture")

class Stack:
    def __init__(self,a):
        self.a=a
        for key,value in vars(a).items():
            if isinstance(value,pathlib.Path): setattr(a,key,value.resolve())
        self.root=a.scratch
        self.backend=self.root/"backend"; self.proxy=self.root/"proxy"
        self.processes=[]
        self.observer=None
    def connection_trace_source(self):
        """Diagnostic observer only; the normal stack and existing observer are unchanged."""
        return pathlib.Path(__file__).with_name("ConnectionTrace.java")
    def own_velocity_sha(self):
        return OWN_VELOCITY_SHA
    def own_spigot_sha(self):
        return OWN_SPIGOT_SHA
    def fixture_additions(self):
        return []
    def phase_opt_in(self):
        return False
    def start(self):
        a=self.a
        if (a.connection_debug or a.backend_debug) and not a.diagnostics: raise RuntimeError("connection debugging requires diagnostics")
        for path,expected,label in [(a.spigot,SPIGOT_SHA,"original-spigot"),(a.velocity,VELOCITY_SHA[a.version],"official-velocity"),
            (a.hzl,HZL_SHA,"official-hzl"),(a.own_velocity,self.own_velocity_sha(),"own-velocity"),(a.own_spigot,self.own_spigot_sha(),"own-spigot")]:
            check(sha256(path)==expected,"INPUT "+label+" SHA256="+expected)
        entries=verify_cache(a.hzl,a.cache)
        check(len(entries)==47,"INPUT locked HZL runtime dependencies")
        self.root.mkdir(mode=0o700,exist_ok=False)
        self.backend.mkdir(mode=0o700); self.proxy.mkdir(mode=0o700)
        self.bp,self.vp,self.lp=reserve()
        fwd=secrets.token_hex(32); adm=secrets.token_hex(32)
        b=self.backend; v=self.proxy
        (b/"plugins").mkdir(); (v/"plugins").mkdir()
        shutil.copyfile(a.own_spigot,b/"plugins/hzlvps-spigot-admission.jar")
        shutil.copyfile(a.own_velocity,v/"plugins/hzlvps-admission.jar")
        shutil.copyfile(a.hzl,v/"plugins/hyperzonelogin.jar")
        h=v/"plugins/hyperzonelogin"; libs=h/"libs"; libs.mkdir(parents=True)
        for _,file,_,_ in entries: shutil.copyfile(a.cache/file,libs/file)
        write(b/"plugins/HZLVPSAdmissionBackend/admission.conf",
              "backend=test-backend\npeer=127.0.0.1\nforwarding-key="+fwd.encode().hex()+"\nadmission-key="+adm+"\n")
        write(v/"plugins/hzlvps-admission/admission.conf",
              f"backend=test-backend\naddress=127.0.0.1\nport={self.bp}\nkey={adm}\n")
        if self.phase_opt_in():
            write(v/"plugins/hzlvps-admission/phase-compatibility.conf","isolated-loopback-only\n")
        write(v/"forwarding.secret",fwd)
        # Explicit user authorization applies only to this fresh fixture.
        write(b/"eula.txt","eula=true\n")
        write(b/"server.properties",f"""server-ip=127.0.0.1
server-port={self.bp}
online-mode=false
white-list=true
enforce-whitelist=true
enforce-secure-profile=false
level-type=minecraft:flat
# Isolate transport/authorization from hostile mobs only in the gameplay fixture.
# Production settings and guard policy are untouched.
difficulty={"peaceful" if a.gameplay else "normal"}
generate-structures=false
level-name=fixture-world
network-compression-threshold=-1
view-distance=2
simulation-distance=2
spawn-protection=0
enable-rcon=false
enable-query=false
enable-jmx-monitoring=false
enable-status=true
max-players=4
motd=Isolated fixture only
""")
        # Allow only the synthetic fixture's ordinary and HZL default mapped identities.
        fixture_names=[NAME,PEER_NAME] if a.gameplay else [NAME]
        identities=[]
        for name in fixture_names:
            mapped=uuid.UUID(bytes=hashlib.md5(("HyperZone:"+name).encode()).digest(),version=3)
            identities.extend({"uuid":str(i),"name":name} for i in (offline_uuid(name),mapped))
        write(b/"whitelist.json",json.dumps(identities)+"\n")
        write(b/"spigot.yml","settings:\n  bungeecord: false\n")
        with zipfile.ZipFile(a.velocity) as z:
            version=next(x for x in z.read("default-velocity.toml").decode().splitlines() if x.startswith("config-version = "))
        write(v/"velocity.toml",version+f'''
bind = "127.0.0.1:{self.vp}"
motd = "Isolated fixture only"
online-mode = false
force-key-authentication = false
player-info-forwarding-mode = "MODERN"
forwarding-secret-file = "forwarding.secret"
[servers]
test-backend = "127.0.0.1:{self.bp}"
try = ["test-backend"]
[forced-hosts]
"localhost" = ["test-backend"]
[advanced]
compression-threshold = -1
login-ratelimit = 0
[query]
enabled = false
''')
        write(h/"start.conf",'language = "en_us"\nready = true\n')
        write(h/"core.conf",f'''modules {{
  auth-offline = true
  auth-floodgate = false
  auth-yggd = false
  profile-skin = false
  data-merge = false
  safe = true
  helper-chat-session = true
  backend-hzlimbo = true
}}
v-server {{
  mode = "outpre"
  is-limbo-backend = true
  outpre {{
    auth-host = "127.0.0.1"
    auth-port = {self.lp}
  }}
}}
''')
        write(h/"auth-offline.conf","main {\n session { enabled = false }\n email { enabled = false }\n}\n")
        for directory in (b,v):
            write(directory/"plugins/bStats/config.txt",
                  f"enabled=false\nserverUuid={uuid.uuid4()}\nlogFailedRequests=false\nlogSentData=false\nlogResponseStatusText=false\n")
        java=str(a.java_home/"bin/java")
        jvm_options=[]
        if a.diagnostics:
            # Only this new private test tree receives the native logging file.
            # Production logging and binary artifacts remain untouched.
            logconfig=self.root/"network-diagnostic-log4j.xml"
            write(logconfig, """<?xml version="1.0" encoding="UTF-8"?>
<Configuration status="WARN">
  <Appenders>
    <Console name="SysOut" target="SYSTEM_OUT">
      <PatternLayout pattern="[%d{HH:mm:ss} %level] [%logger]: %msg%n%throwable"/>
    </Console>
    <File name="FixtureNetworkFile" fileName="network-native.log" append="false" immediateFlush="true">
      <PatternLayout pattern="[%d{HH:mm:ss} %level] [%logger]: %msg%n%throwable"/>
    </File>
  </Appenders>
  <Loggers>
    <Logger name="net.minecraft.network.Connection" level="debug"/>
    <Logger name="net.minecraft.network.PacketDecoder" level="debug"/>
    <Logger name="net.minecraft.network.PacketEncoder" level="debug"/>
    <Logger name="net.minecraft.server.network.ServerGamePacketListenerImpl" level="debug"/>
    <Logger name="com.velocitypowered.proxy.connection.MinecraftConnection" level="debug"/>
    <Logger name="com.velocitypowered.proxy.connection.backend" level="debug"/>
    <Root level="info"><AppenderRef ref="SysOut" level="info"/><AppenderRef ref="FixtureNetworkFile"/></Root>
  </Loggers>
</Configuration>
""")
            jvm_options=["-Dlog4j2.configurationFile="+str(logconfig)]
            print("DIAGNOSTIC native network DEBUG enabled in private fixture only",flush=True)
        jvm_options.extend(self.fixture_additions())
        for directory,jar,mem,extra,stop in [(b,a.spigot,"1536M",["nogui"],b"stop\n"),
                                              (v,a.velocity,"768M",[],b"end\n")]:
            with (directory/"server.raw.log").open("wb") as log:
                # The upstream decoder's own diagnostic switch is private to this
                # disposable proxy JVM. It changes reporting, not validation.
                proxy_options=["-Dvelocity.packet-decode-logging=true"] if a.diagnostics and directory == v else []
                if (a.connection_debug and directory == v) or (a.backend_debug and directory == b):
                    proxy_options.append("-agentlib:jdwp=transport=dt_socket,server=y,suspend=y,address=127.0.0.1:0")
                process=subprocess.Popen([java,"-Xms256M","-Xmx"+mem,*jvm_options,*proxy_options,"-jar",str(jar),*extra],
                  cwd=directory,stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT)
            self.processes.append((process,stop))
        if a.connection_debug or a.backend_debug:
            # The selected process is suspended before accepting connections. Attach
            # only to the OS-selected loopback debugger port in this fixture.
            debug_dir=b if a.backend_debug else v
            debug_proc=self.processes[0 if a.backend_debug else 1][0]
            deadline=time.monotonic()+15
            port=None
            while time.monotonic()<deadline:
                raw=(debug_dir/"server.raw.log").read_text(errors="replace")
                match=re.search(r"Listening for transport dt_socket at address: (\d+)",raw)
                if match:
                    port=match.group(1); break
                if debug_proc.poll() is not None: break
                time.sleep(.1)
            if not port: raise RuntimeError("private debugger failed to listen")
            with (debug_dir/"connection-trace.private.txt").open("wb") as log:
                self.observer=subprocess.Popen([java,"--add-modules","jdk.jdi",
                    str(self.connection_trace_source()),port],
                    cwd=debug_dir,stdout=log,stderr=subprocess.STDOUT)
            print("DIAGNOSTIC private JDI observer started",flush=True)
        deadline=time.monotonic()+160
        while time.monotonic()<deadline:
            if any(p.poll() is not None for p,_ in self.processes):
                code=[p.poll() for p,_ in self.processes]
                raise RuntimeError("early process exit: Spigot="+str(code[0])+", Velocity="+str(code[1]))
            bl,vl=self.logs()
            if ("HZLVPS backend guard installed before accept" in bl and "Done (" in bl
                and "Experimental admission proof responder initialized" in vl and "OfflineSubModule" in vl
                and "Using outpre waiting-area adapter" in vl and "backend-hzlimbo 已启动" in vl and "Listening on" in vl):
                break
            time.sleep(.25)
        bl,vl=self.logs()
        check("HZLVPS backend guard installed before accept" in bl and "Done (" in bl,"BOOT original Spigot guard ready")
        check("Listening on" in vl and self.processes[1][0].poll() is None,"BOOT Velocity listener ready")
        check("Experimental admission proof responder initialized" in vl,"BOOT own Velocity responder enabled")
        check("Using outpre waiting-area adapter" in vl and "OfflineSubModule" in vl and "backend-hzlimbo 已启动" in vl,
              "BOOT real HZL offline module and outpre limbo ready")
        # 'Done' can precede creation of the native ServerStatus snapshot.
        # An actual native protocol response is a separate readiness barrier.
        # Preserve every pre-ready result; do not rescue any post-ready probe.
        deadline=time.monotonic()+10
        attempts=0
        while time.monotonic()<deadline:
            if any(p.poll() is not None for p,_ in self.processes):
                raise RuntimeError("process exited during native status readiness")
            attempts+=1
            try:
                response=status(self.bp,timeout=min(1,max(.01,deadline-time.monotonic())))
                if response.get("version",{}).get("protocol")!=PROTOCOL:
                    raise RuntimeError("wrong native status protocol")
                print(f"PASS BOOT native status ready attempt={attempts}",flush=True)
                break
            except (EOFError,ConnectionRefusedError,ConnectionResetError,TimeoutError) as error:
                print(f"BOOT_STATUS_PENDING attempt={attempts} {type(error).__name__}",flush=True)
                time.sleep(.1)
        else:
            raise RuntimeError("native status readiness deadline exceeded")
    def wire(self):
        outcomes=[]
        def waiting():
            with socket.create_connection(("127.0.0.1",self.lp),timeout=5): return True
        for label, probe in [
            ("WIRE original Spigot status protocol 778",lambda: status(self.bp).get("version",{}).get("protocol")==PROTOCOL),
            ("WIRE Velocity status response",lambda: isinstance(status(self.vp).get("version"),dict)),
            ("WIRE HZL actual waiting listener reachable",waiting)]:
            try: check(probe(),label); outcomes.append(True)
            except Exception as error: print("FAIL "+label+" "+type(error).__name__,flush=True); outcomes.append(False)
        if not outcomes[0]:
            time.sleep(1)
            try: check(status(self.bp,.15).get("version",{}).get("protocol")==PROTOCOL,
                       "WIRE-RETRY original Spigot delayed status")
            except Exception as error: print("FAIL WIRE-RETRY original Spigot delayed status "+type(error).__name__,flush=True)
        return all(outcomes)
    def logs(self):
        def load(d):
            # Spigot redirects stdout after boot. Use a private file appender
            # directly in diagnostic runs, without counting duplicated log lines.
            file=d/"network-native.log"
            if self.a.diagnostics and file.is_file(): return file.read_text(errors="replace")
            return (d/"server.raw.log").read_text(errors="replace")
        return tuple(load(d) for d in (self.backend,self.proxy))
    def stop(self):
        for p,command in reversed(self.processes):
            if p.poll() is None:
                try: p.stdin.write(command); p.stdin.flush(); p.wait(timeout=25)
                except (OSError,subprocess.TimeoutExpired):
                    p.terminate()
                    try: p.wait(timeout=10)
                    except subprocess.TimeoutExpired: p.kill(); p.wait()
            print("STOP isolated process exit="+str(p.returncode),flush=True)
        if self.observer is not None:
            try: self.observer.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.observer.terminate()
                try: self.observer.wait(timeout=5)
                except subprocess.TimeoutExpired: self.observer.kill(); self.observer.wait()
            print("STOP private JDI observer exit="+str(self.observer.returncode),flush=True)

def main():
    p=argparse.ArgumentParser(); path_args(p); a=p.parse_args(); stack=Stack(a)
    try:
        stack.start()
        wire=stack.wire()
        print("BOOT_RESULT "+("PASS" if wire else "FAIL WIRE")+" (startup/status only; NOT authentication/world entry)",flush=True)
        return 0 if wire else 1
    except Exception as e:
        # Never publish raw server logs, keys, or credentials.
        print("BOOT_RESULT FAIL "+type(e).__name__+": "+str(e),flush=True)
        return 1
    finally: stack.stop()

if __name__=="__main__": raise SystemExit(main())
