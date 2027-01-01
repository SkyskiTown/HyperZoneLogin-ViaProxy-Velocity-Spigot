# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from live_phase_regression import FAMILIES

class PhasePriorSelectionTests(unittest.TestCase):
    def test_original_fixture_selection(self):
        self.assertEqual(set(FAMILIES), {"5", "340", "393", "759"})
        for protocol, module in FAMILIES.items():
            self.assertEqual(module.PROTOCOL, int(protocol))
            self.assertEqual(module.CASE_COUNT, 12)
            self.assertTrue(callable(module.run))
            self.assertTrue(callable(module.normalization_markers))
