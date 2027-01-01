#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-C2: actual 1.12.2 synthetic-only authentication through ViaProxy.

No graphical client, general-purpose client, external endpoints, external
accounts or authentication bypass. Never publish passwords, DB or raw log.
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
import uuid
import zlib

from live_stack_boot import Stack, NAME, path_args, vint, string
from live_hzl_auth import Client, Cases, FixtureError, varint, read_string, observe, joins, wait_play
from live_viaproxy_legacy import alive, old_world, old_help
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import login_frames

PROTOCOL = 340
# Independent IDs: ViaVersion v1_12to1_12_1 packet enums, unchanged by
# v1_12_1to1_12_2 except keep-alive VarInt -> signed long.
CB = dict(login=0x23, chat=0x0f, health=0x41, respawn=0x35, position=0x2f,
          chunk=0x20, disconnect=0x1a, keepalive=0x1f, combat=0x2d)
SB = dict(accept=0x00, chat=0x02, settings=0x04, keep_reply=0x0b, move=0x0e)
SETTINGS = string("en_US")+bytes([2, 0, 1, 0x7f, 1])
CASE_COUNT = 12


def policy_command(text):
    # Only generated 32 hex character fixture secrets and a harmless existing
    # Bukkit help command. No arbitrary actions or account/identity selection.
    return isinstance(text, str) and re.fullmatch(
        r"(?:register [0-9a-f]{32} [0-9a-f]{32}|login [0-9a-f]{32}|bukkit:help)", text) is not None


def compression_threshold(data):
    r = io.BytesIO(data)
    threshold = varint(r)
    if not 0 <= threshold <= 2097151 or data != vint(threshold):
        raise FixtureError("340 invalid compression threshold")
    return threshold


def login_profile(data):
    r = io.BytesIO(data)
    try:
        raw_uuid = read_string(r)
        identity = uuid.UUID(raw_uuid)
        name = read_string(r)
    except (ValueError, EOFError) as error:
        raise FixtureError("340 invalid login profile") from error
    if len(raw_uuid) != 36 or str(identity) != raw_uuid.lower() or not identity.int or name != NAME or r.read():
        raise FixtureError("340 invalid login profile")
    return identity


def keepalive_reply(data):
    if len(data) != 8:
        raise FixtureError("340 keepalive must be signed long")
    # Exact echo of the signed 64-bit payload (including negative values).
    return data


def position_reply(data, previous):
    if len(data) < 34:
        raise FixtureError("340 short teleport")
    x, y, z, yaw, pitch, flags = struct.unpack(">3d2fB", data[:33])
    values = (x, y, z, yaw, pitch)
    if flags & ~31 or not all(math.isfinite(v) for v in values):
        raise FixtureError("340 invalid teleport flags or values")
    if flags and (previous is None or len(previous) != 5):
        raise FixtureError("340 relative teleport without pose")
    pose = tuple(v+(previous[i] if flags & (1 << i) else 0.0) for i, v in enumerate(values))
    if not all(math.isfinite(v) for v in pose):
        raise FixtureError("340 nonfinite relative pose")
    r = io.BytesIO(data[33:])
    teleport = varint(r)
    # varint() returns the unsigned bit pattern of the Java signed int.
    # Both signed halves are valid; only reject beyond 32 bits or noncanonical
    # encodings. Echo the exact canonical bits (negative IDs use five bytes).
    if teleport > 0xffffffff:
        raise FixtureError("340 teleport ID exceeds 32 bits")
    if data[33:] != vint(teleport):
        raise FixtureError("340 noncanonical teleport ID")
    return pose, vint(teleport), struct.pack(">3d2fB", *pose, 1)


