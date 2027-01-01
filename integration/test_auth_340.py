# SPDX-License-Identifier: AGPL-3.0-or-later
import math
import struct
import unittest
import uuid
from unittest.mock import patch

from live_stack_boot import NAME, offline_uuid, string, vint
from live_hzl_auth import FixtureError
from live_auth_340 import (CB, SB, SETTINGS, policy_command, compression_threshold,
                           login_profile, keepalive_reply, position_reply, persisted,
                           normalization_markers)

CANONICAL = offline_uuid(NAME)
ENABLED = "HZLVPS_LEGACY enabled loopback fixture only\n"
MARKER = "HZLVPS_LEGACY normalized protocol="


class Auth340FixtureTest(unittest.TestCase):
    def test_reviewed_packet_ids(self):
        self.assertEqual(CB, dict(login=0x23, chat=0x0f, health=0x41, respawn=0x35,
                                  position=0x2f, chunk=0x20, disconnect=0x1a, keepalive=0x1f, combat=0x2d))
        self.assertEqual(SB, dict(accept=0x00, chat=0x02, settings=0x04, keep_reply=0x0b, move=0x0e))
        self.assertEqual(SETTINGS, bytes.fromhex("05656e5f55530200017f01"))

    def test_profile_string_uuid(self):
        self.assertEqual(login_profile(string(str(CANONICAL))+string(NAME)), CANONICAL)

    def test_profile_bad_identity_name_and_trailing(self):
        for data in (string(str(uuid.UUID(int=0)))+string(NAME),
                     string(str(CANONICAL))+string("Other"),
                     CANONICAL.bytes+string(NAME),
                     string(str(CANONICAL))+string(NAME)+b"\0",
                     string("not-a-uuid")+string(NAME)):
            with self.subTest(data=data), self.assertRaises(FixtureError):
                login_profile(data)

    def test_compression_canonical_varint(self):
        self.assertEqual(compression_threshold(bytes.fromhex("8002")),256)
        self.assertEqual(compression_threshold(b"\0"),0)
        for data in (b"\x80\0",b"\0\0",vint(2097152),vint(0xffffffff)):
            with self.subTest(data=data), self.assertRaises(FixtureError):
                compression_threshold(data)

    def test_keepalive_long_roundtrip_signed_extremes(self):
        for value in (0,-1,0x7fffffffffffffff,-0x8000000000000000):
            raw = struct.pack(">q",value)
            self.assertEqual(keepalive_reply(raw),raw)

    def test_short_and_long_keepalive_rejected(self):
        for data in (b"",b"\0"*7,b"\0"*9):
            with self.subTest(length=len(data)), self.assertRaises(FixtureError):
                keepalive_reply(data)

    def test_absolute_pose_and_correct_movement_bytes(self):
        raw=struct.pack(">3d2fB",1.,2.,3.,45.,-10.,0)+bytes.fromhex("ac02")
        pose,ack,move=position_reply(raw,None)
        self.assertEqual(pose,(1.,2.,3.,45.,-10.))
        self.assertEqual(ack,bytes.fromhex("ac02"))
        self.assertEqual(move,struct.pack(">3d2fB",*pose,1))

    def test_signed_teleport_id_boundaries_are_exactly_echoed(self):
        fixed=struct.pack(">3d2fB",1.,2.,3.,4.,5.,0)
        # Java int MAX_VALUE, MIN_VALUE and -1 actual canonical bit patterns.
        for encoded in ("ffffffff07","8080808008","ffffffff0f"):
            data=bytes.fromhex(encoded)
            with self.subTest(encoded=encoded):
                pose,ack,move=position_reply(fixed+data,None)
                self.assertEqual(ack,data)
                self.assertEqual(move,struct.pack(">3d2fB",*pose,1))

    def test_relative_pose(self):
        raw=struct.pack(">3d2fB",1.,2.,3.,4.,5.,0b10101)+b"\x07"
        pose,ack,move=position_reply(raw,(10.,20.,30.,40.,50.))
        self.assertEqual(pose,(11.,2.,33.,4.,55.))
        self.assertEqual(ack,b"\x07")
        self.assertEqual(move,struct.pack(">3d2fB",*pose,1))

    def test_bad_position_rejected(self):
        good=struct.pack(">3d2fB",1.,2.,3.,4.,5.,0)
        previous=(0.,)*5
        invalid=(good,good+b"\x80\0",good+b"\0\0",good+vint(0x100000000),
                 struct.pack(">3d2fB",math.inf,2.,3.,4.,5.,0)+b"\0",
                 struct.pack(">3d2fB",1.,2.,3.,4.,5.,32)+b"\0")
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(FixtureError):
                position_reply(data,previous)
        with self.assertRaises(FixtureError):
            position_reply(struct.pack(">3d2fB",1.,2.,3.,4.,5.,1)+b"\0",None)

    def test_command_allowlist(self):
        a="a"*32
        b="b"*32
        self.assertTrue(policy_command("register "+a+" "+b))
        self.assertTrue(policy_command("login "+a))
        self.assertTrue(policy_command("bukkit:help"))
        for text in ("op FixtureUser","login abc","register "+a+" "+b+" extra","say hello","login "+a+"\n",None):
            self.assertFalse(policy_command(text))

    def test_persisted_credential_not_plaintext_or_nil_profile(self):
        token="a"*32
        good=("nonplaintext-hash","format","id",0)
        self.assertTrue(persisted(good,[(CANONICAL.bytes,)],token))
        self.assertFalse(persisted((token,"format","id",0),[(CANONICAL.bytes,)],token))
        self.assertFalse(persisted(good,[(bytes(16),)],token))
        self.assertFalse(persisted(good,[],token))

    def test_exact_bridge_markers(self):
        good=ENABLED+(MARKER+"340\n")*3
        with patch("builtins.print"):
            self.assertTrue(normalization_markers(good))
            for bad in (good+MARKER+"766\n",good+MARKER+"340\n",good+ENABLED,
                        good.replace("340","3400"),ENABLED+MARKER+"340\n",
                        good+"HZLVPS_LEGACY rejected invalid hello\n"):
                self.assertFalse(normalization_markers(bad))


if __name__=="__main__":
    unittest.main()
