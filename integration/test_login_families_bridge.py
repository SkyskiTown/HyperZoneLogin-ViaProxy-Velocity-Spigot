# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from collections import Counter

from probe_login_families_bridge import expected_markers, normalization_evidence, run_group

ENABLED = "HZLVPS_LEGACY enabled loopback fixture only\n"
NORMALIZED = "HZLVPS_LEGACY normalized protocol="


class BridgeFamiliesTest(unittest.TestCase):
    def test_exact_markers_all_groups(self):
        self.assertEqual(expected_markers("controls"), Counter({47: 1, 107: 1}))
        self.assertEqual(expected_markers("early"), Counter({5: 1, 340: 1, 393: 1}))
        self.assertEqual(expected_markers("late"), Counter({759: 1}))

    def test_exact_marker_counts(self):
        log = ENABLED + "\n".join(NORMALIZED + str(n) for n in (5, 340, 393))
        with patch("builtins.print"):
            self.assertTrue(normalization_evidence(log, "early"))

    def test_unexpected_or_missing_marker_fails(self):
        log = ENABLED + NORMALIZED + "759\n"
        with patch("builtins.print"):
            self.assertTrue(normalization_evidence(log, "late"))
            for suffix in ("766", "779", "759", "7590"):
                self.assertFalse(normalization_evidence(log + NORMALIZED + suffix + "\n", "late"))
            self.assertFalse(normalization_evidence(ENABLED, "late"))
            self.assertFalse(normalization_evidence(log.replace("759", "7590"), "late"))
            self.assertFalse(normalization_evidence(log + "HZLVPS_LEGACY rejected invalid hello\n", "late"))
            self.assertFalse(normalization_evidence(log + ENABLED, "late"))
            self.assertFalse(normalization_evidence(log.replace(ENABLED, ""), "late"))

    def test_strict_canonical_offline(self):
        dummy = SimpleNamespace()
        with patch("probe_login_families_bridge.probe", return_value=("canonical", "offline")) as attempt, patch("builtins.print"):
            self.assertTrue(run_group(dummy, dummy, "early"))
            self.assertEqual(tuple(c.args[2] for c in attempt.call_args_list), (5, 340, 393))
        with patch("probe_login_families_bridge.probe", side_effect=[("nil", "online"), ("canonical", "offline"), ("other", "offline")]), patch("builtins.print") as log:
            self.assertFalse(run_group(dummy, dummy, "early"))
            self.assertIn("passed=1 failed=2 blocked=0", log.call_args.args[0])

    def test_incomplete_record_blocks_remaining(self):
        dummy = SimpleNamespace()
        with patch("probe_login_families_bridge.probe", return_value=None) as attempt, patch("builtins.print") as log:
            self.assertFalse(run_group(dummy, dummy, "late"))
            self.assertEqual(attempt.call_count, 1)
            self.assertIn("passed=0 failed=1 blocked=2", log.call_args.args[0])

    def test_unknown_group_is_rejected(self):
        dummy = SimpleNamespace()
        with self.assertRaises(ValueError):
            expected_markers("all")
        with patch("probe_login_families_bridge.probe") as attempt, self.assertRaises(ValueError):
            run_group(dummy, dummy, "all")
        attempt.assert_not_called()


if __name__ == "__main__":
    unittest.main()
