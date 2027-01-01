# SPDX-License-Identifier: AGPL-3.0-or-later
"""Offline exact packet/state tests for protocol 759."""
import struct
import unittest
from unittest.mock import Mock, call, patch
from types import SimpleNamespace

from live_stack_boot import NAME, offline_uuid, vint, string
from live_hzl_auth import FixtureError
from live_auth_759 import (Client759, CB, SB, SETTINGS, profile_759, unsigned_command,
                           position_759, chat_help, health_759, normalization_markers)
from live_auth_393 import MAX_QUERIES

PROFILE=offline_uuid(NAME).bytes+string(NAME)
POSE=(1.,2.,3.,4.,5.)
POSITION=struct.pack(">3d2fB",*POSE,0)


def client():
    c=object.__new__(Client759)
    c.name=NAME
    c.protocol=759
    c.state="login"
    c.compression=None
    c.closed=c.login_completed=c.world_proven=False
    c.play_logins=c.chunks=c.help_responses=c.keepalives=c.death_packets=c.respawns=c.negative_teleport_ids=0
    c.position=(0.,0.,0.,0.,0.)
    c.query_ids=set()
    c.send=Mock()
    return c


class Auth759FixtureTest(unittest.TestCase):
    def test_reviewed_ids_and_settings(self):
        self.assertEqual(CB,dict(login=0x23,chat=0x5f,health=0x52,respawn=0x3b,position=0x36,
            chunk=0x1f,disconnect=0x17,keepalive=0x1e,combat_kill=0x33))
        self.assertEqual(SB,dict(accept=0,command=3,settings=7,keep_reply=0x11,move=0x14))
        self.assertEqual(SETTINGS,bytes.fromhex("05656e5f55530200017f010001"))

    def test_exact_handshake_and_absent_key_hello(self):
        via=SimpleNamespace(ready=True,process=Mock(),port=25565)
        via.process.poll.return_value=None
        sock=Mock()
        with patch("live_auth_759.socket.create_connection",return_value=sock):
            c=Client759(via)
        self.assertEqual(c.protocol,759)
        self.assertEqual(sock.sendall.call_args_list,[
             call(bytes.fromhex("1000f705096c6f63616c686f737463dd02")),
             call(bytes.fromhex("0e000b466978747572655573657200"))])

    def test_binary_profile_zero_or_framed_properties(self):
        self.assertEqual(profile_759(PROFILE+b"\0"),offline_uuid(NAME))
        p=PROFILE+b"\2"+string("fixture")+string("value")+b"\0"+string("fixture2")+string("v")+b"\1"+string("synthetic")
        self.assertEqual(profile_759(p),offline_uuid(NAME))

    def test_profile_rejects_nil_name_bad_flags_and_lengths(self):
        for bad in (b"\0"*16+string(NAME)+b"\0",offline_uuid(NAME).bytes+string("Other")+b"\0",
                    PROFILE+b"\x80\0",PROFILE+b"\x21",PROFILE+b"\0\0",
                    PROFILE+b"\1"+string("k")+string("v")+b"\2",PROFILE+b"\1"):
            with self.assertRaises((FixtureError,EOFError,ValueError)):
                profile_759(bad)

    def test_unsigned_command_exact_shape_and_policy(self):
        body=unsigned_command("bukkit:help",1234,2**64-1)
        self.assertEqual(body,string("bukkit:help")+struct.pack(">qQ",1234,2**64-1)+b"\0\0")
        for arguments in (("/bukkit:help",1,0),("say hi",1,0),("bukkit:help",0,0),("bukkit:help",1,-1)):
            with self.assertRaises(FixtureError):
                unsigned_command(*arguments)

    def test_command_dispatch_requires_play_and_no_signature(self):
        c=client()
        with self.assertRaises(FixtureError):
            c.command("bukkit:help")
        c.state="play";c.login_completed=True;c.play_logins=1
        with patch("live_auth_759.time.time_ns",return_value=1234000000),patch("live_auth_759.secrets.randbits",return_value=99):
            c.command("bukkit:help")
        c.send.assert_called_once_with(3,unsigned_command("bukkit:help",1234,99))

    def test_signed_teleport_and_dismount_suffix(self):
        for flag in (b"\0",b"\1"):
            pose,ack,move=position_759(POSITION+bytes.fromhex("ffffffff0f")+flag,(0.,)*5)
            self.assertEqual((pose,ack,move),(POSE,bytes.fromhex("ffffffff0f"),struct.pack(">3d2fB",*POSE,1)))
        for bad in (POSITION+b"\0",POSITION+b"\0\2",POSITION+b"\x80\0\0"):
            with self.assertRaises(FixtureError):
                position_759(bad,(0.,)*5)

    def test_system_chat_varint_position(self):
        self.assertTrue(chat_help(string('{"text":"Help:"}')+b"\1"))
        self.assertFalse(chat_help(string('{"text":"Help:"}')+b"\2"))
        for suffix in (b"\3",b"\x81\0",b"\1\0"):
            with self.assertRaises(FixtureError):
                chat_help(string('{"text":"Help:"}')+suffix)

    def test_health_exact_fields(self):
        self.assertEqual(health_759(struct.pack(">f",20.)+b"\x14"+struct.pack(">f",5.)),20.)
        for bad in (b"\0"*8,struct.pack(">f",20.)+b"\x15"+struct.pack(">f",5.),struct.pack(">f",float("inf"))+b"\0"+b"\0"*4):
            with self.assertRaises(FixtureError):
                health_759(bad)

    def test_login_dispatch_and_refusal(self):
        c=client()
        with self.assertRaises(FixtureError):
            c.handle_login(1,b"")
        c.handle_login(3,vint(256))
        self.assertEqual(c.compression,256)
        with self.assertRaises(FixtureError):
            c.handle_login(3,vint(256))
        c.handle_login(4,b"\x01"+string("fixture:optional")+b"data")
        c.send.assert_called_once_with(2,b"\x01\0")
        with self.assertRaises(FixtureError):
            c.handle_login(4,b"\x01"+string("fixture:optional"))
        c.query_ids=set(range(MAX_QUERIES))
        with self.assertRaises(FixtureError):
            c.handle_login(4,vint(MAX_QUERIES)+string("fixture:optional"))
        with patch("builtins.print"):
            c.handle_login(2,PROFILE+b"\0")
        self.assertEqual(c.state,"play")
        self.assertTrue(c.login_completed)

    def test_play_exact_dispatch(self):
        c=client()
        c.handle_play(0x23,b"")
        c.handle_play(0x1e,b"\xff"*8)
        c.handle_play(0x36,POSITION+bytes.fromhex("ffffffff0f")+b"\0")
        c.handle_play(0x5f,string('{"text":"Help:"}')+b"\1")
        self.assertEqual(c.send.call_args_list,[call(7,SETTINGS),call(0x11,b"\xff"*8),
              call(0,bytes.fromhex("ffffffff0f")),call(0x14,struct.pack(">3d2fB",*POSE,1))])
        self.assertEqual((c.play_logins,c.keepalives,c.negative_teleport_ids,c.help_responses),(1,1,1,1))

    def test_play_other_state_and_death(self):
        c=client()
        c.handle_play(0x1f,b"\0"*17);c.handle_play(0x1f,b"\0"*16)
        c.handle_play(0x3b,b"")
        c.handle_play(0x52,b"\0"*9)
        c.handle_play(0x33,b"")
        c.handle_play(0x17,b"")
        self.assertEqual((c.chunks,c.respawns,c.death_packets,c.closed),(1,1,2,True))

    def test_exact_only_759_normalization(self):
        enabled="HZLVPS_LEGACY enabled loopback fixture only\n"
        marker="HZLVPS_LEGACY normalized protocol="
        good=enabled+(marker+"759\n")*3
        with patch("builtins.print"):
            self.assertTrue(normalization_markers(good))
            for bad in (good+marker+"5\n",good+marker+"759\n",good+enabled,
                        good.replace("759","7590"),enabled+marker+"759\n",good+"HZLVPS_LEGACY rejected invalid hello\n"):
                self.assertFalse(normalization_markers(bad))


if __name__=="__main__":
    unittest.main()