class Client340:
    def __init__(self, via):
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("340 fixture not ready")
        self.name = NAME
        self.protocol = PROTOCOL
        self.s = socket.create_connection(("127.0.0.1", via.port), timeout=5)
        self.s.settimeout(5)
        self.state = "login"
        self.compression = None
        self.closed = False
        self.login_completed = False
        self.play_logins = self.chunks = self.help_responses = self.keepalives = self.death_packets = self.respawns = 0
        self.position = (0., 0., 0., 0., 0.)
        self.world_proven = False
        self.negative_teleport_ids = 0
        self.trace = []
        try:
            for frame in login_frames(PROTOCOL, via.port):
                self.s.sendall(frame)
        except BaseException:
            self.s.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.s.close()
        print(f"CLIENT_340_END state={self.state} closed={self.closed} login={self.play_logins} "
              f"chunks={self.chunks} keepalives={self.keepalives} respawns={self.respawns} "
              f"deaths={self.death_packets} negative_teleport_ids={self.negative_teleport_ids}", flush=True)
        print("CLIENT_340_RX_IDS "+",".join(f"{state}:{pid}" for state, pid in self.trace), flush=True)

    def recv(self, n):
        return self.s.recv(n)

    read = Client.read

    def send(self, pid, data=b""):
        body = vint(pid)+data
        if self.compression is not None:
            body = (vint(len(body))+zlib.compress(body) if len(body)>=self.compression else b"\0"+body)
        self.s.sendall(vint(len(body))+body)

    def command(self, text):
        if not self.login_completed or self.closed or self.state != "play" or not self.play_logins:
            raise FixtureError("340 fixture not in play")
        if not policy_command(text):
            raise FixtureError("340 command not in synthetic fixture policy")
        self.send(SB["chat"], string("/"+text))

    def pump(self, duration):
        end = time.monotonic()+duration
        while time.monotonic()<end and not self.closed:
            if not select.select([self.s], [], [], min(.2, max(0, end-time.monotonic())))[0]:
                continue
            try:
                pid, r = self.read()
            except (EOFError, ConnectionResetError, BrokenPipeError):
                self.closed = True
                break
            data = r.read()
            if len(self.trace)<80:
                self.trace.append((self.state, pid))
            if self.state == "login":
                if pid == 0:
                    self.closed = True
                    break
                if pid == 1:
                    raise FixtureError("340 unexpected encryption on explicit isolated frontend")
                if pid == 3:
                    if self.compression is not None:
                        raise FixtureError("340 duplicate compression")
                    self.compression = compression_threshold(data)
                elif pid == 2:
                    login_profile(data)
                    self.state = "play"
                    self.login_completed = True
                    print("PASS CLIENT_340 login profile decoded", flush=True)
                else:
                    raise FixtureError("340 unexpected login packet")
                continue
            if pid == CB["disconnect"]:
                self.closed = True
                break
            if pid == CB["login"]:
                self.play_logins += 1
                self.send(SB["settings"], SETTINGS)
            elif pid == CB["respawn"]:
                self.respawns += 1
            elif pid == CB["chunk"] and len(data)>16:
                self.chunks += 1
            elif pid == CB["keepalive"]:
                self.send(SB["keep_reply"], keepalive_reply(data))
                self.keepalives += 1
            elif pid == CB["position"]:
                self.position, ack, move = position_reply(data, self.position)
                if varint(io.BytesIO(ack)) & 0x80000000:
                    self.negative_teleport_ids += 1
                self.send(SB["accept"], ack)
                self.send(SB["move"], move)
            elif pid == CB["health"]:
                if len(data)<4:
                    raise FixtureError("340 short health packet")
                health = struct.unpack(">f", data[:4])[0]
                if not math.isfinite(health):
                    raise FixtureError("340 nonfinite health packet")
                if health<=0:
                    self.death_packets += 1
            elif pid == CB["combat"]:
                if varint(io.BytesIO(data)) == 2:
                    self.death_packets += 1
            elif pid == CB["chat"]:
                r = io.BytesIO(data)
                msg = read_string(r)
                marker = r.read()
                if marker not in (b"\0",b"\1",b"\2"):
                    raise FixtureError("340 unexpected chat position")
                if "Help:" in msg:
                    self.help_responses += 1


