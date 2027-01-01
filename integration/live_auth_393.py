#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-C3: actual 1.13 credentialed synthetic fixture through isolated ViaProxy.

No external account, production data, arbitrary target, authentication bypass
or full graphical client. Only known synthetic commands are transmitted.
"""
import argparse
from collections import Counter
import io
import math
import pathlib
import re
import secrets
import select
import socket
import struct
import time

from live_stack_boot import Stack, NAME, path_args, vint, string
from live_hzl_auth import Cases, FixtureError, varint, read_string, observe, joins, wait_play
from live_viaproxy_legacy import alive, old_world, old_help
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import login_frames
from live_auth_340 import (Client340, policy_command, compression_threshold,
                           login_profile, keepalive_reply, position_reply, persisted, left)

PROTOCOL = 393
# Reviewed independent 1.13 IDs, NOT the 340 packet IDs.
CB = dict(login=0x25, chat=0x0e, health=0x44, respawn=0x38, position=0x32,
          chunk=0x22, disconnect=0x1b, keepalive=0x21, combat=0x2f)
SB = dict(accept=0x00, chat=0x02, settings=0x04, keep_reply=0x0e, move=0x11)
SETTINGS = string("en_US")+bytes([2, 0, 1, 0x7f, 1])
CASE_COUNT = 12
MAX_QUERIES = 16
MAX_QUERY_PAYLOAD = 1048576


def refused_login_query(data):
    """Refuse unsupported optional 1.13 login query; never send plugin data."""
    r = io.BytesIO(data)
    tx = varint(r)
    end = r.tell()
    if tx > 0xffffffff or data[:end] != vint(tx):
        raise FixtureError("393 invalid login query transaction ID")
    channel = read_string(r)
    if not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", channel):
        raise FixtureError("393 invalid login query channel")
    if data[end:r.tell()] != string(channel) or len(data)-r.tell() > MAX_QUERY_PAYLOAD:
        raise FixtureError("393 invalid login query framing")
    # Absent response is defined by protocol; no secret, challenge solution,
    # credential or fabricated successful response. Required plugins may reject.
    return tx, vint(tx)+b"\0"


def chat_help(data):
    r = io.BytesIO(data)
    msg = read_string(r)
    if r.read() not in (b"\0", b"\1", b"\2"):
        raise FixtureError("393 unexpected chat position")
    return "Help:" in msg


class Client393(Client340):
    """Reuse verified base frame transport only, never 340 packet dispatch.

    Login/profile/compression and pre-configuration teleport/keepalive field
    encodings are shared after independent version review. This fixture
    explicitly supplies 393 maps, initialization, every state handler and
    command output; 340's existing fixture is unchanged.
    """
    def __init__(self, via):
        # Deliberately not Client340.__init__ (which sends protocol 340 hello).
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("393 fixture not ready")
        self.name = NAME
        self.protocol = PROTOCOL
        self.s = socket.create_connection(("127.0.0.1",via.port),timeout=5)
        self.s.settimeout(5)
        self.state = "login"
        self.compression = None
        self.closed = False
        self.login_completed = False
        self.play_logins = self.chunks = self.help_responses = self.keepalives = self.death_packets = self.respawns = 0
        self.position = (0.,0.,0.,0.,0.)
        self.world_proven = False
        self.negative_teleport_ids = 0
        self.query_ids = set()
        self.trace = []
        try:
            for frame in login_frames(PROTOCOL,via.port):
                self.s.sendall(frame)
        except BaseException:
            self.s.close()
            raise

    def __exit__(self,*_):
        self.s.close()
        print(f"CLIENT_393_END state={self.state} closed={self.closed} login={self.play_logins} "
              f"chunks={self.chunks} keepalives={self.keepalives} respawns={self.respawns} "
              f"deaths={self.death_packets} negative_teleport_ids={self.negative_teleport_ids} "
              f"refused_optional_queries={len(self.query_ids)}",flush=True)
        print("CLIENT_393_RX_IDS "+",".join(f"{state}:{pid}" for state,pid in self.trace),flush=True)

    def command(self,text):
        if not self.login_completed or self.closed or self.state!="play" or not self.play_logins:
            raise FixtureError("393 fixture not in play")
        if not policy_command(text):
            raise FixtureError("393 command not in synthetic fixture policy")
        self.send(SB["chat"],string("/"+text))

    def handle_login(self,pid,data):
        if pid==0:
            self.closed=True
        elif pid==1:
            raise FixtureError("393 unexpected encryption on explicit isolated frontend")
        elif pid==2:
            login_profile(data)
            self.state="play"
            self.login_completed=True
            print("PASS CLIENT_393 login profile decoded",flush=True)
        elif pid==3:
            if self.compression is not None:
                raise FixtureError("393 duplicate compression")
            self.compression=compression_threshold(data)
        elif pid==4:
            tx,reply=refused_login_query(data)
            if len(self.query_ids)>=MAX_QUERIES or tx in self.query_ids:
                raise FixtureError("393 excessive or duplicate login query")
            self.query_ids.add(tx)
            self.send(2,reply)
        else:
            raise FixtureError("393 unexpected login packet")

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
            self.position,ack,move=position_reply(data,self.position)
            if varint(io.BytesIO(ack)) & 0x80000000:
                self.negative_teleport_ids+=1
            self.send(SB["accept"],ack)
            self.send(SB["move"],move)
        elif pid==CB["health"]:
            if len(data)<4:
                raise FixtureError("393 short health packet")
            health=struct.unpack(">f",data[:4])[0]
            if not math.isfinite(health):
                raise FixtureError("393 nonfinite health packet")
            if health<=0:
                self.death_packets+=1
        elif pid==CB["combat"]:
            if varint(io.BytesIO(data))==2:
                self.death_packets+=1
        elif pid==CB["chat"]:
            if chat_help(data):
                self.help_responses+=1
        # The client does not render or claim to understand other play packets,
        # including the new 1.13 command tree, tags, chunks or inventories.

    def pump(self,duration):
        end=time.monotonic()+duration
        while time.monotonic()<end and not self.closed:
            if not select.select([self.s],[],[],min(.2,max(0,end-time.monotonic())))[0]:
                continue
            try:
                pid,r=self.read()
            except (EOFError,ConnectionResetError,BrokenPipeError):
                self.closed=True
                break
            data=r.read()
            if len(self.trace)<80:
                self.trace.append((self.state,pid))
            if self.state=="login":
                self.handle_login(pid,data)
            else:
                self.handle_play(pid,data)


def normalization_markers(log):
    counts=Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b",log))
    loaded=log.count("HZLVPS_LEGACY enabled loopback fixture only")
    rejected=log.count("HZLVPS_LEGACY rejected invalid hello")
    good=loaded==1 and counts==Counter({393:3}) and rejected==0
    print(f"CLIENT_393_BRIDGE_EVIDENCE enabled={loaded} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={good}",flush=True)
    return good


def run(stack, via):
    result = Cases()
    password = secrets.token_hex(16)
    wrong = ("0" if password[0]!="0" else "1")+password[1:]
    try:
        before = joins(stack)
        with Client393(via) as c:
            waiting = wait_play(c)
            if not result.test("C393-001 actual unregistered waiting and no backend admission", waiting and joins(stack)==before and observe(stack)[0] is None):
                return False
            c.command("register "+password+" "+wrong)
            c.pump(3)
            if not result.test("C393-002 mismatched confirmation creates no account or join",
                               alive(c) and joins(stack)==before and observe(stack)[0] is None):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("register "+password+" "+password)
            world = old_world(stack,c,before,chunks,start)
            auth, profiles = observe(stack)
            if not result.test("C393-003 real registration persisted nonplaintext credential and bound profile",
                               persisted(auth,profiles,password)):
                return False
            if not result.test("C393-004 real Spigot admission, new chunks and matching backend profile",world and alive(c)):
                return False
            result.test("C393-005 real backend Bukkit help and client response",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        if not result.test("C393-006 first authenticated disconnect observed by backend",left(stack,leave_before)):
            return False
        before = joins(stack)
        with Client393(via) as c:
            waiting = wait_play(c)
            if not result.test("C393-007 registered identity reconnects to waiting, no backend join",waiting and joins(stack)==before):
                return False
            c.command("login "+wrong)
            c.pump(3)
            bad, bad_profiles = observe(stack)
            if not result.test("C393-008 actual wrong password increments failure count without admission",
                               bool(bad and bad[2]==auth[2] and bad_profiles==profiles and
                                    (bad[3] or 0)>(auth[3] or 0) and joins(stack)==before)):
                return False
        time.sleep(1)
        before = joins(stack)
        with Client393(via) as c:
            waiting = wait_play(c)
            if not result.test("C393-009 reconnect after incorrect password waits for authorization",waiting and joins(stack)==before):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("login "+password)
            world = old_world(stack,c,before,chunks,start)
            restored, restored_profiles = observe(stack)
            if not result.test("C393-010 correct password restores same identity, world chunks and clears failures",
                               bool(world and alive(c) and restored and restored[2]==auth[2] and
                                    restored_profiles==profiles and restored[3]==0)):
                return False
            result.test("C393-011 reauthenticated player receives real Bukkit help",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        result.test("C393-012 final authenticated disconnect observed by backend",left(stack,leave_before))
    except Exception as error:
        result.error("C393_EXCEPTION",error)
    finally:
        for i in range(1,CASE_COUNT+1):
            if f"C393-{i:03d}" not in result.done:
                result.block(f"C393-{i:03d} prerequisite not reached")
        print(f"AUTH_393_RESULT passed={result.passed} failed={result.failed} blocked={result.blocked}",flush=True)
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
        print("AUTH_393_STACK_FAIL "+type(error).__name__+"; unreached cases NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
