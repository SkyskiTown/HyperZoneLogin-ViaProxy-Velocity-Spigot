#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Native protocol-778 loopback test client. No external accounts, no auth bypass.
Real commands on the public proxy-facing socket, read-only HZL DB observation
and independent original Spigot join/world packet evidence.
"""
import argparse
import io
import math
import pathlib
import secrets
import select
import socket
import sqlite3
import struct
import time
import uuid
import zlib

from live_stack_boot import Stack, NAME, PEER_NAME, UUID, offline_uuid, PROTOCOL, vint, string, exact, read_vint, path_args
from client_crypto_778 import negotiate, TESTED_CRYPTOGRAPHY_VERSION

# Packet IDs are independent of HZL internals; derived from the pinned native
# Spigot LoginProtocols, ConfigurationProtocols, GameProtocols registries.
CLIENT_INFO=string("en_us")+bytes([2,0,1,0,1,0,0,0])
# This is the fixture's own pre-teleport state, not a backend coordinate claim.
INITIAL_POSE=(0.0,0.0,0.0,0.0,0.0)

class FixtureError(RuntimeError): pass

class Client:
    protocol=PROTOCOL

    def __init__(self,port,name=NAME,*,transport="encrypted"):
        if name not in (NAME,PEER_NAME): raise FixtureError("unknown fixture identity")
        if transport not in ("encrypted","isolated-viaproxy-cleartext"):
            raise FixtureError("unknown isolated transport mode")
        # The 779 translated fixture has a separately reviewed packet map.
        # Keep native encryption restricted to its original protocol.
        if self.protocol != PROTOCOL and (self.protocol != 779 or transport != "isolated-viaproxy-cleartext"):
            raise FixtureError("unsupported fixture protocol/transport")
        self.transport=transport
        self.login_completed=False
        self.name=name
        self.s=socket.create_connection(("127.0.0.1",port),timeout=5)
        self.s.settimeout(5)
        self.state="login"; self.compression=None; self.pending_compression=None; self.trace=[]
        self.pending_crypto=None; self.inbound=None; self.outbound=None
        self.play_trace=[]; self.tx_trace=[]
        self.play_logins=0; self.chunks=0; self.reconfigurations=0; self.last_chunk_cycle=-1
        self.chat=0; self.help_responses=0; self.keepalives=0; self.death_packets=0; self.commands=0; self.closed=False; self.position=INITIAL_POSE
        self.send(0,vint(self.protocol)+string("localhost")+struct.pack(">H",port)+b"\2")
        self.send(0,string(self.name)+offline_uuid(self.name).bytes)
    def __enter__(self): return self
    def __exit__(self,*_):
        print("CLIENT_WIRE_TRACE "+",".join(f"{state}:{pid}:{size}" for state,pid,size in self.trace),flush=True)
        print("CLIENT_PLAY_TRACE "+",".join(f"{cycle}:{pid}:{size}" for cycle,pid,size in self.play_trace),flush=True)
        print("CLIENT_TX_TRACE "+",".join(f"{state}:{pid}:{size}" for state,pid,size in self.tx_trace),flush=True)
        print(f"CLIENT_END closed={self.closed} state={self.state} config_cycles={self.reconfigurations} chunks={self.chunks} logins={self.play_logins} fixture={self.name} keepalives={self.keepalives} death_packets={self.death_packets}",flush=True)
        self.s.close()
    def send(self,pid,data=b""):
        # Never record credential command packet length or body.
        if not (self.state=="play" and pid==7) and len(self.tx_trace)<100:
            self.tx_trace.append((self.state,pid,len(data)))
        body=vint(pid)+data
        if self.compression is not None:
            body=vint(len(body))+zlib.compress(body) if len(body)>=self.compression else b"\0"+body
        frame=vint(len(body))+body
        self.s.sendall(self.outbound.update(frame) if self.outbound else frame)
    def recv(self,n):
        data=self.s.recv(n)
        return self.inbound.update(data) if self.inbound and data else data
    def read(self):
        length=read_vint(self)
        if not 0<length<=2097151: raise ValueError("frame")
        b=exact(self,length)
        if self.compression is not None:
            r=io.BytesIO(b); size=varint(r)
            if size:
                if size>8388608: raise ValueError("frame expansion")
                obj=zlib.decompressobj()
                b=obj.decompress(r.read(),size+1)
                if len(b)!=size or not obj.eof or obj.unused_data: raise ValueError("bad compression")
            else: b=r.read()
        r=io.BytesIO(b); return varint(r),r
    def pump(self,duration):
        deadline=time.monotonic()+duration
        while time.monotonic()<deadline and not self.closed:
            if not select.select([self.s],[],[],min(.2,max(0,deadline-time.monotonic())))[0]: continue
            try: pid,r=self.read()
            except (EOFError,ConnectionResetError,BrokenPipeError): self.closed=True; break
            data=r.read()
            if len(self.trace)<80 and self.state in ("login","config"):
                self.trace.append((self.state,pid,len(data)))
            if self.state=="login":
                if pid==0: self.closed=True; break
                elif pid==1:
                    if self.transport!="encrypted": raise FixtureError("unexpected encryption in explicit cleartext fixture")
                    if self.pending_crypto or self.inbound: raise FixtureError("duplicate key exchange")
                    req=io.BytesIO(data); salt=req.read(8); name=read_string(req)
                    size=varint(req); public=req.read(size); mode=req.read(1)
                    if size!=len(public) or size>384 or mode!=b"\0" or req.read():
                        raise FixtureError("unexpected non-offline key request")
                    client_public,proof,inbound,outbound=negotiate(name,public,salt,self.name,self.protocol,False)
                    self.pending_crypto=(inbound,outbound)
                    self.send(1,vint(len(client_public))+client_public+proof)
                elif pid==2:
                    # For 26.4, SetCompression only advertises the threshold.
                    # LoginSuccess options select activation after the uncompressed ack.
                    # Validate decrypted profile structure before accepting success.
                    profile=io.BytesIO(data); identity=profile.read(16)
                    name=read_string(profile); count=varint(profile)
                    if len(identity)!=16 or name!=self.name or count>64: raise FixtureError("invalid login profile")
                    for _ in range(count):
                        read_string(profile); read_string(profile); signed=profile.read(1)
                        if signed==b"\1": read_string(profile)
                        elif signed!=b"\0": raise FixtureError("invalid login property signature flag")
                    session=profile.read(16); options=profile.read(1)
                    if len(session)!=16 or len(options)!=1 or profile.read():
                        raise FixtureError("invalid login success")
                    if self.transport=="encrypted" and not self.inbound:
                        raise FixtureError("required encryption missing")
                    if self.transport=="isolated-viaproxy-cleartext" and self.inbound:
                        raise FixtureError("fixture transport mismatch")
                    flags=options[0]
                    print("PASS CLIENT "+self.transport+" LoginSuccess decoded (loopback only)",flush=True)
                    self.login_completed=True
                    if flags not in (0,2): raise FixtureError("unsupported login-success options "+str(flags))
                    self.send(3)
                    if flags==2:
                        if self.pending_compression is None: raise FixtureError("missing advertised compression")
                        self.compression=self.pending_compression
                    self.state="config"; self.send(0,CLIENT_INFO)
                elif pid==3:
                    self.pending_compression=varint(io.BytesIO(data))
                elif pid==4:
                    tx=varint(io.BytesIO(data)); self.send(2,vint(tx)+b"\0")
                elif pid==5:
                    key=read_string(io.BytesIO(data)); self.send(4,string(key)+b"\0")
                elif pid==6:
                    if data not in (b"\0",b"\1",b"\2"): raise FixtureError("unsupported apply-options")
                    if data==b"\1" and (not self.pending_crypto or self.inbound):
                        raise FixtureError("unnegotiated encryption options")
                    # Acknowledge in the old framing before switching the stream.
                    self.send(5)
                    if data==b"\1":
                        self.inbound,self.outbound=self.pending_crypto
                        self.pending_crypto=None
                        print("CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess",flush=True)
                    if data==b"\2":
                        if self.pending_compression is None: raise FixtureError("missing advertised compression")
                        self.compression=self.pending_compression
                else: raise FixtureError("unknown login packet "+str(pid))
            elif self.state=="config":
                self.observe_config(pid,data)
                if pid==2: self.closed=True; break
                elif pid==0:
                    self.send(1,string(read_string(io.BytesIO(data)))+b"\0")
                elif pid==3:
                    self.send(3); self.state="play"
                elif pid==4: self.send(4,data)
                elif pid==5: self.send(5,data)
                elif pid==15: self.send(7,b"\0") # no locally cached registry packs
                elif pid==20: raise FixtureError("unexpected config code of conduct")
            else:
                if len(self.play_trace)<150:
                    self.play_trace.append((self.reconfigurations,pid,len(data)))
                if pid==33: self.closed=True; break
                elif pid==22: self.send(21,string(read_string(io.BytesIO(data)))+b"\0")
                elif pid==46:
                    self.send(28,data); self.keepalives+=1
                elif pid==63: self.send(45,data)
                elif pid==70:
                    # Native protocol 778 combat-kill. A dead open socket is
                    # not a playable session; never silently respawn in this test.
                    self.death_packets+=1
                elif pid==51:
                    self.play_logins+=1
                elif pid==47: self.chunks+=1; self.last_chunk_cycle=self.reconfigurations
                elif pid==12: self.send(11,struct.pack(">f",8.0))
                elif pid==74:
                    ack,self.position=teleport_ack(data,self.position)
                    self.send(0,ack); self.send(44)
                elif pid==121:
                    self.observe_reconfigure(data)
                    self.send(16); self.state="config"; self.reconfigurations+=1; self.send(0,CLIENT_INFO)
                elif pid==125:
                    self.observe_system_chat(data)
                elif pid==17: self.commands+=1
    def observe_config(self,pid,data):
        pass
    def observe_reconfigure(self,data):
        pass
    def observe_system_chat(self,data):
        self.chat+=1
        # Retain the historical native oracle. The 779 translated fixture
        # overrides this with visible-component decoding.
        if b"Help:" in data: self.help_responses+=1
    def command(self,text):
        if self.closed or self.state!="play" or not self.play_logins or not self.login_completed:
            raise FixtureError("not in verified fixture play state")
        if self.transport=="encrypted" and (not self.inbound or not self.outbound):
            raise FixtureError("not in encrypted play state")
        self.send(7,string(text))

def varint(r):
    n=0
    for i in range(5):
        b=r.read(1)
        if not b: raise EOFError()
        x=b[0]; n|=(x&127)<<(7*i)
        if x<128: return n
    raise ValueError("varint")

def teleport_ack(data,previous):
    # Native protocol 778 PlayerPosition: id, position, velocity, rotations,
    # relative flag mask. AcceptTeleportation: id + absolute pose (no velocity).
    r=io.BytesIO(data); teleport=varint(r); body=r.read()
    if teleport>0xffffffff or len(body)!=60: raise FixtureError("invalid teleport position size")
    x,y,z,dx,dy,dz,yaw,pitch,flags=struct.unpack(">6d2fI",body)
    if flags&~0x1ff or not all(math.isfinite(v) for v in (x,y,z,dx,dy,dz,yaw,pitch)):
        raise FixtureError("invalid teleport coordinates or flags")
    if flags&0x1f and previous is None: raise FixtureError("relative teleport without pose")
    pose=tuple(v + (previous[i] if flags&(1<<i) else 0.0) for i,v in enumerate((x,y,z,yaw,pitch)))
    if not all(math.isfinite(v) for v in pose): raise FixtureError("nonfinite resolved pose")
    pose=pose[:4]+(min(90.0,max(-90.0,pose[4])),)
    return vint(teleport)+struct.pack(">3d2f",*pose),pose

def read_string(r):
    n=varint(r)
    if not 0<=n<=32767: raise ValueError("string")
    b=r.read(n)
    if len(b)!=n: raise EOFError()
    return b.decode()

class Cases:
    def __init__(self): self.passed=0;self.failed=0;self.blocked=0;self.done=set()
    def test(self,label,value):
        self.done.add(label.split()[0])
        if value: self.passed+=1; print("PASS "+label,flush=True)
        else: self.failed+=1; print("FAIL "+label,flush=True)
        return value
    def block(self,label):
        key=label.split()[0]
        if key in self.done: return
        self.done.add(key); self.blocked+=1;print("BLOCKED "+label,flush=True)
    def error(self,label,e):
        self.failed+=1;print("FAIL "+label+" "+type(e).__name__+(" "+str(e) if isinstance(e,FixtureError) else ""),flush=True)

def observe(stack,name=NAME):
    db=stack.proxy/"plugins/hyperzonelogin/data/hyperzone_login.db"
    with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True,timeout=3) as c:
        # Only synthetic fixture records; never read or publish unrelated data.
        # Hash string is used solely in memory for comparison against the
        # random disposable password; it is never printed.
        auth=c.execute("select password_hash,hash_format,user_uuid,login_fail_count from hz_offline_auth where lower(name)=lower(?)",(name,)).fetchone()
        profiles=c.execute("select p.uuid from hz_in_game_profile p join hz_hzl_user u on p.id=u.active_in_game_profile_id and p.user_uuid=u.id join hz_offline_auth a on a.user_uuid=u.id where lower(a.name)=lower(?)",(name,)).fetchall()
        return auth,profiles

def joins(stack,name=NAME):
    b,_=stack.logs()
    return b.count(name+" joined the game")

def wait_play(c,seconds=20,others=()):
    end=time.monotonic()+seconds
    while time.monotonic()<end and not c.closed and not (c.state=="play" and c.play_logins):
        c.pump(.25)
        for other in others: other.pump(.15)
    return not c.closed and c.state=="play" and c.play_logins>0

def backend_profile_matches(stack,name=NAME):
    _,profiles=observe(stack,name)
    if len(profiles)!=1 or not isinstance(profiles[0][0],bytes) or len(profiles[0][0])!=16: return False
    expected=str(uuid.UUID(bytes=profiles[0][0]))
    b,_=stack.logs()
    return ("UUID of player "+name+" is "+expected) in b

def wait_game(c,stack,before,seconds=20,others=()):
    # Evidence must include actual original backend join, a new configuration
    # cycle and chunk transmission, not just the Limbo's initial login packet.
    chunks=c.chunks; cycles=c.reconfigurations
    end=time.monotonic()+seconds
    stable_since=None
    while time.monotonic()<end and not c.closed:
        c.pump(.25)
        for other in others: other.pump(.15)
        if c.closed: return False
        if joins(stack,c.name)>before and c.reconfigurations>cycles and c.chunks>chunks and c.last_chunk_cycle>cycles:
            if stable_since is None: stable_since=time.monotonic()
            elif time.monotonic()-stable_since>=4: return True
        else: stable_since=None
    return False

def active(c):
    return not c.closed and c.state=="play" and c.reconfigurations>=1 and c.death_packets==0

def help_exchange(stack,c,other=None):
    # Namespace the existing ordinary Bukkit command to avoid proxy command
    # interception. Require actual backend dispatch AND client help response.
    marker=c.name+" issued server command: /bukkit:help"
    before=stack.logs()[0].count(marker)
    messages=c.help_responses
    c.command("bukkit:help")
    deadline=time.monotonic()+6
    while time.monotonic()<deadline and active(c):
        c.pump(.25)
        if other is not None: other.pump(.15)
        if stack.logs()[0].count(marker)>before and c.help_responses>messages:
            return active(c)
    return False

def gameplay(stack,c,results,make_client):
    # Only the isolated explicitly whitelisted synthetic peer is added. No
    # operator privileges or test-only authentication bypass.
    results.test("AUTH-012 primary world Bukkit help command and client response",help_exchange(stack,c))
    before=joins(stack,PEER_NAME)
    peer_password=secrets.token_hex(16)
    with make_client(PEER_NAME) as peer:
        waiting=wait_play(peer,others=(c,))
        auth,_=observe(stack,PEER_NAME)
        if not results.test("AUTH-013 distinct unregistered peer stays in waiting area while primary plays",
                            waiting and auth is None and joins(stack,PEER_NAME)==before and active(c)):
            return
        peer.command("register "+peer_password+" "+peer_password)
        world=wait_game(peer,stack,before,others=(c,))
        other_auth,other_profiles=observe(stack,PEER_NAME)
        primary_auth,primary_profiles=observe(stack,c.name)
        valid=bool(world and active(c) and other_auth and other_auth[0] and
                   other_auth[0]!=peer_password and primary_auth and primary_profiles and other_profiles and
                   other_auth[2]!=primary_auth[2] and other_profiles[0][0]!=primary_profiles[0][0] and
                   backend_profile_matches(stack,PEER_NAME))
        if not results.test("AUTH-014 distinct authenticated native peers coexist with matching UUIDs",valid):
            return
        ka=(c.keepalives,peer.keepalives)
        cycles=(c.reconfigurations,peer.reconfigurations)
        marker="IN: [play:serverbound/minecraft:keep_alive]"
        native_before=stack.logs()[0].count(marker)
        death_marker="OUT: [play:clientbound/minecraft:player_combat_kill]"
        deaths_before=stack.logs()[0].count(death_marker)
        start=time.monotonic()
        while time.monotonic()-start<45 and active(c) and active(peer):
            c.pump(.25); peer.pump(.25)
        elapsed=time.monotonic()-start
        native_after=stack.logs()[0].count(marker)
        native_deaths=stack.logs()[0].count(death_marker)-deaths_before
        print(f"GAMEPLAY concurrent_seconds={elapsed:.2f} primary_keepalives={c.keepalives-ka[0]} peer_keepalives={peer.keepalives-ka[1]} native_keepalive_received={native_after-native_before} primary_deaths={c.death_packets} peer_deaths={peer.death_packets} native_deaths={native_deaths}",flush=True)
        results.test("AUTH-015 both living clients remain in world for 45 seconds with native keepalives",
                     elapsed>=45 and active(c) and active(peer) and (c.reconfigurations,peer.reconfigurations)==cycles and
                     c.keepalives>ka[0] and peer.keepalives>ka[1] and native_after-native_before>=2 and native_deaths==0)
        if active(c) and active(peer):
            first=help_exchange(stack,c,peer)
            second=help_exchange(stack,peer,c)
            results.test("AUTH-016 both players receive actual Bukkit help responses after shared session",first and second)
        else: results.block("AUTH-016 concurrent world prerequisite")
    # Peer scope has now intentionally closed; primary remains connected.
    c.pump(4)
    left=PEER_NAME+" left the game" in stack.logs()[0]
    results.test("AUTH-017 peer disconnect leaves primary playable",left and active(c) and help_exchange(stack,c))

def run_auth(stack,make_client=None):
    if make_client is None: make_client=lambda name: Client(stack.vp,name)
    results=Cases()
    password=secrets.token_hex(16)
    registered=False
    try:
        with make_client(NAME) as c:
            if results.test("AUTH-001 actual unregistered client reaches waiting play",wait_play(c)):
                c.pump(1.5)
                auth,_=observe(stack)
                results.test("AUTH-002 no credential or backend join before authentication",auth is None and joins(stack)==0)
                c.command("register "+password+" "+secrets.token_hex(16))
                c.pump(2)
                auth,_=observe(stack)
                results.test("AUTH-003 mismatched confirmation creates no account or backend join",not c.closed and auth is None and joins(stack)==0)
                c.command("register "+password+" "+password)
                world=wait_game(c,stack,0)
                results.test("AUTH-010 backend native login matches active HZL identity after registration",
                             joins(stack)>0 and backend_profile_matches(stack))
                auth,profiles=observe(stack)
                registered=bool(auth and auth[0] and auth[0]!=password and auth[2] and profiles)
                results.test("AUTH-004 real registration persisted nonplaintext credential and bound active profile",registered)
                results.test("AUTH-005 registration transferred to original Spigot and delivered world chunks",world)
            else:
                for i in range(2,6): results.block("AUTH-00"+str(i))
    except Exception as e:
        results.error("AUTH registration flow",e)
        for i in range(1,6):
            results.block("AUTH-00"+str(i)+" incomplete flow; see preceding results")
    if not registered:
        for i in range(6,10): results.block("AUTH-00"+str(i)+" registration prerequisite")
    else:
        time.sleep(1)
        before=joins(stack)
        try:
            with make_client(NAME) as c:
                if results.test("AUTH-006 registered identity reconnects to waiting play",wait_play(c)):
                    c.pump(1.5)
                    previous,_=observe(stack)
                    c.command("login "+secrets.token_hex(16)); c.pump(3)
                    after,_=observe(stack)
                    results.test("AUTH-007 wrong password increments failed attempts without entering backend",
                        bool(previous and after and (after[3] or 0)>(previous[3] or 0) and joins(stack)==before))
                else: results.block("AUTH-007 waiting play prerequisite")
        except Exception as e: results.error("AUTH wrong password flow",e)
        time.sleep(1)
        before=joins(stack)
        try:
            with make_client(NAME) as c:
                if results.test("AUTH-008 fresh reconnect requires login",wait_play(c) and joins(stack)==before):
                    c.command("login "+password)
                    world=wait_game(c,stack,before)
                    results.test("AUTH-009 correct password reaches original Spigot world",world)
                    auth,_=observe(stack)
                    results.test("AUTH-011 correct password resets fail counter and reaches native backend as bound identity",
                                 bool(auth and auth[3]==0 and joins(stack)>before and backend_profile_matches(stack)))
                    if stack.a.gameplay and world and active(c):
                        gameplay(stack,c,results,make_client)
                else: results.block("AUTH-009 waiting play prerequisite")
        except Exception as e: results.error("AUTH correct password flow",e)
    for i in range(10,18 if stack.a.gameplay else 12):
        if "AUTH-"+str(i).zfill(3) not in results.done:
            results.block("AUTH-"+str(i).zfill(3)+" prerequisite not reached")
    print(f"AUTH_RESULT passed={results.passed} failed={results.failed} blocked={results.blocked}",flush=True)
    return results.failed==0 and results.blocked==0

def main():
    p=argparse.ArgumentParser();path_args(p);a=p.parse_args();stack=Stack(a)
    if a.gameplay and not a.diagnostics: p.error("gameplay requires native diagnostic evidence")
    try:
        stack.start()
        print("CLIENT requires cryptography "+TESTED_CRYPTOGRAPHY_VERSION,flush=True)
        wire=stack.wire()
        if a.gameplay:
            from live_status_probe import run as status_regression
            status_ok=status_regression(stack)
            wire=wire and status_ok
        auth=run_auth(stack)
        return 0 if wire and auth else 1
    except Exception as e:
        print("STACK_AUTH_RESULT FAIL "+type(e).__name__,flush=True)
        return 1
    finally: stack.stop()

if __name__=="__main__": raise SystemExit(main())
