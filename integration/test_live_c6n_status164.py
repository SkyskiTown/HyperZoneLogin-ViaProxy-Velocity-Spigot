# SPDX-License-Identifier: AGPL-3.0-or-later
import struct
import unittest
from live_c6n_status164 import old_ping,old_login,old_string,decode_old,projection,literal_component

class Status164FixtureTests(unittest.TestCase):
    def test_old_request_bytes(self):
        self.assertEqual(old_ping(23456),
            bytes.fromhex("fe01fa000b004d0043007c00500069006e00670048006f00730074"
                          "00194e0009003100320037002e0030002e0030002e003100005ba0"))
    def test_login_discriminator(self):
        self.assertTrue(old_login(23456).startswith(bytes.fromhex("024e")))
        self.assertTrue(old_login(23456).endswith(struct.pack(">i",23456)))
    def test_decode_old(self):
        s="§1\0"+"778\0Fixture\0Literal\0"+"0\0"+"12"
        self.assertEqual(decode_old(b"\xff"+old_string(s)),(778,"Fixture","Literal",0,12))
    def test_decode_invalid(self):
        for value in (b"\xff\x00\x01",b"\x01"+old_string("x"),b"\xff"+old_string("§1\0a\0b\0c\0d\0e")):
            with self.assertRaises(ValueError):decode_old(value)
    def test_direct_projection(self):
        fixture={"version":{"protocol":778,"name":"Example"},"players":{"online":0,"max":8},
                 "description":{"text":"Fixture ","extra":[{"text":"only"}]}}
        self.assertEqual(projection(fixture),(778,"Example","Fixture only",0,8))
        fixture["version"]["protocol"]=78
        with self.assertRaises(ValueError):projection(fixture)
        with self.assertRaises(ValueError):literal_component({"translate":"key","text":"x"})
