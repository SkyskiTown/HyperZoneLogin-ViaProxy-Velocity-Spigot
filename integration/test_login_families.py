# SPDX-License-Identifier: AGPL-3.0-or-later
"""Offline synthetic exact-byte and observation attribution tests for 0012-A."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from probe_login_families import (
    PROTOCOLS, complete_record, login_frames, run, valid_observation,
)

# Fixed independent byte expectations (port 25565, "localhost", FixtureUser).
# The final 16 bytes are the name-based v3 offline UUID for this fictitious name.
NAME_HELLO = bytes.fromhex("0d000b4669787475726555736572")
KEY_ABSENT_HELLO = bytes.fromhex("0e000b466978747572655573657200")
UUID_HELLO = bytes.fromhex("1d000b466978747572655573657286c9a4df5a4e3ada9fefaaad14f46b4c")
HOST_PORT_LOGIN = bytes.fromhex("096c6f63616c686f737463dd02")
VARINTS = {
    5: "05", 47: "2f", 107: "6b", 340: "d402", 393: "8903",
    759: "f705", 766: "fe05", 778: "8a06", 779: "8b06",
}


class LoginFamiliesTest(unittest.TestCase):
    def test_family_inventory(self):
        self.assertEqual(PROTOCOLS, (778, 47, 107, 5, 340, 393, 759, 766, 779))
        self.assertEqual(len(set(PROTOCOLS)), 9)

    def test_exact_handshake_frames(self):
        for protocol, encoded in VARINTS.items():
            wire = bytes.fromhex(encoded)
            expected = bytes([14 + len(wire), 0]) + wire + HOST_PORT_LOGIN
            with self.subTest(protocol=protocol):
                self.assertEqual(login_frames(protocol, 25565)[0], expected)

    def test_name_only_frames(self):
        for protocol in (5, 47, 107, 340, 393):
            with self.subTest(protocol=protocol):
                self.assertEqual(login_frames(protocol, 25565)[1], NAME_HELLO)

    def test_1_19_absent_key_no_uuid(self):
        self.assertEqual(login_frames(759, 25565)[1], KEY_ABSENT_HELLO)

    def test_fixed_uuid_frames(self):
        for protocol in (766, 778, 779):
            with self.subTest(protocol=protocol):
                self.assertEqual(login_frames(protocol, 25565)[1], UUID_HELLO)

    def test_unreviewed_protocol_rejected(self):
        for protocol in (0, 4, 78, 760, 765, 780, -1, True, "47"):
            with self.subTest(protocol=protocol), self.assertRaises(ValueError):
                login_frames(protocol, 25565)

    def test_invalid_port_rejected(self):
        for port in (0, -1, 65536, True, "25565"):
            with self.subTest(port=port), self.assertRaises(ValueError):
                login_frames(5, port)

    def test_one_complete_record(self):
        self.assertEqual(complete_record([("nil", "online")]), ("nil", "online"))

    def test_ambiguous_or_partial_session(self):
        for records in ([], [("nil", None)], [(None, "online")],
                        [("nil", "online"), ("canonical", "offline")]):
            with self.subTest(records=records):
                self.assertIsNone(complete_record(records))

    def test_original_controls_strict(self):
        self.assertTrue(valid_observation(778, ("canonical", "offline")))
        for protocol in (47, 107):
            self.assertTrue(valid_observation(protocol, ("nil", "online")))
            self.assertFalse(valid_observation(protocol, ("canonical", "offline")))
        self.assertFalse(valid_observation(778, ("nil", "online")))

    def test_new_families_are_observation_not_preselected_repair(self):
        for protocol in (5, 340, 393, 759, 766, 779):
            for record in (("nil", "online"), ("canonical", "offline"), ("other", "online")):
                self.assertTrue(valid_observation(protocol, record))
            self.assertFalse(valid_observation(protocol, ("malformed", "online")))
            self.assertFalse(valid_observation(protocol, ("canonical", "disconnect")))
            self.assertFalse(valid_observation(protocol, None))

    def test_unresolved_session_blocks_remaining_families(self):
        dummy = SimpleNamespace()
        with patch("probe_login_families.probe", return_value=None) as attempt, patch("builtins.print") as log:
            self.assertFalse(run(dummy, dummy))
            self.assertEqual(attempt.call_count, 1)
            self.assertIn("passed=0 failed=1 blocked=8", log.call_args.args[0])

    def test_completed_negative_control_keeps_running(self):
        dummy = SimpleNamespace()
        records = [("nil", "online"), ("nil", "online"), ("nil", "online")] + [("canonical", "offline")] * 6
        with patch("probe_login_families.probe", side_effect=records) as attempt, patch("builtins.print") as log:
            self.assertFalse(run(dummy, dummy))
            self.assertEqual(attempt.call_count, 9)
            self.assertIn("passed=8 failed=1 blocked=0", log.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
