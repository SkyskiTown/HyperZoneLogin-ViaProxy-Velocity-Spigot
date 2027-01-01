#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Actual isolated Spigot TCP test with a synthetic trusted proxy; NOT real HZL authentication."""
import argparse
import hashlib
import hmac
import ipaddress
import json
import pathlib
import secrets
import shutil
import socket
import struct
import subprocess
import time
import uuid

SPIGOT_SHA = "bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5"
PROTOCOL = 778  # original pinned server version.json
NAME = "FixtureUser"
UUID = uuid.UUID("11223344-5566-4788-99aa-bbccddeeff00")
ADDRESS = "198.51.100.8"
PROPS = [("fixture", "synthetic-data", None), ("tag", "another-fixture", "synthetic-signature")]
TARGET = b"test-backend"
passed = failed = 0

def vint(n):
    assert 0 <= n <= 0x7fffffff
    b = bytearray()
    while n >= 128:
        b.append((n & 127) | 128); n >>= 7
    b.append(n)
    return bytes(b)

def string(s):
    raw = s.encode("utf-8")
    return vint(len(raw)) + raw

class Reader:
    def __init__(self, data): self.data = data; self.pos = 0
    def take(self, n):
        assert 0 <= n <= len(self.data)-self.pos, "truncated packet"
        b = self.data[self.pos:self.pos+n]; self.pos += n; return b
    def varint(self):
        n = 0
        for i in range(5):
            b = self.take(1)[0]; n |= (b & 127) << (7*i)
            if b < 128: return n
        raise AssertionError("invalid VarInt")
    def string(self): return self.take(self.varint()).decode("utf-8")
    def rest(self): return self.take(len(self.data)-self.pos)

def exact(sock, n):
    out = bytearray()
    while len(out) < n:
        b = sock.recv(n-len(out))
        if not b: raise EOFError("socket closed")
        out += b
    return bytes(out)

def read_packet(sock):
    size = 0
    for i in range(3):
        b = exact(sock, 1)[0]; size |= (b & 127) << (7*i)
        if not b & 128: break
    else: raise AssertionError("invalid frame length")
    assert 0 < size <= 2097151, "invalid frame size"
    r = Reader(exact(sock, size))
    return r.varint(), r

def send(sock, packet_id, data=b""):
    body = vint(packet_id) + data
    sock.sendall(vint(len(body)) + body)

def hello(port, name=NAME, player_id=UUID, send_hello=True):
    sock = socket.create_connection(("127.0.0.1", port), timeout=8)
    sock.settimeout(8)
    try:
        send(sock, 0, vint(PROTOCOL) + string("localhost") + struct.pack(">H", port) + vint(2))
        if send_hello: send(sock, 0, string(name) + player_id.bytes)
        return sock
    except BaseException:
        sock.close(); raise

def query(sock, expected):
    packet, r = read_packet(sock)
    assert packet == 4, "custom login query required"
    transaction, channel, payload = r.varint(), r.string(), r.rest()
    assert channel == expected, "unexpected channel"
    return transaction, payload

def reply(sock, tx, data=None, flag=None):
    present = int(data is not None) if flag is None else flag
    send(sock, 2, vint(tx)+bytes([present])+(data if data is not None else b""))

def forwarding(key, name=NAME, player_id=UUID, props=PROPS):
    body = vint(1) + string(ADDRESS) + player_id.bytes + string(name) + vint(len(props))
    for name, value, signature in props:
        body += string(name) + string(value) + bytes([signature is not None])
        if signature is not None: body += string(signature)
    return hmac.new(key, body, hashlib.sha256).digest()+body

def field(s):
    raw=s.encode("utf-8"); return struct.pack(">I",len(raw))+raw

def digest():
    addr=ipaddress.ip_address(ADDRESS).packed
    body=(b"HZLVPS/admission/profile/v1\0"+struct.pack(">I",len(addr))+addr+UUID.bytes+field(NAME)
          +struct.pack(">I",len(PROPS)))
    for name,value,signature in PROPS:
        body += field(name)+field(value)+bytes([signature is not None])
        if signature is not None: body += field(signature)
    return hashlib.sha256(body).digest()

