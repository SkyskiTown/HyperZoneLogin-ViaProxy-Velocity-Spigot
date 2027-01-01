# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
import uuid,hashlib
from legacy_wire_observer import Prelude,hello,challenge,varint
from live_stack_boot import vint,string

H=b"\0"+vint(778)+string("localhost")+b"\x63\xdd\2"
L=b"\0"+string("FixtureUser")
C=b"\1"+b"\0"*8+string("server")+vint(2)+b"\x01\x02"
def frame(data):return vint(len(data))+data

class ObserverTest(unittest.TestCase):
    def test_nil(self):self.assertEqual(hello(L+bytes(16)),"nil")
    def test_canonical(self):
        u=uuid.UUID(bytes=hashlib.md5(b"OfflinePlayer:FixtureUser",usedforsecurity=False).digest(),version=3)
        self.assertEqual(hello(L+u.bytes),"canonical")
    def test_other(self):self.assertEqual(hello(L+b"\1"*16),"other")
    def test_malformed(self):
        for data in (L+bytes(15),L+bytes(17),b"\0"+string("bad name")+bytes(16)):
            with self.assertRaises(ValueError):hello(data)
    def test_split(self):
        p=Prelude("c2s")
        for b in frame(H)+frame(L+bytes(16)):p.feed(bytes([b]))
        self.assertEqual(p.result,"nil");self.assertTrue(p.done);self.assertFalse(p.buf)
    def test_no_later_data(self):
        p=Prelude("c2s");p.feed(frame(H)+frame(L+bytes(16))+b"later")
        p.feed(b"more");self.assertEqual(p.result,"nil");self.assertFalse(p.buf)
    def test_status_not_logged(self):
        p=Prelude("c2s");p.feed(frame(H[:-1]+b"\1"))
        self.assertEqual(p.result,"not-login-778");self.assertFalse(p.buf)
    def test_auth_flag(self):
        for x,mode in ((0,"offline"),(1,"online")):
            p=Prelude("s2c");p.feed(frame(C+bytes([x])))
            self.assertEqual(p.result,mode);self.assertFalse(p.buf)
    def test_bad_flag(self):
        with self.assertRaises(ValueError):challenge(C+b"\2")
    def test_excessive(self):
        p=Prelude("c2s");p.feed(vint(5000));self.assertEqual(p.result,"malformed")
    def test_noncanonical(self):
        with self.assertRaises(ValueError):varint(b"\x80\0")
if __name__=="__main__":unittest.main()
