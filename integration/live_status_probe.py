#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Real loopback server-list regression. No credentials or private status JSON printed."""
import argparse
import io
import json
import socket
import struct
import time
from live_stack_boot import Stack, path_args, vint, string, exact, read_vint, PROTOCOL

def frame(p):
    return vint(len(p))+p

class FrameReader(io.BytesIO):
    # Reuse the socket-style exact reader against the bounded status payload.
    recv=io.BytesIO.read

def unpack_frame(s):
    length=read_vint(s)
    if not 1<=length<=1048576:
        raise ValueError("frame length")
    return FrameReader(exact(s,length))

def ping(port,mode):
    h=frame(b"\0"+vint(PROTOCOL)+string("localhost")+struct.pack(">H",port)+b"\1")
    q=frame(b"\0")
    with socket.create_connection(("127.0.0.1",port),timeout=3) as s:
        if mode=="combined":
            s.sendall(h+q)
        else:
            s.sendall(h)
            if mode=="delayed":
                time.sleep(.15)
            s.sendall(q)
        payload=unpack_frame(s)
        if read_vint(payload)!=0: raise ValueError("status id")
        size=read_vint(payload)
        if not 0<size<=1048576: raise ValueError("json length")
        d=json.loads(exact(payload,size).decode("utf-8"))
        if payload.read(1) or d.get("version",{}).get("protocol")!=PROTOCOL:
            raise ValueError("wrong protocol or trailing data")
        nonce=struct.pack(">q",42290061)
        s.sendall(frame(b"\1"+nonce))
        p=unpack_frame(s)
        if p.read()!=b"\1"+nonce: raise ValueError("ping echo")
        return True

def run(stack):
    passed=failed=0
    for mode in ("combined","immediate","delayed"):
        for i in range(1,5):
            try:
                ping(stack.bp,mode)
                print(f"PASS STATUS backend {mode} {i}/4 exact status and pong",flush=True)
                passed+=1
            except Exception as error:
                print(f"FAIL STATUS backend {mode} {i}/4 {type(error).__name__}",flush=True)
                failed+=1
    print(f"STATUS_RESULT passed={passed} failed={failed}",flush=True)
    return failed==0

def main():
    p=argparse.ArgumentParser()
    path_args(p)
    a=p.parse_args()
    stack=Stack(a)
    try:
        stack.start()
        return 0 if run(stack) else 1
    finally:
        stack.stop()

if __name__=="__main__":
    raise SystemExit(main())