def left(stack, before, seconds=10):
    end = time.monotonic()+seconds
    while time.monotonic()<end:
        if stack.logs()[0].count(NAME+" left the game")>before:
            return True
        time.sleep(.15)
    return False


def persisted(auth, profiles, password):
    return bool(auth and auth[0] and auth[0]!=password and auth[1] and auth[2]
                and len(profiles)==1 and isinstance(profiles[0][0],bytes) and len(profiles[0][0])==16
                and any(profiles[0][0]))


def normalization_markers(log):
    counts = Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b",log))
    loaded = log.count("HZLVPS_LEGACY enabled loopback fixture only")
    rejected = log.count("HZLVPS_LEGACY rejected invalid hello")
    good = loaded==1 and counts==Counter({340:3}) and rejected==0
    print(f"CLIENT_340_BRIDGE_EVIDENCE enabled={loaded} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={good}",flush=True)
    return good


def run(stack, via):
    result = Cases()
    password = secrets.token_hex(16)
    wrong = ("0" if password[0]!="0" else "1")+password[1:]
    try:
        before = joins(stack)
        with Client340(via) as c:
            waiting = wait_play(c)
            if not result.test("C340-001 actual unregistered waiting and no backend admission", waiting and joins(stack)==before and observe(stack)[0] is None):
                return False
            c.command("register "+password+" "+wrong)
            c.pump(3)
            if not result.test("C340-002 mismatched confirmation creates no account or join",
                               alive(c) and joins(stack)==before and observe(stack)[0] is None):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("register "+password+" "+password)
            world = old_world(stack,c,before,chunks,start)
            auth, profiles = observe(stack)
            if not result.test("C340-003 real registration persisted nonplaintext credential and bound profile",
                               persisted(auth,profiles,password)):
                return False
            if not result.test("C340-004 real Spigot admission, new chunks and matching backend profile",world and alive(c)):
                return False
            result.test("C340-005 real backend Bukkit help and client response",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        if not result.test("C340-006 first authenticated disconnect observed by backend",left(stack,leave_before)):
            return False
        before = joins(stack)
        with Client340(via) as c:
            waiting = wait_play(c)
            if not result.test("C340-007 registered identity reconnects to waiting, no backend join",waiting and joins(stack)==before):
                return False
            c.command("login "+wrong)
            c.pump(3)
            bad, bad_profiles = observe(stack)
            if not result.test("C340-008 actual wrong password increments failure count without admission",
                               bool(bad and bad[2]==auth[2] and bad_profiles==profiles and
                                    (bad[3] or 0)>(auth[3] or 0) and joins(stack)==before)):
                return False
        time.sleep(1)
        before = joins(stack)
        with Client340(via) as c:
            waiting = wait_play(c)
            if not result.test("C340-009 reconnect after incorrect password waits for authorization",waiting and joins(stack)==before):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            c.command("login "+password)
            world = old_world(stack,c,before,chunks,start)
            restored, restored_profiles = observe(stack)
            if not result.test("C340-010 correct password restores same identity, world chunks and clears failures",
                               bool(world and alive(c) and restored and restored[2]==auth[2] and
                                    restored_profiles==profiles and restored[3]==0)):
                return False
            result.test("C340-011 reauthenticated player receives real Bukkit help",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        result.test("C340-012 final authenticated disconnect observed by backend",left(stack,leave_before))
    except Exception as error:
        result.error("C340_EXCEPTION",error)
    finally:
        for i in range(1,CASE_COUNT+1):
            if f"C340-{i:03d}" not in result.done:
                result.block(f"C340-{i:03d} prerequisite not reached")
        print(f"AUTH_340_RESULT passed={result.passed} failed={result.failed} blocked={result.blocked}",flush=True)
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
        print("AUTH_340_STACK_FAIL "+type(error).__name__+"; unreached cases NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
