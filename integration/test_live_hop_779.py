# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from live_hop_779 import key_reconciled

ENABLED = "HZLVPS_KEY_BINDING enabled loopback fixture only\n"
SENT = "HZLVPS_KEY_BINDING sent frontend=779 backend=778\n"
CONFIRMED = "HZLVPS_KEY_BINDING encryption confirmed\n"
REJECTED = "HZLVPS_KEY_BINDING rejected reason=state\n"

class HopOracleTest(unittest.TestCase):
    def test_four_exact(self):
        self.assertTrue(key_reconciled(ENABLED + (SENT + CONFIRMED)*4, "779"))
    def test_incomplete(self):
        self.assertFalse(key_reconciled(ENABLED + SENT*4 + CONFIRMED*3, "779"))
    def test_extra(self):
        self.assertFalse(key_reconciled(ENABLED + (SENT + CONFIRMED)*5, "779"))
    def test_rejected(self):
        self.assertFalse(key_reconciled(ENABLED + (SENT + CONFIRMED)*4 + REJECTED, "779"))
    def test_others_unchanged(self):
        for scenario in ("native", "legacy"):
            self.assertTrue(key_reconciled(ENABLED, scenario))
            self.assertFalse(key_reconciled(ENABLED + SENT, scenario))
    def test_opt_in_mandatory(self):
        self.assertFalse(key_reconciled((SENT+CONFIRMED)*4, "779"))

if __name__ == "__main__":
    unittest.main()
