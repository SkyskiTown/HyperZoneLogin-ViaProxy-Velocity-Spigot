# SPDX-License-Identifier: AGPL-3.0-or-later
"""Test-only transparent 127.0.0.1 relay; observe just pre-encryption login.

Never stores/logs actual names, UUIDs, key material, credentials or later packets.
The original stream is forwarded unchanged. No authentication is performed here.
"""
import hashlib
import socket
import threading
import uuid

MAX_PRELUDE=4096

def varint(buf,i=0):
    v=0
    for n in range(5):
        if i+n>=len(buf): raise EOFError
        b=buf[i+n]
        if n==4 and b>7: raise ValueError("invalid size")
        v|=(b&127)<<(7*n)
        if not b&128:
            if n and b==0: raise ValueError("overlong size")
            return v,i+n+1
    raise ValueError("invalid size")

def field(buf,i,maximum):
    n,i=varint(buf,i)
    if n>maximum or i+n>len(buf): raise ValueError("invalid field")
    return buf[i:i+n],i+n

def handshake(body):
    pid,i=varint(body)
    protocol,i=varint(body,i)
    _,i=field(body,i,1024)
    if pid!=0 or i+2>len(body): raise ValueError("invalid handshake")
    intention,i=varint(body,i+2)
    if i!=len(body): raise ValueError("trailing handshake")
    return protocol,intention

def hello(body):
    pid,i=varint(body)
    name,i=field(body,i,16)
    if pid!=0 or not 1<=len(name)<=16 or not all(c in b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_" for c in name) or len(body)!=i+16:
        raise ValueError("invalid hello")
    supplied=body[i:]
    if supplied==bytes(16): return "nil"
    expected=uuid.UUID(bytes=hashlib.md5(b"OfflinePlayer:"+name,usedforsecurity=False).digest(),version=3).bytes
    return "canonical" if supplied==expected else "other"

def challenge(body):
    pid,i=varint(body)
    if pid==0: return "disconnect"
    if pid!=1 or i+8>len(body): return "not-key-request"
    _,i=field(body,i+8,64)
    _,i=field(body,i,384)
    if len(body)!=i+1 or body[i] not in (0,1):raise ValueError("invalid flag")
    return "online" if body[i] else "offline"

class Prelude:
    def __init__(self,direction):
        self.buf=bytearray(); self.direction=direction; self.done=False
        self.handshake=None;self.result=None
    def feed(self,data):
        if self.done:return
        # Copy at most the bounded prelude; never retain later bytes.
        room=MAX_PRELUDE-len(self.buf)
        self.buf.extend(data[:room])
        try:
            while self.buf:
                try:n,i=varint(self.buf)
                except EOFError:break
                if not 1<=n<=MAX_PRELUDE-5:raise ValueError("oversize")
                if len(self.buf)<i+n:break
                body=bytes(self.buf[i:i+n]);del self.buf[:i+n]
                if self.direction=="c2s" and self.handshake is None:
                    self.handshake=handshake(body)
                    if self.handshake!=(778,2):
                        self.result="not-login-778";self.done=True
                else:
                    self.result=hello(body) if self.direction=="c2s" else challenge(body)
                    self.done=True
                if self.done:break
            if not self.done and len(data)>room:raise ValueError("prelude bound")
        except (EOFError,ValueError,IndexError):
            self.result="malformed";self.done=True
        finally:
            if self.done:self.buf.clear()

class Session:
    def __init__(self,front,back):
        self.front=front;self.back=back
        self.c2s=Prelude("c2s");self.s2c=Prelude("s2c")
        self.lock=threading.Lock()
        self.threads=[threading.Thread(target=self.pump,args=(front,back,self.c2s),daemon=True),
                      threading.Thread(target=self.pump,args=(back,front,self.s2c),daemon=True)]
        for t in self.threads:t.start()
    def pump(self,src,dst,observer):
        try:
            while data:=src.recv(16384):
                with self.lock:
                    if observer.direction=="c2s" or self.c2s.handshake==(778,2):
                        observer.feed(data)
                dst.sendall(data)
        except OSError:pass
        finally:
            try:dst.shutdown(socket.SHUT_WR)
            except OSError:pass
    def close(self):
        for s in (self.front,self.back):
            try:s.shutdown(socket.SHUT_RDWR)
            except OSError:pass
            s.close()
        for t in self.threads:t.join(timeout=2)

class Relay:
    def __init__(self,target):
        if type(target) is not int or not 1<=target<=65535:raise ValueError("invalid target")
        self.target=target;self.listener=socket.socket()
        self.listener.bind(("127.0.0.1",0));self.port=self.listener.getsockname()[1]
        self.listener.listen(8);self.listener.settimeout(.2);self.stop=threading.Event()
        self.sessions=[];self.lock=threading.Lock()
        self.worker=threading.Thread(target=self.accept,daemon=True);self.worker.start()
    def accept(self):
        while not self.stop.is_set():
            try:front,_=self.listener.accept()
            except TimeoutError:continue
            except OSError:break
            if self.stop.is_set():front.close();break
            try:back=socket.create_connection(("127.0.0.1",self.target),timeout=3);back.settimeout(None)
            except OSError:front.close();continue
            with self.lock:self.sessions.append(Session(front,back))
    def records(self):
        with self.lock:
            result=[]
            for s in self.sessions:
                with s.lock:
                    if s.c2s.handshake==(778,2):
                        result.append((s.c2s.result,s.s2c.result))
            return result
    def close(self):
        self.stop.set();self.listener.close();self.worker.join(4)
        with self.lock:
            for s in self.sessions:s.close()
