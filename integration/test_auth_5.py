# SPDX-License-Identifier: AGPL-3.0-or-later
"""Offline exact framing and dispatch assertions for protocol 5."""
import math
import struct
import unittest
import zlib
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from live_stack_boot import NAME, offline_uuid, string
from live_hzl_auth import FixtureError
from live_auth_5 import (Client5, CB, SB, SETTINGS, EYE_OFFSET, keepalive_reply,
                         position_reply, chat_help, single_columns, bulk_columns,
                         column_size, normalization_markers)


def client():
    c=object.__new__(Client5)
    c.name=NAME
    c.protocol=5
    c.state="login"
    c.compression=None
    c.closed=c.login_completed=c.world_proven=False
    c.play_logins=c.chunks=c.help_responses=c.keepalives=c.death_packets=c.respawns=c.positions=0
    c.position=(0.,0.,0.,0.,0.)
    c.send=Mock()
    return c


def single(mask=1,add=0,full=1,sky=True):
    body=zlib.compress(bytes(column_size(mask,add,sky,full)))
    return struct.pack(">iiBHHi",1,2,full,mask,add,len(body))+body


def bulk(masks=(1,2),sky=True):
    body=zlib.compress(bytes(sum(column_size(mask,0,sky,True) for mask in masks)))
    metadata=b"".join(struct.pack(">iiHH",i,0,mask,0) for i,mask in enumerate(masks))
    return struct.pack(">hiB",len(masks),len(body),sky)+body+metadata


