# SPDX-License-Identifier: AGPL-3.0-or-later
import struct
import unittest
from collections import Counter
from unittest.mock import patch
from types import SimpleNamespace

from live_auth_779 import Client779, CONFIG, receipt_reconciled
from live_hzl_auth import Client, FixtureError
from live_stack_boot import NAME, PEER_NAME


def text_nbt(text, overlay=0):
    body = text.encode("utf-8")
    return b"\x08" + struct.pack(">H", len(body)) + body + bytes([overlay])


def fake_client():
    c = Client779.__new__(Client779)
    c.received = Counter()
    c.reconfigurations = c.chat = c.help_responses = 0
    return c


def sessions():
    return [(NAME, Counter(registration=1, starts=1, cycles=1, finishes=2)),
            (NAME, Counter(finishes=1)),
            (NAME, Counter(login=1, login_resumed=1, starts=1, cycles=1, finishes=2)),
            (PEER_NAME, Counter(registration=1, starts=1, cycles=1, finishes=2))]


class Protocol779Tests(unittest.TestCase):
    def test_restricted_protocol_and_ready_loopback(self):
        with patch("live_hzl_auth.socket.create_connection") as sock:
            with self.assertRaises(FixtureError):
                Client.__init__(Client779.__new__(Client779), 1)
            with self.assertRaises(FixtureError):
                Client779(SimpleNamespace(ready=False), NAME, [])
            sock.assert_not_called()

    def test_handshake_uses_779_and_expected_transport(self):
        via = SimpleNamespace(ready=True, process=SimpleNamespace(poll=lambda: None), port=25565)
        saved = []
        with patch("live_hzl_auth.socket.create_connection") as sock, patch.object(Client779, "send") as send:
            c = Client779(via, NAME, saved)
            sock.assert_called_once_with(("127.0.0.1", 25565), timeout=5)
            self.assertEqual(send.call_args_list[0].args[1][:2], b"\x8b\x06")
            self.assertEqual(c.transport, "isolated-viaproxy-cleartext")
            self.assertEqual(saved, [(NAME, c.received)])

    def test_config_cycle_and_boundary(self):
        c = fake_client()
        c.observe_config(CONFIG["packs"], b"\0")
        c.observe_config(CONFIG["finish"], b"")
        c.observe_reconfigure(b"")
        c.reconfigurations += 1
        c.observe_config(CONFIG["finish"], b"")
        self.assertEqual((c.received["starts"], c.received["finishes"]), (1, 2))
        with self.assertRaises(FixtureError):
            c.observe_config(CONFIG["finish"], b"")

    def test_unknown_unsafe_or_malformed_config_is_rejected(self):
        for pid, data in ((125, b""), (CONFIG["transfer"], b""),
                          (CONFIG["finish"], b"\0"), (CONFIG["packs"], b"\1"),
                          (CONFIG["ping"], b"\0"), (CONFIG["keepalive"], b""),
                          (CONFIG["reset_chat"], b"\1")):
            with self.subTest(pid=pid), self.assertRaises((FixtureError, EOFError, ValueError)):
                fake_client().observe_config(pid, data)
        with self.assertRaises(FixtureError):
            fake_client().observe_reconfigure(b"")

    def test_visible_exact_receipt_after_actual_boundary(self):
        c = fake_client()
        message = "[HyperZoneLogin] 已成功登录！"
        c.observe_system_chat(text_nbt(message, 1))
        c.observe_system_chat(text_nbt(message + " (not exact)"))
        self.assertEqual(c.received["login"], 0)
        c.observe_config(CONFIG["finish"], b"")
        c.observe_reconfigure(b"")
        c.reconfigurations += 1
        c.observe_config(CONFIG["finish"], b"")
        c.observe_system_chat(text_nbt(message))
        self.assertEqual((c.received["login"], c.received["login_resumed"], c.received["login_zh_cn"]), (1, 1, 1))
        c.observe_system_chat(text_nbt("Help: fixtures"))
        self.assertEqual(c.help_responses, 1)

    def test_exact_session_roles_not_just_totals(self):
        valid = sessions()
        self.assertTrue(receipt_reconciled(valid))
        self.assertFalse(receipt_reconciled(valid[:-1]))
        for index, key, value in ((0, "registration", 0), (1, "login", 1), (2, "login_resumed", 0),
                                  (3, "finishes", 1), (3, "cycles", 2)):
            corrupt = sessions()
            corrupt[index][1][key] = value
            self.assertFalse(receipt_reconciled(corrupt))
        swapped = sessions()
        swapped[0], swapped[3] = swapped[3], swapped[0]
        self.assertFalse(receipt_reconciled(swapped))
