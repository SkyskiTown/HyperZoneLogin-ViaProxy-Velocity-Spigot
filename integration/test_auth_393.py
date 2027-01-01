# SPDX-License-Identifier: AGPL-3.0-or-later
"""Offline exact-byte and state-dispatch assertions; no live clients."""
import struct
import unittest
from unittest.mock import Mock, call, patch
from types import SimpleNamespace

from live_stack_boot import NAME, offline_uuid, string, vint
from live_hzl_auth import FixtureError
from live_auth_393 import (Client393, CB, SB, SETTINGS, MAX_QUERY_PAYLOAD,
                           MAX_QUERIES, refused_login_query, chat_help, normalization_markers)

ENABLED="HZLVPS_LEGACY enabled loopback fixture only\n"
MARKER="HZLVPS_LEGACY normalized protocol="
CHANNEL=string("fixture:optional")


def dummy_client():
    client=object.__new__(Client393)
    client.name=NAME
    client.protocol=393
    client.state="login"
    client.compression=None
    client.closed=False
    client.login_completed=False
    client.play_logins=client.chunks=client.help_responses=client.keepalives=client.death_packets=client.respawns=0
    client.position=(0.,0.,0.,0.,0.)
    client.negative_teleport_ids=0
    client.query_ids=set()
    client.send=Mock()
    return client


