# SPDX-License-Identifier: AGPL-3.0-or-later
import contextlib
import io
import unittest

from live_phase_native_mixed import (
    bridge_reconciled, phase_reconciled, phase_snapshot, quiet,
)

ENABLED = "HZLVPS_PHASE enabled isolated loopback only\n"
ARM = "HZLVPS_PHASE armed\n"
START = "HZLVPS_PHASE start\n"
HOLD = "HZLVPS_PHASE held\n"
RELEASE = "HZLVPS_PHASE released count={n}\n"
BRIDGE = "HZLVPS_LEGACY enabled loopback fixture only\n"
NORMALIZE = "HZLVPS_LEGACY normalized protocol={n}\n"


class NativeMixedOracleTests(unittest.TestCase):
    def call(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def sample(self):
        return ARM * 4 + START * 3 + HOLD * 2 + "".join(
            RELEASE.format(n=n) for n in (0, 1, 1))

    def test_original_legacy_four_connections_three_transitions(self):
        self.assertTrue(self.call(phase_reconciled, phase_snapshot(ENABLED),
                                  phase_snapshot(ENABLED + self.sample()), "legacy"))

    def test_native_refusal_arm_count_is_separate_and_nonadmitted(self):
        for arms in (0, 1):
            before = ENABLED + ARM * arms
            self.assertTrue(self.call(phase_reconciled, phase_snapshot(before),
                                      phase_snapshot(before + self.sample()), "native"))
        self.assertFalse(quiet(phase_snapshot(ENABLED + ARM + START), 1))
        self.assertFalse(quiet(phase_snapshot(ENABLED + ARM * 2), 1))

    def test_reconciliation_rejects_missing_or_extra_transitions(self):
        for corrupt in (self.sample() + ARM, self.sample() + START,
                        self.sample() + HOLD, self.sample() + RELEASE.format(n=0),
                        self.sample() + "HZLVPS_PHASE failed reason=install\n"):
            self.assertFalse(self.call(phase_reconciled, phase_snapshot(ENABLED),
                                       phase_snapshot(ENABLED + corrupt), "legacy"))

    def test_other_protocol_markers_and_rejection_fail(self):
        mixed = BRIDGE + NORMALIZE.format(n=47) * 2 + NORMALIZE.format(n=107)
        self.assertTrue(self.call(bridge_reconciled, mixed, "legacy"))
        self.assertTrue(self.call(bridge_reconciled, BRIDGE, "native"))
        self.assertFalse(self.call(bridge_reconciled, mixed + NORMALIZE.format(n=759), "legacy"))
        self.assertFalse(self.call(bridge_reconciled, mixed + NORMALIZE.format(n=47), "legacy"))
        self.assertFalse(self.call(bridge_reconciled, BRIDGE + "HZLVPS_LEGACY rejected invalid hello\n", "native"))
        self.assertFalse(self.call(bridge_reconciled, mixed, "native"))
