#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Real ViaProxy-only translation fixture. No production configuration.

Offline frontend means cleartext on the loopback client-to-ViaProxy socket.
Use ONLY fresh generated synthetic credentials, never a legitimate account.
The Velocity/Spigot authority, keys and guards remain unchanged.
"""
import argparse
import json
import os
import pathlib
import socket
import struct
import subprocess
import time

from live_stack_boot import Stack, path_args, check, packet, vint, exact, read_vint, string, PROTOCOL
from live_hzl_auth import Client, FixtureError, run_auth
from prepare_hzl_runtime import sha256

VIA_SHA="d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c"
STATUS_VERSIONS=(("1.7.2",4),("1.7.10",5),("1.8.9",47),("1.9",107),("1.12.2",340),
                 ("1.13",393),("1.19.0",759),("1.20.6",766),("26.4",778),("26.4.1",779))

def read_frame(s):
    length=read_vint(s)
    if not 1<=length<=1048576: raise ValueError("bad status frame")
    return exact(s,length)

def status_ping(port,protocol):
    with socket.create_connection(("127.0.0.1",port),timeout=5) as s:
        packet(s,b"\0"+vint(protocol)+string("localhost")+struct.pack(">H",port)+b"\1")
        packet(s,b"\0")
        import io
        from live_hzl_auth import varint,read_string
        response=io.BytesIO(read_frame(s))
        if varint(response)!=0: raise ValueError("wrong status id")
        status=json.loads(read_string(response))
        if response.read(): raise ValueError("trailing status bytes")
        echo=b"\x01"+struct.pack(">q",7319000264)
        packet(s,echo)
        if read_frame(s)!=echo: raise ValueError("wrong ping response")
        data=status.get("version",{})
        if not isinstance(data,dict) or not isinstance(data.get("protocol"),int):
            raise ValueError("missing protocol")
        return data["protocol"]

class ViaFixture:
    def __init__(self,stack,jar):
        self.stack=stack; self.jar=jar.resolve()
        self.root=stack.root/"via"
        self.process=None
        self.port=None
        self.ready=False
    def extension_options(self):
        # Test-only hook; default existing fixture remains unchanged.
        return []
    def start(self,*,require_status=True):
        check(sha256(self.jar)==VIA_SHA,"INPUT official ViaProxy 3.5.1 SHA256="+VIA_SHA)
        self.root.mkdir(mode=0o700,exist_ok=False)
        with socket.socket() as s:
            s.bind(("127.0.0.1",0)); self.port=s.getsockname()[1]
        # Only the exact fresh stack's loopback listener is a target. No wildcard
        # routing, legacy passthrough, account substitution or external accounts.
        # Upstream CLI uses a generic YAML-like argument parser: numeric
        # version names such as 26.4 become Double rather than the String
        # expected by its protocol serializer. Use the official config mode
        # with explicitly quoted strings and never expose a default wildcard.
        config=self.root/"fixture.yml"
        config.write_text(f"""config-version: 2
frontend:
  bind-address: "127.0.0.1:{self.port}"
  online-mode: false
  haproxy: false
  compression-threshold: 256
  suppress-packet-errors: false
  wildcard-domain-handling: NONE
proxy:
  minecraft-account-index: -1
  bungeecord-player-info-passthrough: false
  allow-legacy-client-passthrough: false
  rewrite-handshake-packet: true
  rewrite-transfer-packets: true
  fake-accept-resource-packs: false
backend:
  address: "127.0.0.1:{self.stack.vp}"
  version: "26.4"
  auth-method: NONE
  betacraft-auth: false
  allow-beta-pinging: false
  haproxy: false
  proxy-url: ""
advanced:
  ignore-protocol-translation-errors: false
