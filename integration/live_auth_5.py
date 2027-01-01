#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-C4: actual 1.7.10 credentialed synthetic loopback fixture.

No external target, accounts, authentication bypass, or graphical client.
Only the fixed synthetic identity and approved command policy are used.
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
import zlib

from live_stack_boot import Stack, NAME, path_args, vint, string
from live_hzl_auth import Cases, FixtureError, read_string, observe, joins, wait_play
from live_viaproxy_legacy import alive, old_world, old_help
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import login_frames
from live_auth_340 import Client340, login_profile, policy_command, persisted, left
from live_auth_393 import Client393

PROTOCOL = 5
# Independently verified in ViaRewind 4.2.1; never reuse modern play IDs.
CB = dict(keepalive=0x00, login=0x01, chat=0x02, health=0x06, respawn=0x07,
          position=0x08, chunk=0x21, bulk=0x26, disconnect=0x40)
SB = dict(keep_reply=0x00, chat=0x01, move=0x06, settings=0x15)
SETTINGS = string("en_US")+bytes([2,0,1,0,1])
EYE_OFFSET = struct.unpack(">f",struct.pack(">f",1.62))[0]
CASE_COUNT = 12
MAX_BULK_COLUMNS = 256
MAX_INFLATED = 64*1024*1024


def keepalive_reply(data):
    if len(data)!=4:
        raise FixtureError("5 keepalive must be signed int")
    return data


def position_reply(data):
    if len(data)!=33:
        raise FixtureError("5 invalid absolute position length")
    x,eye,z,yaw,pitch,ground=struct.unpack(">3d2fB",data)
    feet=eye-EYE_OFFSET
    if ground not in (0,1) or not all(math.isfinite(v) for v in (x,eye,feet,z,yaw,pitch)):
        raise FixtureError("5 invalid absolute position")
    # 1.7 has no teleport-ID packet. Clientbound Y is eye height;
    # serverbound order is X, feet Y, head Y, Z, yaw, pitch, on-ground.
    return (x,feet,z,yaw,pitch),struct.pack(">4d2fB",x,feet,eye,z,yaw,pitch,ground)


def chat_help(data):
    r=io.BytesIO(data)
    msg=read_string(r)
    if r.read():
        raise FixtureError("5 unexpected chat suffix")
    return "Help:" in msg


def column_size(mask,add,sky,biomes):
    if add & ~mask:
        raise FixtureError("5 invalid additional section mask")
    return mask.bit_count()*(8192+2048*sky)+add.bit_count()*2048+256*biomes


def inflate_length(data,allowed):
    limit=max(allowed)
    if not 0<=limit<=MAX_INFLATED or not data:
        raise FixtureError("5 invalid compressed chunk bound")
    try:
        dec=zlib.decompressobj()
        size=len(dec.decompress(data,limit+1))
    except zlib.error as error:
        raise FixtureError("5 invalid compressed chunk stream") from error
    if size not in allowed or not dec.eof or dec.unused_data or dec.unconsumed_tail:
        raise FixtureError("5 invalid compressed chunk length")
    return size


def single_columns(data):
    if len(data)<17:
        raise FixtureError("5 short chunk header")
    _,_,full,mask,add,size=struct.unpack(">iiBHHi",data[:17])
    if full not in (0,1) or size!=len(data)-17 or size<=0:
        raise FixtureError("5 invalid chunk header")
    allowed={column_size(mask,add,sky,full) for sky in (False,True)}
    # For a full empty/unload column permit the valid empty payload too;
    # never count this packet as loaded terrain.
    if not mask and full:
        allowed.add(0)
    inflate_length(data[17:],allowed)
    return int(bool(mask))


def bulk_columns(data):
    if len(data)<7:
        raise FixtureError("5 short bulk header")
    count,size,sky=struct.unpack(">hiB",data[:7])
    if not 1<=count<=MAX_BULK_COLUMNS or sky not in (0,1) or size<=0 or len(data)!=7+size+12*count:
        raise FixtureError("5 invalid bulk header")
    total=columns=0
    for _,_,mask,add in struct.iter_unpack(">iiHH",data[7+size:]):
        total+=column_size(mask,add,sky,True)
        columns+=bool(mask)
    inflate_length(data[7:7+size],{total})
    return columns


