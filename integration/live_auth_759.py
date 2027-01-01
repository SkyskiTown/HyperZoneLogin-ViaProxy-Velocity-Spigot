#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-C5: actual 1.19.0 synthetic authentication via isolated ViaProxy.

Only fixed local fixture identity and commands; no external accounts,
signatures, profile keys, public endpoints or authentication bypass.
"""
import argparse
from collections import Counter
import io
import math
import pathlib
import re
import secrets
import socket
import struct
import time
import uuid

from live_stack_boot import Stack, NAME, path_args, vint, string
from live_hzl_auth import Cases, FixtureError, varint, read_string, observe, joins, wait_play
from live_viaproxy_legacy import alive, old_world, old_help
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import login_frames
from live_auth_340 import policy_command, compression_threshold, keepalive_reply, position_reply, persisted, left
from live_auth_393 import Client393, refused_login_query, MAX_QUERIES

PROTOCOL=759
CB=dict(login=0x23,chat=0x5f,health=0x52,respawn=0x3b,position=0x36,
        chunk=0x1f,disconnect=0x17,keepalive=0x1e,combat_kill=0x33)
SB=dict(accept=0,command=0x03,settings=0x07,keep_reply=0x11,move=0x14)
SETTINGS=string("en_US")+bytes([2,0,1,0x7f,1,0,1])
CASE_COUNT=12
MAX_PROPERTIES=32


def canonical_varint(r):
    start=r.tell()
    n=varint(r)
    if n>0xffffffff or r.getvalue()[start:r.tell()]!=vint(n):
        raise FixtureError("759 invalid VarInt")
    return n


def profile_759(data):
    r=io.BytesIO(data)
    try:
        identity=uuid.UUID(bytes=r.read(16))
        name=read_string(r)
        count=canonical_varint(r)
        if not identity.int or name!=NAME or count>MAX_PROPERTIES:
            raise FixtureError("759 invalid login profile")
        for _ in range(count):
            key=read_string(r)
            read_string(r)
            flag=r.read(1)
            if not key or flag not in (b"\0",b"\1"):
                raise FixtureError("759 invalid property")
            if flag==b"\1":
                read_string(r)
        if r.read():
            raise FixtureError("759 unexpected profile suffix")
    except (EOFError,ValueError) as error:
        raise FixtureError("759 invalid login profile") from error
    return identity


def unsigned_command(text,timestamp,salt):
    # A synthetic offline client has no profile signing key. An absent
    # argument signature list and false preview are explicit, not forged.
    if not policy_command(text) or not 0<timestamp<2**63 or not 0<=salt<2**64:
        raise FixtureError("759 command outside fixture policy")
    return string(text)+struct.pack(">qQ",timestamp,salt)+b"\0\0"


def position_759(data,previous):
    if len(data)<35 or data[-1] not in (0,1):
        raise FixtureError("759 invalid dismount flag or teleport length")
    return position_reply(data[:-1],previous)


def chat_help(data):
    r=io.BytesIO(data)
    message=read_string(r)
    kind=canonical_varint(r)
    if kind not in (0,1,2) or r.read():
        raise FixtureError("759 invalid system chat")
    return "Help:" in message and kind!=2


def health_759(data):
    r=io.BytesIO(data)
    if len(data)<9:
        raise FixtureError("759 short health")
    health=struct.unpack(">f",r.read(4))[0]
    food=canonical_varint(r)
    saturation=r.read(4)
    if len(saturation)!=4 or r.read() or food>20 or not math.isfinite(health) or not math.isfinite(struct.unpack(">f",saturation)[0]):
        raise FixtureError("759 invalid health")
    return health


class Client759(Client393):
    # Only use own verified transport, receive loop, context manager entry.
    def __init__(self,via):
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("759 fixture not ready")
        self.name=NAME
        self.protocol=PROTOCOL
        self.s=socket.create_connection(("127.0.0.1",via.port),timeout=5)
        self.s.settimeout(5)
        self.state="login"
        self.compression=None
        self.closed=self.login_completed=self.world_proven=False
        self.play_logins=self.chunks=self.help_responses=self.keepalives=self.death_packets=self.respawns=0
        self.position=(0.,0.,0.,0.,0.)
        self.negative_teleport_ids=0
        self.query_ids=set()
        self.trace=[]
        try:
            for frame in login_frames(PROTOCOL,via.port):
                self.s.sendall(frame)
        except BaseException:
            self.s.close()
            raise

    def __exit__(self,*_):
        self.s.close()
        print(f"CLIENT_759_END state={self.state} closed={self.closed} login={self.play_logins} "
              f"chunks={self.chunks} keepalives={self.keepalives} respawns={self.respawns} "
              f"deaths={self.death_packets} negative_teleport_ids={self.negative_teleport_ids} "
              f"refused_optional_queries={len(self.query_ids)}",flush=True)
        print("CLIENT_759_RX_IDS "+",".join(f"{state}:{pid}" for state,pid in self.trace),flush=True)

    def command(self,text):
        if not self.login_completed or self.closed or self.state!="play" or not self.play_logins:
            raise FixtureError("759 fixture not in play")
        self.send(SB["command"],unsigned_command(text,time.time_ns()//1_000_000,secrets.randbits(64)))

    def handle_login(self,pid,data):
        if pid==0:
            self.closed=True
        elif pid==1:
            raise FixtureError("759 unexpected encryption in explicit isolated frontend")
        elif pid==2:
            profile_759(data)
            self.state="play"
            self.login_completed=True
            print("PASS CLIENT_759 login profile decoded",flush=True)
        elif pid==3:
            if self.compression is not None:
                raise FixtureError("759 duplicate compression")
            self.compression=compression_threshold(data)
        elif pid==4:
            tx,reply=refused_login_query(data)
            if tx in self.query_ids or len(self.query_ids)>=MAX_QUERIES:
                raise FixtureError("759 duplicate or excessive login query")
            self.query_ids.add(tx)
            self.send(2,reply)
        else:
            raise FixtureError("759 unexpected login packet")

    def handle_play(self,pid,data):
        if pid==CB["disconnect"]:
            self.closed=True
        elif pid==CB["login"]:
            self.play_logins+=1
            self.send(SB["settings"],SETTINGS)
        elif pid==CB["respawn"]:
            self.respawns+=1
        elif pid==CB["chunk"] and len(data)>16:
            self.chunks+=1
        elif pid==CB["keepalive"]:
            self.send(SB["keep_reply"],keepalive_reply(data))
            self.keepalives+=1
        elif pid==CB["position"]:
            self.position,ack,move=position_759(data,self.position)
            if varint(io.BytesIO(ack))&0x80000000:
                self.negative_teleport_ids+=1
            self.send(SB["accept"],ack)
            self.send(SB["move"],move)
        elif pid==CB["health"]:
            if health_759(data)<=0:
                self.death_packets+=1
        elif pid==CB["combat_kill"]:
            self.death_packets+=1
        elif pid==CB["chat"]:
            if chat_help(data):
                self.help_responses+=1
        # No signed player-chat, rendering, inventory, or full gameplay claim.

def normalization_markers(log):
    counts=Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b",log))
    loaded=log.count("HZLVPS_LEGACY enabled loopback fixture only")
    rejected=log.count("HZLVPS_LEGACY rejected invalid hello")
    good=loaded==1 and counts==Counter({759:3}) and rejected==0
    print(f"CLIENT_759_BRIDGE_EVIDENCE enabled={loaded} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={good}",flush=True)
    return good


def run(stack, via):
    result = Cases()
    password = secrets.token_hex(16)
    wrong = ("0" if password[0]!="0" else "1")+password[1:]
    try:
        before = joins(stack)
        with Client759(via) as c:
            waiting = wait_play(c)
            if not result.test("C759-001 actual unregistered waiting and no backend admission", waiting and joins(stack)==before and observe(stack)[0] is None):
                return False
            c.command("register "+password+" "+wrong)
            c.pump(3)
            if not result.test("C759-002 mismatched confirmation creates no account or join",
                               alive(c) and joins(stack)==before and observe(stack)[0] is None):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("register "+password+" "+password)
            world = old_world(stack,c,before,chunks,start)
            auth, profiles = observe(stack)
            if not result.test("C759-003 real registration persisted nonplaintext credential and bound profile",
                               persisted(auth,profiles,password)):
                return False
            if not result.test("C759-004 real Spigot admission, new chunks and matching backend profile",world and alive(c)):
                return False
            result.test("C759-005 real backend Bukkit help and client response",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        if not result.test("C759-006 first authenticated disconnect observed by backend",left(stack,leave_before)):
            return False
        before = joins(stack)
        with Client759(via) as c:
            waiting = wait_play(c)
            if not result.test("C759-007 registered identity reconnects to waiting, no backend join",waiting and joins(stack)==before):
                return False
            c.command("login "+wrong)
            c.pump(3)
            bad, bad_profiles = observe(stack)
            if not result.test("C759-008 actual wrong password increments failure count without admission",
                               bool(bad and bad[2]==auth[2] and bad_profiles==profiles and
                                    (bad[3] or 0)>(auth[3] or 0) and joins(stack)==before)):
                return False
        time.sleep(1)
        before = joins(stack)
        with Client759(via) as c:
            waiting = wait_play(c)
            if not result.test("C759-009 reconnect after incorrect password waits for authorization",waiting and joins(stack)==before):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("login "+password)
            world = old_world(stack,c,before,chunks,start)
            restored, restored_profiles = observe(stack)
            if not result.test("C759-010 correct password restores same identity, world chunks and clears failures",
                               bool(world and alive(c) and restored and restored[2]==auth[2] and
                                    restored_profiles==profiles and restored[3]==0)):
                return False
            result.test("C759-011 reauthenticated player receives real Bukkit help",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        result.test("C759-012 final authenticated disconnect observed by backend",left(stack,leave_before))
    except Exception as error:
        result.error("C759_EXCEPTION",error)
    finally:
        for i in range(1,CASE_COUNT+1):
            if f"C759-{i:03d}" not in result.done:
                result.block(f"C759-{i:03d} prerequisite not reached")
        print(f"AUTH_759_RESULT passed={result.passed} failed={result.failed} blocked={result.blocked}",flush=True)
    return result.failed==0 and result.blocked==0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy",type=pathlib.Path,required=True)
    p.add_argument("--bridge",type=pathlib.Path,required=True)
    p.add_argument("--bridge-sha",required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("requires authorized isolated gameplay diagnostics only")
    if not re.fullmatch(r"[0-9a-f]{64}",a.bridge_sha):
        p.error("requires exact published own artifact hash")
    stack = Stack(a)
    via = BridgeFixture(stack,a.viaproxy,a.bridge,a.bridge_sha)
    try:
        stack.start()
        via.start()
        ok = run(stack,via)
        marker_ok = normalization_markers((via.root/"raw.private.log").read_text(errors="replace"))
        return 0 if ok and marker_ok else 1
    except Exception as error:
        print("AUTH_759_STACK_FAIL "+type(error).__name__+"; unreached cases NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
