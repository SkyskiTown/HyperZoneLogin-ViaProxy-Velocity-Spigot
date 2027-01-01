# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exact offline packet and state regressions for isolated 1.20.6."""
import io
import struct
import unittest
from unittest.mock import Mock, call, patch
from types import SimpleNamespace

from live_stack_boot import NAME, offline_uuid, vint, string
from live_hzl_auth import FixtureError
from live_auth_766 import (Client766, CB, SB, CONFIG_CB, CONFIG_SB, SETTINGS, profile_766,
                           unsigned_command, empty_cookie, known_packs, batch_reply, int_echo,
                           system_help, normalization_markers)
from live_auth_340 import position_reply

PROFILE=offline_uuid(NAME).bytes+string(NAME)+b"\0"
POSE=(1.,2.,3.,4.,5.)


def client():
    c=object.__new__(Client766)
    c.name=NAME
    c.protocol=766
    c.state="login"
    c.compression=None
    c.closed=c.login_completed=c.world_proven=False
    c.play_logins=c.chunks=c.help_responses=c.keepalives=c.death_packets=c.respawns=0
    c.reconfigurations=c.config_completions=c.registries=c.known_pack_requests=0
    c.chunk_batches=c.batch_starts=c.negative_teleport_ids=c.cookie_requests=0
    c.last_chunk_cycle=-1
    c.position=(0.,0.,0.,0.,0.)
    c.strict_error=None
    c.query_ids=set()
    c.send=Mock()
    return c


def nbt_string(s):
    raw=s.encode()
    return struct.pack(">H",len(raw))+raw