class Auth393FixtureTest(unittest.TestCase):
    def test_reviewed_393_packet_ids(self):
        self.assertEqual(CB,dict(login=0x25,chat=0x0e,health=0x44,respawn=0x38,
                                position=0x32,chunk=0x22,disconnect=0x1b,keepalive=0x21,combat=0x2f))
        self.assertEqual(SB,dict(accept=0,chat=2,settings=4,keep_reply=0x0e,move=0x11))
        self.assertEqual(SETTINGS,bytes.fromhex("05656e5f55530200017f01"))

    def test_client_uses_exact_393_handshake_and_hello(self):
        process=Mock()
        process.poll.return_value=None
        sock=Mock()
        via=SimpleNamespace(ready=True,process=process,port=25565)
        with patch("live_auth_393.socket.create_connection",return_value=sock) as connect:
            c=Client393(via)
        connect.assert_called_once_with(("127.0.0.1",25565),timeout=5)
        self.assertEqual(c.protocol,393)
        self.assertEqual(sock.sendall.call_args_list,[
            call(bytes.fromhex("10008903096c6f63616c686f737463dd02")),
            call(bytes.fromhex("0d000b4669787475726555736572")),
        ])

    def test_query_response_always_absent_and_exact_signed_id(self):
        for raw in (b"\0",bytes.fromhex("ac02"),bytes.fromhex("ffffffff0f")):
            tx,answer=refused_login_query(raw+CHANNEL+b"\x01\x02")
            self.assertEqual(answer,raw+b"\0")
            self.assertEqual(vint(tx),raw)

    def test_invalid_login_query_is_rejected(self):
        bad=(b"\x80\0"+CHANNEL, vint(0x100000000)+CHANNEL,
             b"\0"+string("invalid channel"), b"\0"+CHANNEL+b"x"*(MAX_QUERY_PAYLOAD+1),
             b"\0\x80\0")
        for data in bad:
            with self.assertRaises((FixtureError,ValueError,EOFError)):
                refused_login_query(data)

    def test_login_query_dispatch_duplicate_and_limit(self):
        c=dummy_client()
        c.handle_login(4,b"\x01"+CHANNEL+b"payload")
        c.send.assert_called_once_with(2,b"\x01\0")
        self.assertEqual(c.query_ids,{1})
        with self.assertRaises(FixtureError):
            c.handle_login(4,b"\x01"+CHANNEL)
        c.query_ids=set(range(MAX_QUERIES))
        with self.assertRaises(FixtureError):
            c.handle_login(4,vint(MAX_QUERIES)+CHANNEL)
        self.assertEqual(c.send.call_count,1)

    def test_393_login_profile_compression_and_no_ack(self):
        c=dummy_client()
        with self.assertRaises(FixtureError):
            c.handle_login(1,b"")
        c.handle_login(3,bytes.fromhex("8002"))
        self.assertEqual(c.compression,256)
        with self.assertRaises(FixtureError):
            c.handle_login(3,b"\x01")
        with patch("builtins.print"):
            c.handle_login(2,string(str(offline_uuid(NAME)))+string(NAME))
        self.assertEqual(c.state,"play")
        self.assertTrue(c.login_completed)
        c.send.assert_not_called()

    def test_new_play_login_and_heartbeat_ids_not_340_ids(self):
        c=dummy_client()
        c.handle_play(0x23,b"")  # old 340 join ID
        c.handle_play(0x1f,b"\0"*8)  # old 340 keepalive ID
        c.send.assert_not_called()
        c.handle_play(0x25,b"")
        longbits=struct.pack(">q",-1)
        c.handle_play(0x21,longbits)
        self.assertEqual(c.send.call_args_list,[call(4,SETTINGS),call(0x0e,longbits)])
        self.assertEqual((c.play_logins,c.keepalives),(1,1))
        with self.assertRaises(FixtureError):
            c.handle_play(0x21,b"\0")

    def test_signed_position_dispatch_and_correct_move_id(self):
        c=dummy_client()
        body=struct.pack(">3d2fB",1.,2.,3.,4.,5.,0)
        c.handle_play(0x32,body+bytes.fromhex("ffffffff0f"))
        self.assertEqual(c.position,(1.,2.,3.,4.,5.))
        self.assertEqual(c.negative_teleport_ids,1)
        self.assertEqual(c.send.call_args_list,[
            call(0x00,bytes.fromhex("ffffffff0f")),
            call(0x11,struct.pack(">3d2fB",1.,2.,3.,4.,5.,1))
        ])

    def test_chat_393_has_component_and_position_only(self):
        self.assertTrue(chat_help(string('{"text":"Help:"}')+b"\x01"))
        self.assertFalse(chat_help(string('{"text":"waiting"}')+b"\0"))
        for unexpected in (b"",b"\x03",b"\x01"+bytes(16)):
            with self.assertRaises(FixtureError):
                chat_help(string('{"text":"Help:"}')+unexpected)
        c=dummy_client()
        c.handle_play(0x0e,string('{"text":"Help:"}')+b"\x01")
        self.assertEqual(c.help_responses,1)

    def test_command_stays_synthetic_and_requires_play(self):
        c=dummy_client()
        with self.assertRaises(FixtureError):
            c.command("bukkit:help")
        c.state="play"
        c.login_completed=True
        c.play_logins=1
        with self.assertRaises(FixtureError):
            c.command("say hello")
        c.command("bukkit:help")
        c.send.assert_called_once_with(0x02,string("/bukkit:help"))

    def test_play_chunk_health_and_disconnect_classification(self):
        c=dummy_client()
        c.handle_play(0x22,b"\0"*16)
        c.handle_play(0x22,b"\0"*17)
        c.handle_play(0x38,b"")
        c.handle_play(0x44,struct.pack(">f",0.))
        c.handle_play(0x2f,b"\x02")
        c.handle_play(0x1b,b"")
        self.assertEqual((c.chunks,c.respawns,c.death_packets,c.closed),(1,1,2,True))

    def test_exact_only_393_normalization(self):
        good=ENABLED+(MARKER+"393\n")*3
        with patch("builtins.print"):
            self.assertTrue(normalization_markers(good))
            for bad in (good+MARKER+"340\n",good+MARKER+"393\n",
                        good+ENABLED,good.replace("393","3930"),
                        ENABLED+MARKER+"393\n",good+"HZLVPS_LEGACY rejected invalid hello\n"):
                self.assertFalse(normalization_markers(bad))


if __name__=="__main__":
    unittest.main()
