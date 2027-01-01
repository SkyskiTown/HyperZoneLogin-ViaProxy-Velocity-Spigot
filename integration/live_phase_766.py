#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""C6B: exact own experimental JAR or original control, isolated strict 766.
Never changes translated packet dispatch, authentication, or guard policy.
"""
import argparse
import pathlib
import re
import time
from collections import Counter

from live_stack_boot import Stack, path_args
from live_auth_766 import CB, Client766, normalization_markers, run, system_chat_text
from live_hzl_auth import FixtureError
from live_viaproxy_bridge import BridgeFixture

NEW_SHA = "287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792"
BRIDGE_SHA = "4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa"
# Exact two message keys from both pinned HZL locale files
# messages/auth-offline/{en_us,zh_cn}.conf; no arbitrary or generic success text.
REGISTER_OK = ("Registration successful, and you have been logged in automatically.",
               "已成功注册，已为你自动登录")
LOGIN_OK = ("Login successful!", "已成功登录！")


def receipt_kind(text):
    if not text.startswith("[HyperZoneLogin] "):
        return None
    body = text[len("[HyperZoneLogin] "):]
    for lang, message in zip(("en_us", "zh_cn"), REGISTER_OK):
        if body == message:
            return ("registration", lang)
    for lang, message in zip(("en_us", "zh_cn"), LOGIN_OK):
        if body == message:
            return ("login", lang)
    return None


class ExperimentStack(Stack):
    def own_velocity_sha(self):
        return NEW_SHA if self.a.mode == "barrier" else super().own_velocity_sha()

    def phase_opt_in(self):
        return self.a.mode == "barrier"


class EvidenceClient(Client766):
    def __init__(self, via, delay, evidence):
        self.delay = delay
        self.evidence = evidence
        self.received = Counter()
        super().__init__(via)

    def handle_play(self, pid, data):
        if pid == CB["reconfigure"]:
            if data or self.config_completions != self.reconfigurations + 1:
                raise FixtureError("766 invalid play reconfiguration")
            # Legal bounded client ACK latency, no extra packets or skipped validation.
            if self.delay:
                time.sleep(self.delay / 1000)
            self.received["reconfigure"] += 1
        elif pid == CB["chat"]:
            text = system_chat_text(data, evidence=self.received)
            resumed = self.reconfigurations > 0 and self.config_completions == self.reconfigurations + 1
            kind = receipt_kind(text)
            if text.startswith("[HyperZoneLogin] "):
                self.received["hzl_visible"] += 1
            if kind:
                message, lang = kind
                self.received[message] += 1
                self.received[message + "_resumed"] += int(resumed)
                self.received[message + "_" + lang] += 1
        super().handle_play(pid, data)

    def __exit__(self, *exc):
        self.evidence.append(self.received.copy())
        print("PHASE_CLIENT_RECEIPT " + " ".join(
            f"{k}={self.received[k]}" for k in (
                "reconfigure", "registration", "registration_resumed", "login", "login_resumed",
                "hzl_visible", "registration_en_us", "registration_zh_cn", "login_en_us", "login_zh_cn", "wrapped_visible")),
            flush=True)
        super().__exit__(*exc)


def check_receipt(evidence):
    # Three independent connections: registration, rejected wrong password, correct relogin.
    exact = len(evidence) == 3 and (
        evidence[0]["registration"] == 1 and evidence[0]["login"] == 0 and
        evidence[0]["reconfigure"] == 1 and
        evidence[1]["registration"] == 0 and evidence[1]["login"] == 0 and
        evidence[1]["reconfigure"] == 0 and
        evidence[2]["registration"] == 0 and evidence[2]["login"] == 1 and
        evidence[2]["login_resumed"] == 1 and evidence[2]["reconfigure"] == 1)
    print(f"PHASE_RECEIPT_RESULT exact={exact} connections={len(evidence)}", flush=True)
    return exact


def phase_markers(log, mode, delay):
    enabled = log.count("HZLVPS_PHASE enabled isolated loopback only")
    armed = log.count("HZLVPS_PHASE armed")
    starts = len(re.findall(r"HZLVPS_PHASE start(?:\s|$)", log))
    held = len(re.findall(r"HZLVPS_PHASE held(?:\s|$)", log))
    released = [int(i) for i in re.findall(r"HZLVPS_PHASE released count=([0-9]+)", log)]
    failed = len(re.findall(r"HZLVPS_PHASE failed reason=", log))
    if mode == "barrier":
        exact = enabled == 1 and armed == 3 and starts == 2 and len(released) == 2 and sum(released) == held and failed == 0
        if delay:
            exact = exact and held >= 1
    else:
        exact = enabled == armed == starts == held == failed == 0 and not released
    print(f"PHASE_MARKER_RESULT enabled={enabled} armed={armed} starts={starts} held={held} "
          f"released={released} failed={failed} exact={exact}", flush=True)
    return exact


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--bridge", type=pathlib.Path, required=True)
    p.add_argument("--mode", choices=("control", "barrier"), required=True)
    p.add_argument("--ack-delay-ms", type=int, choices=(0, 350), required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("authorized isolated gameplay diagnostics only; no debugger")
    evidence = []
    stack = ExperimentStack(a)
    via = BridgeFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    try:
        print(f"PHASE_EXPERIMENT mode={a.mode} delay_ms={a.ack_delay_ms} candidate={a.version}", flush=True)
        stack.start()
        via.start()
        auth = run(stack, via, lambda v: EvidenceClient(v, a.ack_delay_ms, evidence))
        receipt = check_receipt(evidence)
        markers = phase_markers(stack.logs()[1], a.mode, a.ack_delay_ms)
        bridge = normalization_markers((via.root/"raw.private.log").read_text(errors="replace"))
        print(f"PHASE_LIVE_RESULT auth={auth} receipt={receipt} markers={markers} bridge={bridge}", flush=True)
        return 0 if auth and receipt and markers and bridge else 1
    except Exception as error:
        print("PHASE_LIVE_STACK_FAIL " + type(error).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
