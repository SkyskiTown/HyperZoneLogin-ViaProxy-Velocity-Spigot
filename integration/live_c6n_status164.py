#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Actual 1.6.4 STATUS-only old wire with original isolated server stack.
No old authentication/gameplay, credentials, fake status or public listener."""
import argparse
from pathlib import Path
import json
import re
import socket
import struct
import time
from live_stack_boot import path_args, exact, status, PROTOCOL
from live_viaproxy import status_ping
from live_hop_receipt_779 import ExperimentStack, HopFixture, key_reconciled
from live_hzl_auth import observe, joins, NAME
from live_phase_native_mixed import phase_snapshot, quiet
from live_viaproxy_legacy import PEER_NAME

BRIDGE_SHA="d25d83993ccfcb68636f0c611d731735751678c8949da09ad7c5196fbc0c338e"
HOST="127.0.0.1"
ID=78
NAMES=(
 ("S01","feature disabled, modern status normal and no old response or adapter marker"),
 ("S02","direct original Velocity native status fields"),
 ("S03","modern ViaProxy via native and protocol-5 status/pong unchanged"),
 ("S04","old 1.6.4 exact extended status matches actual direct native fields and closes"),
 ("S05","fragmented old 1.6.4 status matches actual fields and closes"),
 ("S06","wrong host rejected without response"),
 ("S07","wrong port rejected without response"),
 ("S08","wrong old version rejected without response"),
 ("S09","wrong declared length rejected without response"),
 ("S10","wrong channel rejected without response"),
 ("S11","old LOGIN refused before any reply/admission"),
 ("S12","coalesced trailing byte refused"),
 ("S13","incomplete old request times out closed without response"),
 ("S14","modern native status/pong still exact after negative cases"),
 ("S15","no auth/account/world admission, phase transition, keybinding or UUID normalization"),
 ("S16","actual original backend stopped, old status request receives no fake response"),
 ("S17","exact real backend-origin and old response/rejection markers"),
)
LABEL=dict(NAMES)

def old_string(text):
    payload=text.encode("utf-16-be","strict")
    return struct.pack(">H",len(payload)//2)+payload

def old_ping(port,*,host=HOST,version=ID,delta=0,channel="MC|PingHost"):
    payload=bytes([version])+old_string(host)+struct.pack(">i",port)
    return b"\xfe\x01\xfa"+old_string(channel)+struct.pack(">H",len(payload)+delta)+payload

def old_login(port):
    return b"\x02\x4e"+old_string(NAME)+old_string(HOST)+struct.pack(">i",port)

def literal_component(value):
    # Independent only for this fixture's literal MOTD representation.
    if isinstance(value,str):
        return value
    if isinstance(value,list):
        return "".join(literal_component(item) for item in value)
    if isinstance(value,dict) and isinstance(value.get("text"),str):
        if any(k in value for k in ("translate","selector","keybind","score","nbt")):
            raise ValueError("nonliteral status")
        extra=value.get("extra",[])
        if not isinstance(extra,list):raise ValueError("nonliteral extra")
        return value["text"]+literal_component(extra)
    raise ValueError("not literal text")

def projection(data):
    version=data["version"];players=data["players"]
    protocol=version["protocol"];online=players["online"];maximum=players["max"]
    if type(protocol) is not int or protocol!=PROTOCOL or any(type(x) is not int or x<0 for x in (online,maximum)):
        raise ValueError("unexpected native metadata")
    name=version["name"];motd=literal_component(data["description"])
    if type(name) is not str or not name or "\0" in name or "\0" in motd:raise ValueError("bad names")
    return (protocol,name,motd,online,maximum)

def decode_old(response):
    if not 3<=len(response)<=3+2*1024 or response[0]!=255:raise ValueError("old framing")
    chars=struct.unpack(">H",response[1:3])[0]
    if chars*2!=len(response)-3:raise ValueError("old length")
    parts=response[3:].decode("utf-16-be","strict").split("\0")
    if len(parts)!=6 or parts[0]!="§1" or any(not re.fullmatch(r"0|[1-9][0-9]{0,9}",parts[i]) for i in (1,4,5)):
        raise ValueError("old fields")
    return (int(parts[1]),parts[2],parts[3],int(parts[4]),int(parts[5]))

def query_old(port,fragmented=False):
    with socket.create_connection((HOST,port),timeout=5) as s:
        s.settimeout(8)
        query=old_ping(port)
        if fragmented:
            for value in query:
                s.sendall(bytes([value]));time.sleep(.004)
        else:s.sendall(query)
        header=exact(s,3)
        chars=struct.unpack(">H",header[1:])[0]
        if chars>1024:raise ValueError("old length bound")
        value=decode_old(header+exact(s,2*chars))
        if s.recv(1)!=b"":raise ValueError("unexpected output after reply")
        return value

def no_reply(port,payload,*,deadline=False):
    # Connection must actually reach the listening ViaProxy. Reset/EOF after
    # transmitting is a closed connection; mere timeout is NOT a pass.
    with socket.create_connection((HOST,port),timeout=5) as s:
        s.settimeout(8)
        started=time.monotonic()
        try:
            s.sendall(payload)
            closed=s.recv(1)==b""
        except (ConnectionResetError,BrokenPipeError):
            closed=True
        except socket.timeout:
            closed=False
        elapsed=time.monotonic()-started
        return closed and (not deadline or 4.0<=elapsed<=8.0)

def disabled_no_old(port):
    # Default-off control: no response in a short observation window (ordinary
    # modern decoder may be waiting for 254-byte frame), not a close guarantee.
    with socket.create_connection((HOST,port),timeout=5) as s:
        s.settimeout(.75);s.sendall(old_ping(port))
        try:return s.recv(1)==b""
        except (socket.timeout,ConnectionResetError):return True

class StatusFixture(HopFixture):
    def __init__(self,stack,a,enabled):
        super().__init__(stack,a.viaproxy,a.bridge,BRIDGE_SHA)
        self.enabled=enabled
        if not enabled:self.root=stack.root/"via-disabled"
    def extension_options(self):
        opts=super().extension_options()
        return [*opts,"-Dhzlvps.preNetty164.statusFixtureOnly=true"] if self.enabled else opts

class Ledger:
    def __init__(self):self.results={}
    def test(self,key,call):
        try:ok=bool(call()); detail=""
        except Exception as e:ok=False;detail=" exception="+type(e).__name__
        if key in self.results:raise RuntimeError("duplicate case")
        self.results[key]=ok
        print(("PASS " if ok else "FAIL ")+"C6N-"+key+" "+LABEL[key]+detail,flush=True)
        return ok
    def final(self):
        for key,label in NAMES:
            if key not in self.results:print("BLOCKED C6N-"+key+" "+label,flush=True)
        passed=sum(self.results.values());failed=len(self.results)-passed;blocked=len(NAMES)-len(self.results)
        print(f"C6N_STATUS_RESULT passed={passed} failed={failed} blocked={blocked}",flush=True)
        return passed==len(NAMES)

def main():
    p=argparse.ArgumentParser(description=__doc__);path_args(p)
    p.add_argument("--viaproxy",type=Path,required=True)
    p.add_argument("--bridge",type=Path,required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("exact isolated test fixture only; no debugger")
    a.mode="barrier";stack=ExperimentStack(a)
    off=StatusFixture(stack,a,False);via=StatusFixture(stack,a,True)
    ledger=Ledger();stopped=False;expected=None
    try:
        print(f"C6N_STATUS_LIVE candidate={a.version}",flush=True)
        stack.start()
        def disabled():
            try:
                off.start()
                return (status_ping(off.port,PROTOCOL)==PROTOCOL and disabled_no_old(off.port)
                    and status_ping(off.port,5)==5
                    and "HZLVPS_164_STATUS" not in (off.root/"raw.private.log").read_text(errors="replace"))
            finally:off.stop()
        ledger.test("S01",disabled)
        def direct():
            nonlocal expected
            expected=projection(status(stack.vp))
            return expected[3]==0
        ledger.test("S02",direct)
        via.start()
        ledger.test("S03",lambda:expected is not None and projection(status(via.port))==expected
                    and status_ping(via.port,PROTOCOL)==PROTOCOL and status_ping(via.port,5)==5)
        if expected is not None:
            ledger.test("S04",lambda:query_old(via.port)==expected)
            ledger.test("S05",lambda:query_old(via.port,True)==expected)
        for key,wire in (
            ("S06",old_ping(via.port,host="localhost")),
            ("S07",old_ping(via.port+1 if via.port<65535 else via.port-1)),
            ("S08",old_ping(via.port,version=77)),
            ("S09",old_ping(via.port,delta=1)),
            ("S10",old_ping(via.port,channel="MC|Other")),
            ("S11",old_login(via.port)),
            ("S12",old_ping(via.port)+b"\x01"),
        ):ledger.test(key,lambda wire=wire:no_reply(via.port,wire))
        ledger.test("S13",lambda:no_reply(via.port,old_ping(via.port)[:10],deadline=True))
        ledger.test("S14",lambda:expected is not None and projection(status(via.port))==expected
                    and status_ping(via.port,PROTOCOL)==PROTOCOL and status_ping(via.port,5)==5)
        def safe():
            log=(via.root/"raw.private.log").read_text(errors="replace")
            no_clients=all(observe(stack,name)==(None,[]) and joins(stack,name)==0 for name in (NAME,PEER_NAME))
            return (no_clients and quiet(phase_snapshot(stack.logs()[1]),0)
                    and key_reconciled(log,"status")
                    and log.count("HZLVPS_LEGACY enabled loopback fixture only")==1
                    and not re.search(r"HZLVPS_LEGACY (normalized|rejected)",log))
        ledger.test("S15",safe)
        stack.stop();stopped=True
        ledger.test("S16",lambda:all(proc.poll() is not None for proc,_ in stack.processes)
                    and via.process.poll() is None and no_reply(via.port,old_ping(via.port)))
        def markers():
            data=(via.root/"raw.private.log").read_text(errors="replace")
            prefixes=("requested loopback fixture only","request-translated","actual-backend-response","response-written","write-failed","rejected reason=")
            counts=tuple(data.count("HZLVPS_164_STATUS "+x) for x in prefixes)
            reasons={k:len(re.findall(r"HZLVPS_164_STATUS rejected reason="+k+r"(?:\s|$)",data))
                     for k in ("malformed","login-unsupported","scope-or-trailing","deadline","unproven-response")}
            print("C6N_STATUS_MARKERS requested=%d translated=%d origin=%d written=%d write_failed=%d rejected=%d"%counts
                  +" reasons="+json.dumps(reasons,sort_keys=True),flush=True)
            return (counts==(1,3,2,2,0,9) and reasons["malformed"]==5
                    and reasons["login-unsupported"]==reasons["scope-or-trailing"]==1
                    and reasons["deadline"]>=1 and reasons["deadline"]+reasons["unproven-response"]==2)
        ledger.test("S17",markers)
    except Exception as e:
        print("C6N_STATUS_STACK_FAIL "+type(e).__name__+"; unreached tests blocked",flush=True)
    finally:
        if via.process is not None:via.stop()
        if not stopped:stack.stop()
    return 0 if ledger.final() else 1

if __name__=="__main__":
    raise SystemExit(main())