class Auth5FixtureTest(unittest.TestCase):
    def test_exact_ids_and_settings(self):
        self.assertEqual(CB,dict(keepalive=0,login=1,chat=2,health=6,respawn=7,
                                 position=8,chunk=0x21,bulk=0x26,disconnect=0x40))
        self.assertEqual(SB,dict(keep_reply=0,chat=1,move=6,settings=0x15))
        self.assertEqual(SETTINGS,bytes.fromhex("05656e5f55530200010001"))

    def test_fixed_handshake_and_hello(self):
        process=Mock()
        process.poll.return_value=None
        sock=Mock()
        via=SimpleNamespace(ready=True,process=process,port=25565)
        with patch("live_auth_5.socket.create_connection",return_value=sock) as connect:
            c=Client5(via)
        connect.assert_called_once_with(("127.0.0.1",25565),timeout=5)
        self.assertEqual(c.protocol,5)
        self.assertEqual(sock.sendall.call_args_list,[
            call(bytes.fromhex("0f0005096c6f63616c686f737463dd02")),
            call(bytes.fromhex("0d000b4669787475726555736572"))])

    def test_uncompressed_wire(self):
        c=client()
        c.s=Mock()
        Client5.send(c,0,b"\xff"*4)
        c.s.sendall.assert_called_once_with(b"\x05\0"+b"\xff"*4)
        c.compression=256
        with self.assertRaises(FixtureError):
            Client5.send(c,0,b"\0"*4)

    def test_login_profile_no_compression_or_query(self):
        c=client()
        for pid in (1,3,4,5):
            with self.assertRaises(FixtureError):
                c.handle_login(pid,b"")
        with patch("builtins.print"):
            c.handle_login(2,string(str(offline_uuid(NAME)))+string(NAME))
        self.assertTrue(c.login_completed)
        self.assertEqual(c.state,"play")
        self.assertIsNone(c.compression)
        c.send.assert_not_called()

    def test_login_rejects_nil_wrong_name_and_undashed_uuid(self):
        for identity,name in (("00000000-0000-0000-0000-000000000000",NAME),
                              (str(offline_uuid(NAME)),"OtherUser"),
                              (offline_uuid(NAME).hex,NAME)):
            c=client()
            with self.assertRaises(FixtureError):
                c.handle_login(2,string(identity)+string(name))
            self.assertFalse(c.login_completed)

    def test_signed_32_bit_keepalive(self):
        for n in (0,1,-1,-2147483648,2147483647):
            body=struct.pack(">i",n)
            self.assertEqual(keepalive_reply(body),body)
        for body in (b"",b"\xff",b"\0"*8,b"\0"*5):
            with self.assertRaises(FixtureError):
                keepalive_reply(body)

    def test_pose_exact_feet_and_stance_order(self):
        self.assertEqual(EYE_OFFSET,1.6200000047683716)
        for ground in (0,1):
            pose,move=position_reply(struct.pack(">3d2fB",1.,64.+EYE_OFFSET,3.,45.,-15.,ground))
            self.assertEqual(pose,(1.,64.,3.,45.,-15.))
            self.assertEqual(move,struct.pack(">4d2fB",1.,64.,64.+EYE_OFFSET,3.,45.,-15.,ground))

    def test_pose_refuses_bad_length_boolean_and_nonfinite(self):
        for data in (b"",b"\0"*34,struct.pack(">3d2fB",0.,0.,0.,0.,0.,2),
                     struct.pack(">3d2fB",0.,math.inf,0.,0.,0.,1),
                     struct.pack(">3d2fB",0.,0.,0.,math.nan,0.,1)):
            with self.assertRaises(FixtureError):
                position_reply(data)

    def test_chunk_valid_streams_and_unload_not_terrain(self):
        self.assertEqual(single_columns(single()),1)
        self.assertEqual(single_columns(single(3,1,0,False)),1)
        self.assertEqual(single_columns(single(0)),0)
        self.assertEqual(bulk_columns(bulk()),2)
        self.assertEqual(bulk_columns(bulk((0,1,0),False)),1)

    def test_invalid_chunk_size_mask_stream_and_bulk(self):
        good=single()
        for data in (good[:16],good+b"x",good[:17]+b"x"*(len(good)-17),
                     good[:11]+b"\x00\x02"+good[13:]):
            with self.assertRaises(FixtureError):
                single_columns(data)
        good=bulk()
        for data in (good[:6],good[:-1],b"\0\0"+good[2:],good[:6]+b"\2"+good[7:]):
            with self.assertRaises(FixtureError):
                bulk_columns(data)

    def test_chat_no_position_suffix(self):
        self.assertTrue(chat_help(string('{"text":"Help:"}')))
        self.assertFalse(chat_help(string('{"text":"waiting"}')))
        with self.assertRaises(FixtureError):
            chat_help(string('{"text":"Help:"}')+b"\0")

    def test_play_keepalive_settings_position_and_chat_dispatch(self):
        c=client()
        c.handle_play(1,b"")
        c.handle_play(0,b"\xff"*4)
        c.handle_play(8,struct.pack(">3d2fB",1.,2.+EYE_OFFSET,3.,4.,5.,1))
        c.handle_play(2,string('{"text":"Help:"}'))
        self.assertEqual(c.send.call_args_list,[call(0x15,SETTINGS),call(0,b"\xff"*4),
             call(6,struct.pack(">4d2fB",1.,2.,2.+EYE_OFFSET,3.,4.,5.,1))])
        self.assertEqual((c.play_logins,c.keepalives,c.positions,c.help_responses),(1,1,1,1))

    def test_play_chunks_health_respawn_disconnect(self):
        c=client()
        c.handle_play(0x21,single())
        c.handle_play(0x26,bulk())
        c.handle_play(0x21,single(0))
        c.handle_play(7,b"")
        c.handle_play(6,struct.pack(">fhf",0.,20,5.))
        with self.assertRaises(FixtureError):
            c.handle_play(6,b"\0"*4)
        with self.assertRaises(FixtureError):
            c.handle_play(6,struct.pack(">fhf",math.inf,20,5.))
        c.handle_play(0x40,b"")
        self.assertEqual((c.chunks,c.respawns,c.death_packets,c.closed),(3,1,1,True))

    def test_only_fixed_command_policy_after_join(self):
        c=client()
        with self.assertRaises(FixtureError):
            c.command("bukkit:help")
        c.state="play"
        c.login_completed=True
        c.play_logins=1
        with self.assertRaises(FixtureError):
            c.command("say hello")
        c.command("bukkit:help")
        c.send.assert_called_once_with(1,string("/bukkit:help"))

    def test_exact_only_three_protocol5_markers(self):
        enabled="HZLVPS_LEGACY enabled loopback fixture only\n"
        marker="HZLVPS_LEGACY normalized protocol="
        good=enabled+(marker+"5\n")*3
        with patch("builtins.print"):
            self.assertTrue(normalization_markers(good))
            for bad in (good+marker+"393\n", good+marker+"5\n", good+enabled,
                        good.replace("=5","=50"), enabled+marker+"5\n",
                        good+"HZLVPS_LEGACY rejected invalid hello\n"):
                self.assertFalse(normalization_markers(bad))


if __name__=="__main__":
    unittest.main()
