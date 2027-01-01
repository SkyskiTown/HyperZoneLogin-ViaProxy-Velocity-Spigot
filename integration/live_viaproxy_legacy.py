#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Synthetic 1.8.9 / 1.9 protocol fixtures through official ViaProxy.

Does not implement a graphical client, all gameplay, or the pre-Netty adapter.
Credentials are generated here, used only in the private loopback fixture, and
never logged. No upstream binaries or production configurations are modified.
"""
import argparse
import io
import math
import secrets
import select
import socket
import struct
import time
import uuid
import zlib

from live_stack_boot import Stack, NAME, PEER_NAME, path_args, vint, string, exact, read_vint
from live_hzl_auth import Client, Cases, FixtureError, varint, read_string, observe, joins, wait_play, wait_game
from live_viaproxy import ViaFixture

# IDs independently checked against the 3.5.1 bundled ViaVersion
# v1_8to1_9 packet enums; the native backend is still protocol 778.
LEGACY = {
  47: dict(login=1, chat=2, health=6, respawn=7, position=8, chunk=(0x21,0x26),
           disconnect=0x40, keepalive=0, keep_reply=0, chat_tx=1, settings=0x15,
           move=6, combat=0x42, accept=None),
  107:dict(login=0x23, chat=0x0f, health=0x3e, respawn=0x33,position=0x2e,
           chunk=(0x20,), disconnect=0x1a, keepalive=0x1f, keep_reply=0x0b,
           chat_tx=2, settings=4, move=0x0d, combat=0x2c, accept=0),
}

def old_pose(data,prior,protocol):
    if len(data)<33:raise FixtureError("legacy short pose")
    r=io.BytesIO(data)
    x,y,z,yaw,pitch,flags=struct.unpack(">3d2fB",r.read(33))
    if flags&~31 or not all(math.isfinite(v) for v in (x,y,z,yaw,pitch)):
        raise FixtureError("legacy invalid pose")
    pose=tuple(v+(prior[i] if flags&(1<<i) else 0.0) for i,v in enumerate((x,y,z,yaw,pitch)))
    if not all(math.isfinite(v) for v in pose):raise FixtureError("legacy nonfinite pose")
    teleport=varint(r) if protocol==107 else None
    if r.read():raise FixtureError("legacy trailing pose")
    return pose,teleport

class LegacyClient:
    def __init__(self,via,protocol,name=NAME):
        if protocol not in LEGACY or name not in (NAME,PEER_NAME) or not via.ready:
            raise FixtureError("unexpected legacy fixture")
        self.protocol=protocol; self.ids=LEGACY[protocol]; self.name=name
        self.s=socket.create_connection(("127.0.0.1",via.port),timeout=5)
        self.s.settimeout(5);self.state="login";self.closed=False
        self.compression=None;self.login_completed=False;self.play_logins=0
        self.chunks=0;self.help_responses=0;self.keepalives=0;self.death_packets=0;self.respawns=0
        self.position=(0.,0.,0.,0.,0.);self.trace=[];self.world_proven=False
        self.send(0,vint(protocol)+string("localhost")+struct.pack(">H",via.port)+b"\2")
        self.send(0,string(name))
    def __enter__(self):return self
    def __exit__(self,*_):
        print(f"LEGACY_END protocol={self.protocol} name={self.name} state={self.state} closed={self.closed} logins={self.play_logins} chunks={self.chunks} respawns={self.respawns} keepalives={self.keepalives} deaths={self.death_packets}",flush=True)
        print("LEGACY_RX_IDS "+",".join(f"{s}:{p}" for s,p in self.trace),flush=True)
        self.s.close()
    def send(self,pid,data=b""):
        # No outgoing data, lengths, command text or account data is logged.
        body=vint(pid)+data
        if self.compression is not None:body=vint(len(body))+zlib.compress(body) if len(body)>=self.compression else b"\0"+body
        self.s.sendall(vint(len(body))+body)
    def recv(self,n):return self.s.recv(n)
    read=Client.read
    def pump(self,duration):
        deadline=time.monotonic()+duration
        while time.monotonic()<deadline and not self.closed:
            if not select.select([self.s],[],[],min(.2,max(0,deadline-time.monotonic())))[0]:continue
            try:pid,r=self.read()
            except (EOFError,ConnectionResetError,BrokenPipeError):self.closed=True;break
            data=r.read()
            if len(self.trace)<80:self.trace.append((self.state,pid))
            if self.state=="login":
                if pid==0:self.closed=True;break
                if pid==1:raise FixtureError("explicit isolated old frontend unexpectedly requested encryption")
                if pid==3:
                    threshold=varint(io.BytesIO(data))
                    if not 0<=threshold<=2097151:raise FixtureError("legacy invalid compression threshold")
                    self.compression=threshold
                elif pid==2:
                    r=io.BytesIO(data); identity=uuid.UUID(read_string(r)); name=read_string(r)
                    if name!=self.name or r.read() or identity.int==0:raise FixtureError("legacy bad login profile")
                    self.state="play";self.login_completed=True
                    print(f"PASS LEGACY_LOGIN_PROFILE protocol={self.protocol} synthetic={self.name}",flush=True)
                else:raise FixtureError("legacy unexpected login packet")
            else:
                ids=self.ids
                if pid==ids["disconnect"]:self.closed=True;break
                elif pid==ids["login"]:
                    self.play_logins+=1
                    settings=string("en_US")+bytes([2,0,1,0x7f])
                    if self.protocol==107:settings+=b"\1"
                    self.send(ids["settings"],settings)
                elif pid==ids["respawn"]:self.respawns+=1
                elif pid in ids["chunk"] and len(data)>16:self.chunks+=1
                elif pid==ids["keepalive"]:
                    r=io.BytesIO(data);value=varint(r)
                    if r.read():raise FixtureError("legacy invalid keepalive")
                    self.send(ids["keep_reply"],vint(value));self.keepalives+=1
                elif pid==ids["position"]:
                    self.position,teleport=old_pose(data,self.position,self.protocol)
                    if teleport is not None:self.send(ids["accept"],vint(teleport))
                    self.send(ids["move"],struct.pack(">3d2fB",*self.position,1))
                elif pid==ids["health"]:
                    if len(data)<4:raise FixtureError("legacy invalid health")
                    if struct.unpack(">f",data[:4])[0]<=0:self.death_packets+=1
                elif pid==ids["combat"]:
                    if varint(io.BytesIO(data))==2:self.death_packets+=1
                elif pid==ids["chat"]:
                    try: msg=read_string(io.BytesIO(data))
                    except (EOFError,ValueError):raise FixtureError("legacy invalid chat")
                    if "Help:" in msg:self.help_responses+=1
    def command(self,command):
        if not self.login_completed or self.closed or self.state!="play" or not self.play_logins:
            raise FixtureError("legacy not in play state")
        self.send(self.ids["chat_tx"],string("/"+command))

def alive(c):
    return c.state=="play" and not c.closed and c.death_packets==0

def old_world(stack,c,before,old_chunks,log_start,others=()):
    end=time.monotonic()+22;stable=None
    while time.monotonic()<end and alive(c):
        c.pump(.25)
        for other in others:other.pump(.15)
        _,profiles=observe(stack,c.name)
        native=stack.logs()[0][log_start:]
        expected=(str(uuid.UUID(bytes=profiles[0][0])) if len(profiles)==1 and
                  isinstance(profiles[0][0],bytes) and len(profiles[0][0])==16 else None)
        if joins(stack,c.name)>before and c.chunks>old_chunks and expected and ("UUID of player "+c.name+" is "+expected) in native:
            if stable is None:stable=time.monotonic()
            elif time.monotonic()-stable>=4:
                c.world_proven=True;return alive(c)
        else:stable=None
    return False

def old_help(stack,c,others=()):
    if not c.world_proven or not alive(c):return False
    marker=c.name+" issued server command: /bukkit:help"
    count=stack.logs()[0].count(marker);chat=c.help_responses
    c.command("bukkit:help");end=time.monotonic()+7
    while time.monotonic()<end and alive(c):
        c.pump(.25)
        for other in others:other.pump(.15)
        if stack.logs()[0].count(marker)>count and c.help_responses>chat:return True
    return False

def run(stack,via):
    results=Cases()
    password=secrets.token_hex(16);peer_password=secrets.token_hex(16)
    original=None
    try:
        with Client(stack.vp) as c:
            if wait_play(c):
                c.command("register "+password+" "+password)
                if wait_game(c,stack,0):
                    original,profile=observe(stack)
        if not results.test("LEG-001 native encrypted account registration establishes identity",bool(original and profile)):
            return False
        time.sleep(1)
        before=joins(stack)
        with LegacyClient(via,47) as c:
            waiting=wait_play(c)
            results.test("LEG-002 1.8.9 real translated waiting play and no backend admission",waiting and joins(stack)==before)
            if waiting:
                c.command("login "+secrets.token_hex(16));c.pump(3)
                after,_=observe(stack)
                results.test("LEG-003 1.8.9 wrong password rejected by actual HZL",bool(after and joins(stack)==before and (after[3] or 0)>(original[3] or 0)))
        time.sleep(1)
        before=joins(stack)
        with LegacyClient(via,47) as c:
            waiting=wait_play(c)
            if not results.test("LEG-004 1.8.9 reconnect waits for authorization",waiting and joins(stack)==before):return False
            old=c.chunks;log_start=len(stack.logs()[0]);c.command("login "+password)
            world=old_world(stack,c,before,old,log_start)
            auth,newprofile=observe(stack)
            if not results.test("LEG-005 1.8.9 translated correct login, native join/chunks and same account/UUID",
                                bool(world and auth and auth[2]==original[2] and newprofile==profile and auth[3]==0)):return False
            results.test("LEG-006 1.8.9 real Bukkit command through ViaProxy",old_help(stack,c))
            with LegacyClient(via,107,PEER_NAME) as peer:
                before_peer=joins(stack,PEER_NAME)
                waiting=wait_play(peer,others=(c,));auth_peer,_=observe(stack,PEER_NAME)
                if not results.test("LEG-007 1.9 distinct unregistered peer waits while 1.8.9 plays",waiting and auth_peer is None and joins(stack,PEER_NAME)==before_peer and alive(c)):return False
                old=peer.chunks;log_start=len(stack.logs()[0]);peer.command("register "+peer_password+" "+peer_password)
                world=old_world(stack,peer,before_peer,old,log_start,others=(c,))
                auth_peer,peer_profile=observe(stack,PEER_NAME)
                if not results.test("LEG-008 1.9 registration, native join/chunks, distinct identity",bool(world and alive(c) and auth_peer and auth_peer[0] and auth_peer[0]!=peer_password and peer_profile and auth_peer[2]!=original[2] and peer_profile!=profile)):return False
                ka=(c.keepalives,peer.keepalives);start=time.monotonic()
                while time.monotonic()-start<45 and alive(c) and alive(peer):c.pump(.25);peer.pump(.25)
                elapsed=time.monotonic()-start
                print(f"LEGACY_CONCURRENT seconds={elapsed:.2f} primary_keepalives={c.keepalives-ka[0]} peer_keepalives={peer.keepalives-ka[1]} primary_deaths={c.death_packets} peer_deaths={peer.death_packets}",flush=True)
                results.test("LEG-009 mixed 1.8.9 and 1.9 alive for 45 seconds with keepalives",elapsed>=45 and alive(c) and alive(peer) and c.keepalives>ka[0] and peer.keepalives>ka[1])
                results.test("LEG-010 both old clients receive actual Bukkit help",old_help(stack,c,(peer,)) and old_help(stack,peer,(c,)))
            c.pump(4)
            results.test("LEG-011 1.9 exits without breaking 1.8.9",PEER_NAME+" left the game" in stack.logs()[0] and old_help(stack,c))
    except Exception as error:results.error("LEG exception",error)
    finally:
        for i in range(1,12):
            if f"LEG-{i:03d}" not in results.done:results.block(f"LEG-{i:03d} prerequisite not reached")
        print(f"LEGACY_RESULT passed={results.passed} failed={results.failed} blocked={results.blocked}",flush=True)
    return results.failed==0 and results.blocked==0

def main():
    p=argparse.ArgumentParser(description=__doc__);path_args(p)
    import pathlib
    p.add_argument("--viaproxy",type=pathlib.Path,required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.gameplay or not a.diagnostics:p.error("explicit private gameplay/diagnostics fixture required")
    stack=Stack(a);via=ViaFixture(stack,a.viaproxy)
    try:
        stack.start();via.start()
        return 0 if run(stack,via) else 1
    except Exception as e:
        print("LEGACY_STACK_RESULT FAIL "+type(e).__name__,flush=True);return 1
    finally:via.stop();stack.stop()
if __name__=="__main__":raise SystemExit(main())
