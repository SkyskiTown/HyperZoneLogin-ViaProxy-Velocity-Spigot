# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify independent-group selection and conservative wire classifications."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from probe_login_families import PROTOCOLS
from probe_login_families_isolated import GROUPS, run_group


class IsolatedGroupsTest(unittest.TestCase):
    def test_disjoint_complete_inventory(self):
        self.assertEqual(GROUPS, {"controls": (778, 47, 107), "early": (5, 340, 393),
                                  "late": (759, 766, 779)})
        flattened = tuple(p for group in GROUPS.values() for p in group)
        self.assertEqual(flattened, PROTOCOLS)
        self.assertEqual(len(flattened), len(set(flattened)))
        self.assertTrue(all(len(group) <= 3 for group in GROUPS.values()))

    def test_only_selected_group_is_attempted(self):
        d = SimpleNamespace()
        for name in ("early", "late"):
            with self.subTest(name=name), patch("probe_login_families_isolated.probe", return_value=("nil", "online")) as probe, patch("builtins.print") as log:
                self.assertTrue(run_group(d, d, name))
                self.assertEqual(tuple(c.args[2] for c in probe.call_args_list), GROUPS[name])
                self.assertIn(f"group={name} passed=3 failed=0 blocked=0", log.call_args.args[0])

    def test_unknown_group_does_not_probe(self):
        d = SimpleNamespace()
        with patch("probe_login_families_isolated.probe") as probe, self.assertRaises(ValueError):
            run_group(d, d, "all")
        probe.assert_not_called()

    def test_incomplete_session_blocks_next_two(self):
        d = SimpleNamespace()
        with patch("probe_login_families_isolated.probe", return_value=None) as probe, patch("builtins.print") as log:
            self.assertFalse(run_group(d, d, "early"))
            self.assertEqual(probe.call_count, 1)
            self.assertIn("passed=0 failed=1 blocked=2", log.call_args.args[0])

    def test_complete_disconnect_fails_but_next_family_runs(self):
        d = SimpleNamespace()
        records = [("nil", "disconnect"), ("nil", "online"), ("canonical", "offline")]
        with patch("probe_login_families_isolated.probe", side_effect=records) as probe, patch("builtins.print") as log:
            self.assertFalse(run_group(d, d, "late"))
            self.assertEqual(probe.call_count, 3)
            self.assertIn("passed=2 failed=1 blocked=0", log.call_args.args[0])

    def test_control_expectations_are_unchanged(self):
        d = SimpleNamespace()
        with patch("probe_login_families_isolated.probe", side_effect=[("canonical", "offline"), ("nil", "online"), ("nil", "online")]), patch("builtins.print"):
            self.assertTrue(run_group(d, d, "controls"))
        with patch("probe_login_families_isolated.probe", side_effect=[("nil", "online")] * 3), patch("builtins.print"):
            self.assertFalse(run_group(d, d, "controls"))


if __name__ == "__main__":
    unittest.main()
