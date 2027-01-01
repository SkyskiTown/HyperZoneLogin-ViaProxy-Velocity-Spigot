#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Isolated 26.4.1 (779) actual authentication/gameplay via pinned ViaProxy.

779 front end to the original 778 backend; no external account, no production
transport claim. Reuse C1's unchanged actual assertion and identity checks.
"""
import argparse
from collections import Counter
from pathlib import Path

from live_auth_766 import empty_cookie, int_echo, known_packs, system_chat_text
from live_hzl_auth import Client, FixtureError, joins, observe, run_auth
from live_phase_766 import BRIDGE_SHA, ExperimentStack, receipt_kind
from live_phase_native_mixed import bridge_reconciled, phase_reconciled, phase_snapshot, quiet
from live_stack_boot import NAME, PEER_NAME, path_args
from live_viaproxy import status_ping
from live_viaproxy_bridge import BridgeFixture

PROTOCOL = 779
# Both pinned translators use ClientboundConfigurationPackets26_4 and
# ServerboundConfigurationPackets1_21_9 (same on 778 and 779).
CONFIG = dict(cookie=0, custom_payload=1, disconnect=2, finish=3, keepalive=4,
              ping=5, reset_chat=6, registry=7, resource_pop=8, resource_push=9,
              post_effects=10, store_cookie=11, transfer=12, features=13, tags=14,
              packs=15, report_details=16, server_links=17, clear_dialog=18,
              show_dialog=19, code_of_conduct=20, commands=21)
# This fixture has no external resource, cookie, transfer, or dialog capability.
UNSUPPORTED = {CONFIG[k] for k in ("resource_pop", "resource_push", "store_cookie",
                                   "transfer", "clear_dialog", "show_dialog", "code_of_conduct")}


class Client779(Client):
    protocol = PROTOCOL

    def __init__(self, via, name, sessions):
        if not via.ready or via.process is None or via.process.poll() is not None:
            raise FixtureError("779 fixture not ready")
        self.received = Counter()
        sessions.append((name, self.received))
        super().__init__(via.port, name, transport="isolated-viaproxy-cleartext")

    def observe_config(self, pid, data):
        if pid not in CONFIG.values() or pid in UNSUPPORTED:
            raise FixtureError("779 unsupported configuration packet")
        if self.received["finishes"] != self.reconfigurations:
            raise FixtureError("779 configuration outside outstanding cycle")
        if pid == CONFIG["cookie"]:
            empty_cookie(data)
        elif pid == CONFIG["keepalive"]:
            if len(data) != 8:
                raise FixtureError("779 invalid configuration keepalive")
        elif pid == CONFIG["ping"]:
            int_echo(data)
        elif pid == CONFIG["packs"]:
            known_packs(data)
        elif pid == CONFIG["finish"]:
            if data:
                raise FixtureError("779 invalid configuration finish")
            self.received["finishes"] += 1
        elif pid == CONFIG["reset_chat"] and data:
            raise FixtureError("779 invalid reset-chat")

    def observe_reconfigure(self, data):
        if data or self.received["finishes"] != self.reconfigurations + 1:
            raise FixtureError("779 invalid reconfiguration boundary")
        self.received["starts"] += 1

    def observe_system_chat(self, data):
        self.chat += 1
        text = system_chat_text(data, evidence=self.received)
        if "Help:" in text:
            self.help_responses += 1
        kind = receipt_kind(text)
        if kind:
            message, lang = kind
            resumed = self.reconfigurations > 0 and self.received["finishes"] == self.reconfigurations+1
            self.received[message] += 1
            self.received[message+"_resumed"] += int(resumed)
            self.received[message+"_"+lang] += 1

    def __exit__(self, *exc):
        self.received["cycles"] = self.reconfigurations
        print("C6G_779_CLIENT fixture=" + self.name + " " + " ".join(
            f"{k}={self.received[k]}" for k in ("starts", "finishes", "cycles",
                "registration", "registration_resumed", "login", "login_resumed",
                "registration_en_us", "registration_zh_cn",
                "login_en_us", "login_zh_cn", "wrapped_visible")), flush=True)
        super().__exit__(*exc)


def receipt_reconciled(sessions):
    expected = ((NAME, 1, 0, 1), (NAME, 0, 0, 0), (NAME, 0, 1, 1), (PEER_NAME, 1, 0, 1))
    if len(sessions) != len(expected):
        return False
    return all(name == want_name and c["registration"] == reg and c["login"] == login
               and c["login_resumed"] == login and c["starts"] == c["cycles"] == starts
               and c["finishes"] == starts+1
               for (name, c), (want_name, reg, login, starts) in zip(sessions, expected))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=Path, required=True)
    p.add_argument("--bridge", type=Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("authorized isolated gameplay diagnostics only; no debugger")
    a.mode = "barrier"
    stack = ExperimentStack(a)
    via = BridgeFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    sessions = []
    try:
        print(f"C6G_779 candidate={a.version} protocol={PROTOCOL}", flush=True)
        stack.start()
        via.start()
        wire = stack.wire()
        status = status_ping(via.port, PROTOCOL) == PROTOCOL
        before = phase_snapshot(stack.logs()[1])
        auth, profiles = observe(stack)
        safe = quiet(before, 0) and auth is None and not profiles and joins(stack) == 0
        print(f"C6G_779_PRECONDITION wire={wire} status={status} no_admission={safe}", flush=True)
        actual = run_auth(stack, lambda name: Client779(via, name, sessions)) if wire and status and safe else False
        receipt = receipt_reconciled(sessions)
        phase = phase_reconciled(before, phase_snapshot(stack.logs()[1]), "native")
        bridge = bridge_reconciled((via.root / "raw.private.log").read_text(errors="replace"), "native")
        print(f"C6G_779_RESULT original={actual} receipt={receipt} connections={len(sessions)} "
              f"phase={phase} bridge={bridge}", flush=True)
        return 0 if wire and status and safe and actual and receipt and phase and bridge else 1
    except Exception as e:
        print("C6G_779_STACK_FAIL " + type(e).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
