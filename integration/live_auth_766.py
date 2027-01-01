#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-C6: selected 1.20.6 authentication/gameplay in an isolated loopback stack.

Explicit synthetic offline frontend only. No external accounts, profile keys,
signed chat, resource-pack downloads, transfer, production listeners or bypass.
"""
import argparse
from collections import Counter
import io
import pathlib
import re
import secrets
import select
import socket
import struct
import time
import uuid

from live_stack_boot import Stack, NAME, path_args, vint, string
from live_hzl_auth import Cases, FixtureError, varint, read_string, observe, joins, wait_play
from live_viaproxy_legacy import alive, old_help
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import login_frames
from live_auth_340 import Client340, policy_command, compression_threshold, keepalive_reply, position_reply, persisted, left
from live_auth_393 import refused_login_query, MAX_QUERIES
from live_auth_759 import canonical_varint, profile_759, health_759

PROTOCOL=766
CB=dict(batch_end=0x0c,batch_start=0x0d,cookie=0x16,disconnect=0x1d,keepalive=0x26,
        chunk=0x27,login=0x2b,ping=0x35,combat_kill=0x3c,position=0x40,
        resource_pack=0x46,respawn=0x47,health=0x5d,reconfigure=0x69,
        store_cookie=0x6b,chat=0x6c,transfer=0x73)
SB=dict(accept=0,command=4,batch_reply=8,settings=0x0a,reconfigure=0x0c,
        cookie=0x11,keep_reply=0x18,move=0x1b,pong=0x27)
CONFIG_CB=dict(cookie=0,custom_payload=1,disconnect=2,finish=3,keepalive=4,ping=5,
               reset_chat=6,registry=7,resource_pop=8,resource_push=9,
               store_cookie=10,transfer=11,features=12,tags=13,packs=14)
CONFIG_SB=dict(settings=0,cookie=1,finish=3,keep_reply=4,pong=5,packs=7)
SETTINGS=string("en_US")+bytes([2,0,1,0x7f,1,0,1])
CASE_COUNT=12


def profile_766(data):
    if not data or data[-1] not in (0,1):
        raise FixtureError("766 missing strict error-handling boolean")
    identity=profile_759(data[:-1])  # same UUID/name/properties; no modern session ID
    return identity,bool(data[-1])


def unsigned_command(text):
    if not policy_command(text):
        raise FixtureError("766 command outside synthetic fixture policy")
    # Distinct unsigned packet introduced in 1.20.5; no timestamp/signature.
    return string(text)


def exact_read(r,n):
    if not 0<=n<=1048576:
        raise FixtureError("766 NBT/resource bounds")
    b=r.read(n)
    if len(b)!=n:
        raise FixtureError("766 truncated payload")
    return b


def canonical_string(r):
    n=canonical_varint(r)
    if n>32767:
        raise FixtureError("766 string length")
    return exact_read(r,n).decode("utf-8")


def empty_cookie(data):
    r=io.BytesIO(data)
    key=canonical_string(r)
    if r.read() or not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+",key):
        raise FixtureError("766 invalid cookie key")
    return string(key)+b"\0"


def known_packs(data):
    r=io.BytesIO(data)
    count=canonical_varint(r)
    if count>256:
        raise FixtureError("766 excessive known packs")
    for _ in range(count):
        for _ in range(3):
            if not canonical_string(r):
                raise FixtureError("766 empty known-pack field")
    if r.read():
        raise FixtureError("766 trailing known packs")
    # Zero cached packs: request full registry contents, no invented opt-in.
    return b"\0"


def int_echo(data):
    if len(data)!=4:
        raise FixtureError("766 ping must be signed int")
    return data


def batch_reply(data):
    r=io.BytesIO(data)
    n=canonical_varint(r)
    if n>8192 or r.read():
        raise FixtureError("766 invalid chunk batch size")
    return struct.pack(">f",8.0)


def system_chat_text(data, *, evidence=None):
    """Decode bounded anonymous network NBT chat; ignore non-visible metadata.

    Java modified UTF-8 permits the two-byte NUL and surrogate code units.
    Do not interpret arbitrary NBT bytes as a successful command response.
    """
    if len(data)>1048576:
        raise FixtureError("766 oversized system chat")
    r=io.BytesIO(data)
    nodes=0
    def read_u8():
        return exact_read(r,1)[0]
    def text():
        n=struct.unpack(">H",exact_read(r,2))[0]
        return exact_read(r,n).replace(b"\xc0\x80",b"\0").decode("utf-8","surrogatepass")
    def length():
        n=struct.unpack(">i",exact_read(r,4))[0]
        if not 0<=n<=65536:
            raise FixtureError("766 NBT collection length")
        return n
    def payload(tag,depth):
        nonlocal nodes
        nodes+=1
        if nodes>16384 or depth>32:
            raise FixtureError("766 NBT nesting bound")
        if tag in (1,2,3,4,5,6):
            exact_read(r,{1:1,2:2,3:4,4:8,5:4,6:8}[tag])
            return None
        if tag==8:
            return text()
        if tag in (7,11,12):
            exact_read(r,length()*{7:1,11:4,12:8}[tag])
            return None
        if tag==9:
            child,n=read_u8(),length()
            if child>12 or (child==0 and n):
                raise FixtureError("766 invalid NBT list")
            return [payload(child,depth+1) for _ in range(n)]
        if tag==10:
            result={}
            while (child:=read_u8())!=0:
                name=text()
                if name in result:
                    raise FixtureError("766 duplicate NBT field")
                result[name]=payload(child,depth+1)
            return result
        raise FixtureError("766 unsupported NBT tag")
    component=payload(read_u8(),0)
    overlay=r.read(1)
    if overlay not in (b"\0",b"\1") or r.read():
        raise FixtureError("766 invalid system chat overlay or suffix")
    def visible(value):
        if isinstance(value,str):
            return value
        if isinstance(value,list):
            return "".join(visible(v) for v in value)
        if isinstance(value,dict):
            # Pinned Velocity ComponentHolder wraps heterogeneous non-compound
            # list elements in a singleton compound whose key is the empty
            # string. Its deserializer maps that key to the component text.
            # Only decode exactly that container, on the visible traversal;
            # never treat an empty key in arbitrary metadata as visible text.
            if set(value)=={""} and isinstance(value[""],(str,list)):
                if evidence is not None:
                    evidence["wrapped_visible"] += 1
                return visible(value[""])
            # No hover/click/insertion metadata may satisfy the assertion.
            return visible(value.get("text"))+visible(value.get("extra"))
        return ""
    return visible(component) if overlay==b"\0" else ""


def system_help(data):
    return "Help:" in system_chat_text(data)


class Client766(Client340):
    """Share only established VarInt/compression transport; own packet dispatch."""
    def __init__(self,via):
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("766 fixture not ready")
        self.name=NAME
        self.protocol=PROTOCOL
        self.s=socket.create_connection(("127.0.0.1",via.port),timeout=5)
        self.s.settimeout(5)
        self.state="login"
        self.compression=None
        self.closed=self.login_completed=self.world_proven=False
        self.play_logins=self.chunks=self.help_responses=self.keepalives=self.death_packets=self.respawns=0
        self.reconfigurations=self.config_completions=self.registries=self.known_pack_requests=0
        self.chunk_batches=self.batch_starts=self.negative_teleport_ids=self.cookie_requests=0
        self.last_chunk_cycle=-1
        self.position=(0.,0.,0.,0.,0.)
        self.strict_error=None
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
        print(f"CLIENT_766_END state={self.state} closed={self.closed} logins={self.play_logins} "
              f"configs={self.config_completions} reconfigurations={self.reconfigurations} "
              f"registry_packets={self.registries} known_packs={self.known_pack_requests} "
              f"chunks={self.chunks} batch_starts={self.batch_starts} batch_replies={self.chunk_batches} "
              f"keepalives={self.keepalives} deaths={self.death_packets} "
              f"negative_teleport_ids={self.negative_teleport_ids} login_queries={len(self.query_ids)} "
              f"cookie_requests={self.cookie_requests}",flush=True)
        print("CLIENT_766_RX_IDS "+",".join(f"{s}:{p}" for s,p in self.trace),flush=True)

    def command(self,text):
        if not self.login_completed or self.closed or self.state!="play" or not self.play_logins:
            raise FixtureError("766 fixture not in play")
        self.send(SB["command"],unsigned_command(text))

    def refuse_cookie(self,reply_id,data):
        if self.cookie_requests>=64:
            raise FixtureError("766 excessive cookie requests")
        response=empty_cookie(data)
        self.cookie_requests+=1
        self.send(reply_id,response)

    def begin_config(self):
        self.state="config"
        self.send(CONFIG_SB["settings"],SETTINGS)

    def handle_login(self,pid,data):
        if pid==0:
            self.closed=True
        elif pid==1:
            raise FixtureError("766 unexpected encryption on explicit isolated frontend")
        elif pid==2:
            if self.login_completed:
                raise FixtureError("766 duplicate login success")
            _,self.strict_error=profile_766(data)
            self.login_completed=True
            self.send(3)
            self.begin_config()
            print("PASS CLIENT_766 login profile and strict handling decoded; configuration entered",flush=True)
        elif pid==3:
            if self.compression is not None:
                raise FixtureError("766 duplicate compression")
            self.compression=compression_threshold(data)
        elif pid==4:
            tx,reply=refused_login_query(data)
            if tx in self.query_ids or len(self.query_ids)>=MAX_QUERIES:
                raise FixtureError("766 duplicate or excessive login query")
            self.query_ids.add(tx)
            self.send(2,reply)
        elif pid==5:
            self.refuse_cookie(4,data)
        else:
            raise FixtureError("766 unexpected login packet")

    def handle_config(self,pid,data):
        if pid==CONFIG_CB["disconnect"]:
            self.closed=True
        elif pid==CONFIG_CB["cookie"]:
            self.refuse_cookie(CONFIG_SB["cookie"],data)
        elif pid==CONFIG_CB["finish"]:
            if data or not self.login_completed or self.config_completions!=self.reconfigurations:
                raise FixtureError("766 invalid configuration finish")
            self.send(CONFIG_SB["finish"])
            self.config_completions+=1
            self.state="play"
        elif pid==CONFIG_CB["keepalive"]:
            self.send(CONFIG_SB["keep_reply"],keepalive_reply(data))
            self.keepalives+=1
        elif pid==CONFIG_CB["ping"]:
            self.send(CONFIG_SB["pong"],int_echo(data))
        elif pid==CONFIG_CB["packs"]:
            self.send(CONFIG_SB["packs"],known_packs(data))
            self.known_pack_requests+=1
        elif pid==CONFIG_CB["registry"]:
            # Count receipt only; not decoded registry/rendering evidence.
            r=io.BytesIO(data)
            key=canonical_string(r)
            if not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+",key):
                raise FixtureError("766 invalid registry identifier")
            canonical_varint(r)
            self.registries+=1
        elif pid in (CONFIG_CB["transfer"],CONFIG_CB["resource_push"]):
            raise FixtureError("766 external transfer or resource pack outside fixture")
        elif pid not in (CONFIG_CB["custom_payload"],CONFIG_CB["reset_chat"],CONFIG_CB["resource_pop"],
                         CONFIG_CB["store_cookie"],CONFIG_CB["features"],CONFIG_CB["tags"]):
            raise FixtureError("766 unknown configuration packet")
        # Never store cookies or reply with unrequested plugin data.

    def handle_play(self,pid,data):
        if pid==CB["disconnect"]:
            self.closed=True
        elif pid==CB["login"]:
            self.play_logins+=1
        elif pid==CB["reconfigure"]:
            if data or self.config_completions!=self.reconfigurations+1:
                raise FixtureError("766 invalid play reconfiguration")
            self.send(SB["reconfigure"])
            self.reconfigurations+=1
            self.begin_config()
        elif pid==CB["respawn"]:
            self.respawns+=1
        elif pid==CB["chunk"] and len(data)>16:
            self.chunks+=1
            self.last_chunk_cycle=self.reconfigurations
        elif pid==CB["batch_start"]:
            if data:
                raise FixtureError("766 invalid batch start")
            self.batch_starts+=1
        elif pid==CB["batch_end"]:
            self.send(SB["batch_reply"],batch_reply(data))
            self.chunk_batches+=1
        elif pid==CB["keepalive"]:
            self.send(SB["keep_reply"],keepalive_reply(data))
            self.keepalives+=1
        elif pid==CB["ping"]:
            self.send(SB["pong"],int_echo(data))
        elif pid==CB["position"]:
            self.position,ack,move=position_reply(data,self.position)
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
            if system_help(data):
                self.help_responses+=1
        elif pid==CB["cookie"]:
            self.refuse_cookie(SB["cookie"],data)
        elif pid in (CB["transfer"],CB["resource_pack"]):
            raise FixtureError("766 external transfer or resource pack outside fixture")
        # No signed player chat, inventory handling, cookie persistence or rendering.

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
            if len(self.trace)<160:
                self.trace.append((self.state,pid))
            if self.state=="login":
                self.handle_login(pid,data)
            elif self.state=="config":
                self.handle_config(pid,data)
            elif self.state=="play":
                self.handle_play(pid,data)
            else:
                raise FixtureError("766 unknown state")


def world_766(stack,c,before,old_chunks,log_start,old_cycle,old_batches):
    end=time.monotonic()+25
    stable=None
    while time.monotonic()<end and not c.closed and c.death_packets==0:
        c.pump(.25)
        _,profiles=observe(stack,c.name)
        expected=(str(uuid.UUID(bytes=profiles[0][0])) if len(profiles)==1 and
                  isinstance(profiles[0][0],bytes) and len(profiles[0][0])==16 else None)
        if (alive(c) and joins(stack,c.name)>before and expected
                and "UUID of player "+c.name+" is "+expected in stack.logs()[0][log_start:]
                and c.reconfigurations>old_cycle and c.config_completions==c.reconfigurations+1
                and c.chunks>old_chunks and c.last_chunk_cycle>old_cycle and c.chunk_batches>old_batches):
            if stable is None:
                stable=time.monotonic()
            elif time.monotonic()-stable>=4:
                c.world_proven=True
                return alive(c)
        else:
            stable=None
    return False


def normalization_markers(log):
    counts=Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b",log))
    loaded=log.count("HZLVPS_LEGACY enabled loopback fixture only")
    rejected=log.count("HZLVPS_LEGACY rejected invalid hello")
    good=loaded==1 and not counts and rejected==0
    print(f"CLIENT_766_BRIDGE_EVIDENCE enabled={loaded} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={good}",flush=True)
    return good


def run(stack, via, client_type=Client766):
    result = Cases()
    password = secrets.token_hex(16)
    wrong = ("0" if password[0]!="0" else "1")+password[1:]
    try:
        before = joins(stack)
        with client_type(via) as c:
            waiting = wait_play(c)
            if not result.test("C766-001 actual unregistered waiting and no backend admission", waiting and joins(stack)==before and observe(stack)[0] is None):
                return False
            c.command("register "+password+" "+wrong)
            c.pump(3)
            if not result.test("C766-002 mismatched confirmation creates no account or join",
                               alive(c) and joins(stack)==before and observe(stack)[0] is None):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            cycle,batches=c.reconfigurations,c.chunk_batches
            c.command("register "+password+" "+password)
            world = world_766(stack,c,before,chunks,start,cycle,batches)
            auth, profiles = observe(stack)
            if not result.test("C766-003 real registration persisted nonplaintext credential and bound profile",
                               persisted(auth,profiles,password)):
                return False
            if not result.test("C766-004 real Spigot admission, new configuration, batch receipt, chunks and matching backend profile",world and alive(c)):
                return False
            result.test("C766-005 real backend Bukkit help and client response",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        if not result.test("C766-006 first authenticated disconnect observed by backend",left(stack,leave_before)):
            return False
        before = joins(stack)
        with client_type(via) as c:
            waiting = wait_play(c)
            if not result.test("C766-007 registered identity reconnects to waiting, no backend join",waiting and joins(stack)==before):
                return False
            c.command("login "+wrong)
            c.pump(3)
            bad, bad_profiles = observe(stack)
            if not result.test("C766-008 actual wrong password increments failure count without admission",
                               bool(bad and bad[2]==auth[2] and bad_profiles==profiles and
                                    (bad[3] or 0)>(auth[3] or 0) and joins(stack)==before)):
                return False
        time.sleep(1)
        before = joins(stack)
        with client_type(via) as c:
            waiting = wait_play(c)
            if not result.test("C766-009 reconnect after incorrect password waits for authorization",waiting and joins(stack)==before):
                return False
            chunks, start = c.chunks, len(stack.logs()[0])
            cycle,batches=c.reconfigurations,c.chunk_batches
            c.command("login "+password)
            world = world_766(stack,c,before,chunks,start,cycle,batches)
            restored, restored_profiles = observe(stack)
            if not result.test("C766-010 correct password restores same identity, new configuration/batches/chunks and clears failures",
                               bool(world and alive(c) and restored and restored[2]==auth[2] and
                                    restored_profiles==profiles and restored[3]==0)):
                return False
            result.test("C766-011 reauthenticated player receives real Bukkit help",old_help(stack,c))
            leave_before = stack.logs()[0].count(NAME+" left the game")
        result.test("C766-012 final authenticated disconnect observed by backend",left(stack,leave_before))
    except Exception as error:
        result.error("C766_EXCEPTION",error)
    finally:
        for i in range(1,CASE_COUNT+1):
            if f"C766-{i:03d}" not in result.done:
                result.block(f"C766-{i:03d} prerequisite not reached")
        print(f"AUTH_766_RESULT passed={result.passed} failed={result.failed} blocked={result.blocked}",flush=True)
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
        print("AUTH_766_STACK_FAIL "+type(error).__name__+"; unreached cases NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