def proof(key, tx, challenge):
    assert challenge[:6] == struct.pack(">BIB",1,tx,len(TARGET)), "challenge header mismatch"
    assert len(challenge) == 6+len(TARGET)+64 and challenge[6:6+len(TARGET)] == TARGET, "challenge target mismatch"
    assert challenge[-32:] == digest(), "challenge identity digest mismatch"
    return hmac.new(key,b"HZLVPS/admission/proof/v1\0"+challenge,hashlib.sha256).digest()

def rejected(sock):
    try:
        pid, _ = read_packet(sock)
        assert pid == 0, "server did not reject login"
    except (EOFError, ConnectionResetError, BrokenPipeError):
        pass

def test(name, func):
    global passed, failed
    try:
        func(); passed += 1; print("PASS "+name, flush=True)
    except Exception as e:
        failed += 1; print("FAIL "+name+": "+type(e).__name__+": "+str(e), flush=True)

def run(args):
    global passed, failed
    jar=pathlib.Path(args.spigot).resolve()
    assert hashlib.file_digest(jar.open("rb"),"sha256").hexdigest()==SPIGOT_SHA, "original input SHA mismatch"
    root=pathlib.Path(args.scratch).resolve(); root.mkdir(mode=0o700)
    build=pathlib.Path(args.build).resolve()
    assert (build/"hzlvps-spigot-admission.jar").is_file()
    plugins=root/"plugins"; plugins.mkdir()
    shutil.copyfile(build/"hzlvps-spigot-admission.jar",plugins/"hzlvps-spigot-admission.jar")
    shutil.copyfile(build/"hzlvps-fixture-observer.jar",plugins/"hzlvps-fixture-observer.jar")
    config=plugins/"HZLVPSAdmissionBackend"; config.mkdir(mode=0o700)
    forwarding_key=secrets.token_bytes(32); admission_key=secrets.token_bytes(32)
    conf=config/"admission.conf"
    conf.write_text("backend=test-backend\npeer=127.0.0.1\nforwarding-key="+forwarding_key.hex()+"\nadmission-key="+admission_key.hex()+"\n")
    conf.chmod(0o600)
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1",0)); port=reservation.getsockname()[1]
    # User has explicitly accepted EULA for this isolated throwaway test.
    (root/"eula.txt").write_text("eula=true\n")
    (root/"server.properties").write_text(f"""server-ip=127.0.0.1
server-port={port}
online-mode=false
white-list=true
enforce-whitelist=true
enforce-secure-profile=false
level-type=minecraft:flat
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
    # Explicitly authorize only the artificial test identity in this NEW disposable world.
    # Preserve the server whitelist gate; never use or modify the owner's actual whitelist.
    (root/"whitelist.json").write_text(json.dumps([{"uuid": str(UUID), "name": NAME}]) + "\n")
    (root/"spigot.yml").write_text("settings:\n  bungeecord: false\n")
    logfile=root/"server.raw.log"
    with logfile.open("wb") as log:
        process=subprocess.Popen([str(pathlib.Path(args.java_home)/"bin/java"),"-Xms512M","-Xmx1536M","-jar",str(jar),"nogui"],
                                 cwd=root, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+150
            def logs(): return logfile.read_text(errors="replace")
            while time.monotonic()<deadline and process.poll() is None:
                content=logs()
                if "HZLVPS backend guard failed" in content: break
                if "HZLVPS backend guard installed before accept" in content and "Done (" in content: break
                time.sleep(0.25)
            content=logs()
            if process.poll() is not None or "HZLVPS backend guard installed before accept" not in content or "Done (" not in content:
                print("FAIL LIVE-000 isolated guarded server startup; inspect local diagnostic log",flush=True)
                return 1
            print("PASS LIVE-000 original pinned Spigot started with guard and isolated loopback",flush=True); passed+=1
            # Negative cases first. No real user, no production network, no actual HZL.
            def first(sock):
                tx,data=query(sock,"velocity:player_info"); assert data==b"\x01","incorrect forwarding version"
                return tx
            def second(sock):
                reply(sock,first(sock),forwarding(forwarding_key))
                return query(sock,"hzlvps:admission_v1")
            def wait_without_reply():
                with hello(port) as sock:
                    first(sock); begin=time.monotonic(); rejected(sock)
                    assert 3.5 <= time.monotonic()-begin <= 7.5,"deadline not enforced"
            def before_hello():
                with hello(port,send_hello=False) as sock:
                    send(sock,3); rejected(sock)
            def bad_forward(mutator):
                with hello(port) as sock:
                    tx=first(sock); data=forwarding(forwarding_key)
                    newtx,newdata,flag=mutator(tx,data)
                    reply(sock,newtx,newdata,flag); rejected(sock)
            def bad_proof(mutator):
                with hello(port) as sock:
                    tx,c=second(sock); data=proof(admission_key,tx,c)
                    newtx,newdata,flag=mutator(tx,data)
                    reply(sock,newtx,newdata,flag); rejected(sock)
            def replay():
                with hello(port) as one, hello(port) as two:
                    a,ac=second(one); b,bc=second(two)
                    assert ac!=bc,"challenge repeated"
                    reply(two,b,proof(admission_key,a,ac)); rejected(two)
            def success():
                baseline=logs().count("HZLVPS_FIXTURE_OBSERVED MATCH")
                with hello(port) as sock:
                    tx,c=second(sock); reply(sock,tx,proof(admission_key,tx,c))
                    pid,r=read_packet(sock); assert pid==2,"native login finished missing"
                    assert r.take(16)==UUID.bytes and r.string()==NAME,"native profile identity mismatch"
                    count=r.varint(); actual=[]
                    for _ in range(count):
                        name,value=r.string(),r.string()
                        present=r.take(1)[0]; assert present in (0,1)
                        actual.append((name,value,r.string() if present else None))
                    assert actual==PROPS,"native profile property mismatch"
                    end=time.monotonic()+3
                    while time.monotonic()<end and logs().count("HZLVPS_FIXTURE_OBSERVED MATCH")==baseline: time.sleep(0.05)
                    assert logs().count("HZLVPS_FIXTURE_OBSERVED MATCH")==baseline+1,"native prelogin IP/UUID observer mismatch"
                    assert "HZLVPS_FIXTURE_OBSERVED MISMATCH" not in logs()
                    # Stop at native login-finished: no claim of configuration/play/world entry.
            test("LIVE-001 direct client with no trusted reply times out",wait_without_reply)
            test("LIVE-002 pre-hello login acknowledgement rejected",before_hello)
            test("LIVE-003 forged forwarding signature",lambda:bad_forward(lambda t,d:(t,bytes([d[0]^1])+d[1:],1)))
            test("LIVE-004 wrong forwarding transaction",lambda:bad_forward(lambda t,d:((t+1)%0x7fffffff,d,1)))
            test("LIVE-005 signed wrong UUID",lambda:bad_forward(lambda t,d:(t,forwarding(forwarding_key,player_id=uuid.UUID(int=1)),1)))
            test("LIVE-006 signed wrong username",lambda:bad_forward(lambda t,d:(t,forwarding(forwarding_key,name="OtherName"),1)))
            test("LIVE-007 malformed response flag",lambda:bad_forward(lambda t,d:(t,d,2)))
            test("LIVE-008 signed metadata without admission proof rejected",lambda:bad_proof(lambda t,d:(t,None,0)))
            test("LIVE-009 wrong admission MAC rejected",lambda:bad_proof(lambda t,d:(t,bytes([d[0]^1])+d[1:],1)))
            test("LIVE-010 proof replay across two physical sockets rejected",replay)
            test("LIVE-011 rejected attempts never trigger native fixture prelogin",lambda:(
                None if "HZLVPS_FIXTURE_OBSERVED" not in logs() else (_ for _ in ()).throw(AssertionError("Rejected connection reached native prelogin"))))
            test("LIVE-012 synthetic signed identity reaches original native login finished; exact IP UUID and properties",success)
            print(f"SPIGOT_LIVE passed={passed} failed={failed}",flush=True)
            return int(failed!=0)
        finally:
            if process.poll() is None:
                try:
                    process.stdin.write(b"stop\n"); process.stdin.flush(); process.wait(timeout=35)
                except (OSError,subprocess.TimeoutExpired):
                    process.terminate()
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=10)
            print("Isolated server process stopped",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("spigot","java-home","build","scratch"): p.add_argument("--"+arg,required=True)
    raise SystemExit(run(p.parse_args()))