""")
        config.chmod(0o600)
        command=[str(self.stack.a.java_home/"bin/java"),"-Djava.awt.headless=true",
                 "-DskipUpdateCheck=true","-Xms128M","-Xmx768M",*self.extension_options(),"-jar",str(self.jar),
                 "config",str(config)]
        env=os.environ.copy(); env["VP_RUN_DIR"]=str(self.root)
        with (self.root/"raw.private.log").open("wb") as log:
            self.process=subprocess.Popen(command,cwd=self.root,env=env,stdin=subprocess.PIPE,
                                          stdout=log,stderr=subprocess.STDOUT)
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            if self.process.poll() is not None:
                print("FAIL VIA_PROCESS_EARLY_EXIT code="+str(self.process.returncode),flush=True)
                raise RuntimeError("ViaProxy exited before readiness")
            log=(self.root/"raw.private.log").read_text(errors="replace")
            if "Exception in thread" in log or "Failed to deserialize option" in log:
                raise RuntimeError("ViaProxy startup configuration exception")
            if "Binding proxy server to" in log and not self.ready:
                if f"Binding proxy server to 127.0.0.1:{self.port}" not in log:
                    raise RuntimeError("ViaProxy bound-address mismatch")
                try:
                    if not require_status:
                        # Listener-only preflight targets an intentionally unlistened
                        # loopback socket and sends no Minecraft packets/credentials.
                        with socket.create_connection(("127.0.0.1",self.port),timeout=1):
                            pass
                        print("PASS VIA_PREFLIGHT exact configured loopback listener",flush=True)
                        self.ready=True; return
                    reported=status_ping(self.port,PROTOCOL)
                    print(f"PASS VIA_BOOT actual loopback status/pong reported_protocol={reported}",flush=True)
                    self.ready=True; return
                except (OSError,EOFError,ValueError): pass
            time.sleep(.5)
        raise RuntimeError("ViaProxy readiness deadline")
    def client(self,name):
        if not self.ready or self.process.poll() is not None:
            raise FixtureError("ViaProxy fixture not ready")
        return Client(self.port,name,transport="isolated-viaproxy-cleartext")
    def stop(self):
        if self.process is None:return
        if self.process.poll() is None:
            try:
                self.process.stdin.write(b"stop\n"); self.process.stdin.flush()
                self.process.wait(timeout=15)
            except (OSError,subprocess.TimeoutExpired):
                self.process.terminate()
                try:self.process.wait(timeout=10)
                except subprocess.TimeoutExpired:self.process.kill(); self.process.wait()
        print("STOP ViaProxy isolated process exit="+str(self.process.returncode),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy",required=True,type=pathlib.Path)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True,
                   help="explicit consent to synthetic-only loopback frontend mechanics, not production")
    a=p.parse_args()
    if not a.diagnostics: p.error("requires private native evidence")
    stack=Stack(a); via=ViaFixture(stack,a.viaproxy)
    try:
        stack.start()
        wire=stack.wire()
        via.start()
        passed=failed=0
        for version,protocol in STATUS_VERSIONS:
            try:
                reported=status_ping(via.port,protocol)
                # Status/ping alone is not translated login or gameplay.
                print(f"PASS VIA_STATUS {version} requested_protocol={protocol} reported_protocol={reported}",flush=True)
                passed+=1
            except Exception as error:
                print(f"FAIL VIA_STATUS {version} {type(error).__name__}",flush=True); failed+=1
        print(f"VIA_STATUS_RESULT passed={passed} failed={failed}",flush=True)
        # Check that the unchanged encrypted fixture refuses plaintext before sending
        # credentials; then explicitly run the synthetic-only isolated path.
        refused=False
        try:
            with Client(via.port) as c:
                c.pump(6)
        except FixtureError as error:
            refused=str(error)=="required encryption missing"
        check(refused,"VIA security baseline encrypted-only fixture rejects cleartext before commands")
        print("LIMIT ViaProxy frontend cleartext; random synthetic credentials on loopback only",flush=True)
        auth=run_auth(stack,via.client)
        return 0 if wire and failed==0 and auth else 1
    except Exception as error:
        print("VIA_STACK_RESULT FAIL "+type(error).__name__,flush=True)
        return 1
    finally:
        via.stop(); stack.stop()
if __name__=="__main__":raise SystemExit(main())
