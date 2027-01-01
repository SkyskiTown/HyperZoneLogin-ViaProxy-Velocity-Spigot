# SPDX-License-Identifier: AGPL-3.0-or-later
import contextlib
import io
import unittest
from collections import Counter
from live_phase_766 import check_receipt, phase_markers, receipt_kind

class PhaseEvidenceTests(unittest.TestCase):
    def quiet(self, call, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return call(*args)

    def test_receipt_three_exact_sessions(self):
        self.assertTrue(self.quiet(check_receipt, [
            Counter(reconfigure=1, registration=1), Counter(),
            Counter(reconfigure=1, login=1, login_resumed=1)]))

    def test_no_premature_login_receipt_or_missing_session(self):
        self.assertFalse(self.quiet(check_receipt, [
            Counter(reconfigure=1, registration=1), Counter(),
            Counter(reconfigure=1, login=1)]))
        self.assertFalse(self.quiet(check_receipt, [Counter()]))

    def test_no_success_for_wrong_password(self):
        self.assertFalse(self.quiet(check_receipt, [
            Counter(reconfigure=1, registration=1), Counter(login=1),
            Counter(reconfigure=1, login=1, login_resumed=1)]))

    def test_barrier_reconciles_and_delayed_run_holds(self):
        base = "HZLVPS_PHASE enabled isolated loopback only\n" + "HZLVPS_PHASE armed\n"*3
        normal = base + "HZLVPS_PHASE start\nHZLVPS_PHASE released count=0\n"*2
        delayed = base + ("HZLVPS_PHASE start\nHZLVPS_PHASE held\nHZLVPS_PHASE released count=1\n"
                          "HZLVPS_PHASE start\nHZLVPS_PHASE released count=0\n")
        self.assertTrue(self.quiet(phase_markers, normal, "barrier", 0))
        self.assertFalse(self.quiet(phase_markers, normal, "barrier", 350))
        self.assertTrue(self.quiet(phase_markers, delayed, "barrier", 350))
        self.assertFalse(self.quiet(phase_markers, delayed + "HZLVPS_PHASE failed reason=timeout\n", "barrier", 350))
        self.assertFalse(self.quiet(phase_markers, delayed + "HZLVPS_PHASE held\n", "barrier", 350))

    def test_control_cannot_claim_hook(self):
        self.assertTrue(self.quiet(phase_markers, "ordinary log\n", "control", 350))
        self.assertFalse(self.quiet(phase_markers, "HZLVPS_PHASE armed\n", "control", 350))


    def test_exact_pinned_bilingual_messages_only(self):
        self.assertEqual(receipt_kind("[HyperZoneLogin] Login successful!"), ("login", "en_us"))
        self.assertEqual(receipt_kind("[HyperZoneLogin] 已成功登录！"), ("login", "zh_cn"))
        self.assertEqual(receipt_kind("[HyperZoneLogin] Registration successful, and you have been logged in automatically."), ("registration", "en_us"))
        self.assertEqual(receipt_kind("[HyperZoneLogin] 已成功注册，已为你自动登录"), ("registration", "zh_cn"))
        for value in ("Login successful!", "[Other] Login successful!",
                      "[HyperZoneLogin] not Login successful!", "[HyperZoneLogin] 已成功登录！extra",
                      "[HyperZoneLogin] You are already logged in."):
            self.assertIsNone(receipt_kind(value))