class Auth766FixtureTest(unittest.TestCase):
    def test_reviewed_ids_and_settings(self):
        self.assertEqual((CB["login"],CB["position"],CB["chat"],CB["reconfigure"]),(0x2b,0x40,0x6c,0x69))
        self.assertEqual((SB["command"],SB["batch_reply"],SB["reconfigure"],SB["keep_reply"],SB["move"]),(4,8,12,24,27))
        self.assertEqual((CONFIG_CB["packs"],CONFIG_SB["packs"]),(14,7))
        self.assertEqual(SETTINGS,bytes.fromhex("05656e5f55530200017f010001"))

    def test_exact_handshake_and_uuid_login(self):
        via=SimpleNamespace(ready=True,process=Mock(),port=25565)
        via.process.poll.return_value=None
        sock=Mock()
        with patch("live_auth_766.socket.create_connection",return_value=sock):
            c=Client766(via)
        self.assertEqual(c.protocol,766)
        self.assertEqual(sock.sendall.call_args_list,[
            call(bytes.fromhex("1000fe05096c6f63616c686f737463dd02")),
            call(bytes.fromhex("1d000b4669787475726555736572")+offline_uuid(NAME).bytes)])

    def test_profile_binary_identity_and_strict_flag(self):
        for b in (0,1):
            self.assertEqual(profile_766(PROFILE+bytes([b])),(offline_uuid(NAME),bool(b)))
        signed=offline_uuid(NAME).bytes+string(NAME)+b"\1"+string("fixture")+string("value")+b"\1"+string("signature")+b"\0"
        self.assertEqual(profile_766(signed),(offline_uuid(NAME),False))

    def test_invalid_profile_and_strict_flag(self):
        for bad in (PROFILE,PROFILE+b"\2",PROFILE+b"\0\0",b"\0"*16+string(NAME)+b"\0\1",
                    offline_uuid(NAME).bytes+string("Other")+b"\0\1"):
            with self.assertRaises((FixtureError,EOFError,ValueError)):
                profile_766(bad)

    def test_login_ack_configuration_order_and_compression(self):
        c=client()
        c.handle_login(3,vint(256))
        c.handle_login(2,PROFILE+b"\1")
        self.assertEqual(c.compression,256)
        self.assertEqual(c.state,"config")
        self.assertEqual(c.send.call_args_list,[call(3),call(0,SETTINGS)])
        self.assertTrue(c.login_completed)
        self.assertEqual(c.config_completions,0)
        with self.assertRaises(FixtureError):
            c.command("bukkit:help")
        c.handle_config(3,b"")
        self.assertEqual(c.state,"play")
        self.assertEqual(c.config_completions,1)
        c.send.assert_called_with(3)

    def test_login_rejects_encryption_unknown_and_duplicate(self):
        c=client()
        for pid,data in [(1,b""),(6,b"")]:
            with self.assertRaises(FixtureError):
                c.handle_login(pid,data)
        c.handle_login(3,vint(256))
        with self.assertRaises(FixtureError):
            c.handle_login(3,vint(256))

    def test_optional_query_refusal_and_cookie_no_value(self):
        c=client()
        c.handle_login(4,vint(9)+string("fixture:query")+b"xyz")
        c.handle_login(5,string("fixture:key"))
        self.assertEqual(c.send.call_args_list,[call(2,vint(9)+b"\0"),call(4,string("fixture:key")+b"\0")])
        with self.assertRaises(FixtureError):
            c.handle_login(4,vint(9)+string("fixture:query"))

    def test_known_packs_empty_and_triples(self):
        self.assertEqual(known_packs(b"\0"),b"\0")
        self.assertEqual(known_packs(b"\1"+string("minecraft")+string("core")+string("1.20.6")),b"\0")
        for bad in (b"\0\0",vint(257),b"\1"+string("minecraft"),b"\x80\0"):
            with self.assertRaises((FixtureError,EOFError,ValueError)):
                known_packs(bad)

    def test_config_packs_keepalive_ping_and_cookie(self):
        c=client()
        c.state="config"
        c.handle_config(14,b"\1"+string("minecraft")+string("core")+string("1.20.6"))
        c.handle_config(4,struct.pack(">q",-12))
        c.handle_config(5,struct.pack(">i",-13))
        c.handle_config(0,string("fixture:key"))
        self.assertEqual(c.send.call_args_list,[call(7,b"\0"),call(4,struct.pack(">q",-12)),
                    call(5,struct.pack(">i",-13)),call(1,string("fixture:key")+b"\0")])
        self.assertEqual((c.known_pack_requests,c.keepalives,c.cookie_requests),(1,1,1))

    def test_cookie_validation_and_no_external_targets(self):
        for bad in (string("invalid"),string("fixture:key")+b"\1",b"\x80\0"):
            with self.assertRaises((FixtureError,EOFError,ValueError)):
                empty_cookie(bad)
        c=client()
        for pid in (CONFIG_CB["resource_push"],CONFIG_CB["transfer"]):
            with self.assertRaises(FixtureError):
                c.handle_config(pid,b"")
        for pid in (CB["resource_pack"],CB["transfer"]):
            with self.assertRaises(FixtureError):
                c.handle_play(pid,b"")

    def test_play_reconfiguration_ack_before_config_settings(self):
        c=client()
        c.state="play";c.login_completed=True;c.config_completions=1;c.play_logins=1
        c.handle_play(CB["reconfigure"],b"")
        self.assertEqual(c.state,"config")
        self.assertEqual(c.reconfigurations,1)
        self.assertEqual(c.send.call_args_list,[call(12),call(0,SETTINGS)])
        c.handle_config(3,b"")
        self.assertEqual((c.state,c.config_completions),("play",2))
        with self.assertRaises(FixtureError):
            c.handle_config(3,b"")

    def test_unsigned_command_id_and_policy(self):
        self.assertEqual(unsigned_command("bukkit:help"),string("bukkit:help"))
        for text in ("/bukkit:help","say hi","login x"):
            with self.assertRaises(FixtureError):
                unsigned_command(text)
        c=client()
        c.state="play";c.login_completed=True;c.play_logins=1
        c.command("bukkit:help")
        c.send.assert_called_once_with(4,string("bukkit:help"))

    def test_signed_teleport_id_movement_and_keepalive(self):
        c=client();c.state="play"
        c.handle_play(CB["position"],struct.pack(">3d2fB",*POSE,0)+vint(0xffffffff))
        c.handle_play(CB["keepalive"],struct.pack(">q",-123))
        self.assertEqual(c.send.call_args_list,[call(0,vint(0xffffffff)),call(0x1b,struct.pack(">3d2fB",*POSE,1)),
                   call(0x18,struct.pack(">q",-123))])
        self.assertEqual(c.position,POSE);self.assertEqual(c.negative_teleport_ids,1)

    def test_chunk_batch_ack_and_invalid_lengths(self):
        c=client();c.state="play";c.reconfigurations=1
        c.handle_play(CB["batch_start"],b"")
        c.handle_play(CB["chunk"],b"\0"*17)
        c.handle_play(CB["batch_end"],vint(1))
        c.send.assert_called_once_with(8,struct.pack(">f",8.0))
        self.assertEqual((c.chunks,c.last_chunk_cycle,c.batch_starts,c.chunk_batches),(1,1,1,1))
        for bad in (vint(8193),b"\x80\0",b"\0\0"):
            with self.assertRaises(FixtureError):
                batch_reply(bad)
        with self.assertRaises(FixtureError):
            int_echo(b"\0"*8)

    def test_nbt_visible_text_and_overlay(self):
        self.assertTrue(system_help(b"\x08"+nbt_string("Help: Commands")+b"\0"))
        self.assertFalse(system_help(b"\x08"+nbt_string("Help:")+b"\1"))
        compound=b"\x0a\x08"+nbt_string("text")+nbt_string("Help:")+b"\0"
        self.assertTrue(system_help(compound+b"\0"))
        hover=b"\x0a\x08"+nbt_string("text")+nbt_string("No help")+b"\x08"+nbt_string("insertion")+nbt_string("Help:")+b"\0\0"
        self.assertFalse(system_help(hover))
        nested=b"\x0a\x08"+nbt_string("text")+nbt_string("Hel")+b"\x09"+nbt_string("extra")+b"\x08"+struct.pack(">i",1)+nbt_string("p:")+b"\0\0"
        self.assertTrue(system_help(nested))

    def test_nbt_mixed_list_singleton_wrapper_visible_only(self):
        # Network NBT mixed list compounds: named actual text or a singleton
        # empty-name string, per pinned ComponentHolder serializer.
        import collections
        from live_auth_766 import system_chat_text
        string=lambda name,value: b"\x08"+nbt_string(name)+nbt_string(value)
        hzl=(b"\x0a"+string("text","")+b"\x09"+nbt_string("extra")+b"\x0a"+struct.pack(">i",2)+
             string("","[HyperZoneLogin] ")+b"\0"+string("","Login successful!")+b"\0"+b"\0\0")
        evidence=collections.Counter()
        self.assertEqual(system_chat_text(hzl,evidence=evidence),"[HyperZoneLogin] Login successful!")
        self.assertEqual(evidence["wrapped_visible"],2)
        self.assertFalse(system_help(b"\x0a"+string("text","Not help")+b"\x0a"+nbt_string("hoverEvent")+
                                     string("","Help:")+b"\0\0\0"))
        ambiguous=b"\x0a"+string("","Help:")+string("text","Not help")+b"\0\0"
        self.assertFalse(system_help(ambiguous))
        # A valid wrapper in an overlay may never satisfy visible chat.
        self.assertEqual(system_chat_text(hzl[:-1]+b"\1"),"")

    def test_nbt_bounds_trailing_and_death(self):
        for bad in (b"\x08\0\x04ab",b"\x08"+nbt_string("Help:")+b"\2",
                    b"\x08"+nbt_string("Help:")+b"\0\0",b"\x09\x08"+struct.pack(">i",65537)+b"\0"):
            with self.assertRaises((FixtureError,ValueError,EOFError)):
                system_help(bad)
        c=client()
        c.handle_play(CB["chat"],b"\x08"+nbt_string("Help:")+b"\0")
        c.handle_play(CB["health"],struct.pack(">f",0)+vint(20)+struct.pack(">f",5))
        self.assertEqual((c.help_responses,c.death_packets),(1,1))

    def test_normalization_none_not_protocol_766(self):
        enabled="HZLVPS_LEGACY enabled loopback fixture only\n"
        self.assertTrue(normalization_markers(enabled))
        for text in (enabled+"HZLVPS_LEGACY normalized protocol=766\n",
                     enabled+"HZLVPS_LEGACY normalized protocol=759\n",
                     enabled+"HZLVPS_LEGACY rejected invalid hello\n",enabled+enabled,""):
            self.assertFalse(normalization_markers(text))


if __name__=="__main__":
    unittest.main()
