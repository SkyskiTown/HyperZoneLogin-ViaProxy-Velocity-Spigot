# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from live_c6k_prior import TRANSLATED, early_consistent
from live_hop_receipt_779 import key_reconciled

class C6KPriorOracleTests(unittest.TestCase):
    def test_original_family_selection(self):
        self.assertEqual(set(TRANSLATED), {"5", "340", "393", "759", "766"})
        for protocol, module in TRANSLATED.items():
            self.assertEqual(module.PROTOCOL, int(protocol))
            self.assertEqual(module.CASE_COUNT, 12)
    def test_early_reconciliation(self):
        self.assertTrue(early_consistent("", 0))
        self.assertTrue(early_consistent("HZLVPS_PHASE early-held\n", 1))
        self.assertFalse(early_consistent("HZLVPS_PHASE early-held\n", 0))
        self.assertFalse(early_consistent("HZLVPS_PHASE early-held\n"*2, 2))
    def test_no_cross_route_binding(self):
        base = "HZLVPS_KEY_BINDING enabled loopback fixture only\n"
        self.assertTrue(key_reconciled(base, "prior"))
        self.assertFalse(key_reconciled(base+"HZLVPS_KEY_BINDING sent frontend=779 backend=778", "prior"))
        self.assertFalse(key_reconciled(base+"HZLVPS_KEY_BINDING rejected reason=fixture", "prior"))