class Client5(Client340):
    # Transport and bounded receive loop are own previously verified code.
    # No 340/393 login or play dispatch reused.
    pump=Client393.pump

    def __init__(self,via):
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("5 fixture not ready")
        self.name=NAME
        self.protocol=PROTOCOL
        self.s=socket.create_connection(("127.0.0.1",via.port),timeout=5)
        self.s.settimeout(5)
        self.state="login"
        self.compression=None
        self.closed=self.login_completed=self.world_proven=False
        self.play_logins=self.chunks=self.help_responses=self.keepalives=self.death_packets=self.respawns=0
        self.positions=0
        self.position=(0.,0.,0.,0.,0.)
        self.trace=[]
        try:
            for frame in login_frames(PROTOCOL,via.port):
                self.s.sendall(frame)
        except BaseException:
            self.s.close()
            raise

    def __exit__(self,*_):
        self.s.close()
        print(f"CLIENT_5_END state={self.state} closed={self.closed} login={self.play_logins} "
              f"chunks={self.chunks} keepalives={self.keepalives} respawns={self.respawns} "
              f"deaths={self.death_packets} positions={self.positions}",flush=True)
        print("CLIENT_5_RX_IDS "+",".join(f"{state}:{pid}" for state,pid in self.trace),flush=True)

    def send(self,pid,data=b""):
        if self.compression is not None:
            raise FixtureError("5 compression is not supported")
        body=vint(pid)+data
        self.s.sendall(vint(len(body))+body)

    def command(self,text):
        if not self.login_completed or self.closed or self.state!="play" or not self.play_logins:
            raise FixtureError("5 fixture not in play")
        if not policy_command(text):
            raise FixtureError("5 command not in synthetic fixture policy")
        self.send(SB["chat"],string("/"+text))

    def handle_login(self,pid,data):
        if pid==0:
            self.closed=True
        elif pid==2:
            login_profile(data)
            self.state="play"
            self.login_completed=True
            print("PASS CLIENT_5 login profile decoded",flush=True)
        else:
            # Protocol 5 has neither compression nor optional plugin query.
            # Encryption is unexpected in the explicitly isolated frontend.
            raise FixtureError("5 unexpected login packet")

    def handle_play(self,pid,data):
        if pid==CB["disconnect"]:
            self.closed=True
        elif pid==CB["login"]:
            self.play_logins+=1
            self.send(SB["settings"],SETTINGS)
        elif pid==CB["respawn"]:
            self.respawns+=1
        elif pid==CB["chunk"]:
            self.chunks+=single_columns(data)
        elif pid==CB["bulk"]:
            self.chunks+=bulk_columns(data)
        elif pid==CB["keepalive"]:
            self.send(SB["keep_reply"],keepalive_reply(data))
            self.keepalives+=1
        elif pid==CB["position"]:
            self.position,move=position_reply(data)
            self.send(SB["move"],move)
            self.positions+=1
        elif pid==CB["health"]:
            if len(data)!=10:
                raise FixtureError("5 invalid health length")
            health,_,saturation=struct.unpack(">fhf",data)
            if not math.isfinite(health) or not math.isfinite(saturation):
                raise FixtureError("5 nonfinite health")
            if health<=0:
                self.death_packets+=1
        elif pid==CB["chat"]:
            if chat_help(data):
                self.help_responses+=1
        # No full renderer, entity, inventory, combat or physics claim.


def normalization_markers(log):
    counts=Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b",log))
    loaded=log.count("HZLVPS_LEGACY enabled loopback fixture only")
    rejected=log.count("HZLVPS_LEGACY rejected invalid hello")
    good=loaded==1 and counts==Counter({5:3}) and rejected==0
    print(f"CLIENT_5_BRIDGE_EVIDENCE enabled={loaded} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={good}",flush=True)
    return good


def run(stack, via):
    result = Cases()
    password = secrets.token_hex(16)
    wrong = ("0" if password[0]!="0" else "1")+password[1:]
    try:
        before = joins(stack)
        with Client5(via) as c:
            waiting = wait_play(c)
            if not result.test("C5-001 actual unregistered waiting and no backend admission", waiting and joins(stack)==before and observe(stack)[0] is None):
                return False
            c.command("register "+password+" "+wrong)
            c.pump(3)
            if not result.test("C5-002 mismatched confirmation creates no account or join",
                               alive(c) and joins(stack)==before and observe(stack)[0] is None):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("register "+password+" "+password)
            world = old_world(stack,c,before,chunks,start)
            auth, profiles = observe(stack)
            if not result.test("C5-003 real registration persisted nonplaintext credential and bound profile",
                               persisted(auth,profiles,password)):
                return False
            if not result.test("C5-004 real Spigot admission, new chunks and matching backend profile",world and alive(c)):
                return False
            result.test("C5-005 real backend Bukkit help and client response",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        if not result.test("C5-006 first authenticated disconnect observed by backend",left(stack,leave_before)):
            return False
        before = joins(stack)
        with Client5(via) as c:
            waiting = wait_play(c)
            if not result.test("C5-007 registered identity reconnects to waiting, no backend join",waiting and joins(stack)==before):
                return False
            c.command("login "+wrong)
            c.pump(3)
            bad, bad_profiles = observe(stack)
            if not result.test("C5-008 actual wrong password increments failure count without admission",
                               bool(bad and bad[2]==auth[2] and bad_profiles==profiles and
                                    (bad[3] or 0)>(auth[3] or 0) and joins(stack)==before)):
                return False
        time.sleep(1)
        before = joins(stack)
        with Client5(via) as c:
            waiting = wait_play(c)
            if not result.test("C5-009 reconnect after incorrect password waits for authorization",waiting and joins(stack)==before):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("login "+password)
            world = old_world(stack,c,before,chunks,start)
            restored, restored_profiles = observe(stack)
            if not result.test("C5-010 correct password restores same identity, world chunks and clears failures",
                               bool(world and alive(c) and restored and restored[2]==auth[2] and
                                    restored_profiles==profiles and restored[3]==0)):
                return False
            result.test("C5-011 reauthenticated player receives real Bukkit help",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        result.test("C5-012 final authenticated disconnect observed by backend",left(stack,leave_before))
    except Exception as error:
        result.error("C5_EXCEPTION",error)
    finally:
        for i in range(1,CASE_COUNT+1):
            if f"C5-{i:03d}" not in result.done:
                result.block(f"C5-{i:03d} prerequisite not reached")
        print(f"AUTH_5_RESULT passed={result.passed} failed={result.failed} blocked={result.blocked}",flush=True)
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
        print("AUTH_5_STACK_FAIL "+type(error).__name__+"; unreached cases NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
