#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""C6J exact same original C6I live assertions, with new pinned phase receipt artifact."""
import argparse
from pathlib import Path
from live_auth_779 import PROTOCOL, Client779, receipt_reconciled
from live_hzl_auth import joins, observe, run_auth
from live_phase_766 import ExperimentStack as PriorExperimentStack
from live_phase_native_mixed import bridge_reconciled, phase_reconciled, phase_snapshot, quiet, run_native_prerequisites
from live_stack_boot import path_args
from live_viaproxy import status_ping
from live_viaproxy_bridge import BridgeFixture
from live_viaproxy_legacy import run as run_legacy

BRIDGE_SHA = "f203b92fefe44a09a5db10e071bc0e101168795e47af016d32712a222490705a"
OWN_PHASE_SHA = "f990e5255683901a281577c54d5c4edd1ea3806c544c3074194f8486a3d5b58a"

class ExperimentStack(PriorExperimentStack):
    def own_velocity_sha(self):
        return OWN_PHASE_SHA

class HopFixture(BridgeFixture):
    def extension_options(self):
        return [*super().extension_options(), "-Dhzlvps.keyBinding.fixtureOnly=true"]

def key_counts(log):
    return tuple(log.count(s) for s in (
        "HZLVPS_KEY_BINDING enabled loopback fixture only",
        "HZLVPS_KEY_BINDING sent frontend=779 backend=778",
        "HZLVPS_KEY_BINDING encryption confirmed",
        "HZLVPS_KEY_BINDING rejected reason="))

def key_reconciled(log, scenario):
    count = 4 if scenario == "779" else 0
    expected = (1, count, count, 0)
    actual = key_counts(log)
    print(f"C6J_KEY_RESULT enabled={actual[0]} sent={actual[1]} confirmed={actual[2]} rejected={actual[3]} exact={actual == expected}", flush=True)
    return actual == expected

def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=Path, required=True)
    p.add_argument("--bridge", type=Path, required=True)
    p.add_argument("--scenario", choices=("779", "native", "legacy"), required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("isolated synthetic gameplay diagnostics only; no debugger")
    a.mode = "barrier"
    stack = ExperimentStack(a)
    via = HopFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    sessions = []
    try:
        print(f"C6J_LIVE candidate={a.version} scenario={a.scenario}", flush=True)
        stack.start()
        via.start()
        before = phase_snapshot(stack.logs()[1])
        receipt = True
        bridge_scenario = "legacy" if a.scenario == "legacy" else "native"
        if a.scenario == "779":
            wire = stack.wire()
            status = status_ping(via.port, PROTOCOL) == PROTOCOL
            before = phase_snapshot(stack.logs()[1])
            auth, profiles = observe(stack)
            safe = quiet(before, 0) and auth is None and not profiles and joins(stack) == 0
            print(f"C6J_779_PRECONDITION wire={wire} status={status} no_admission={safe}", flush=True)
            prerequisites = wire and status and safe
            actual = run_auth(stack, lambda name: Client779(via, name, sessions)) if prerequisites else False
            receipt = receipt_reconciled(sessions)
            print(f"C6J_779_RECEIPT exact={receipt} connections={len(sessions)}", flush=True)
        elif a.scenario == "native":
            prerequisites, before = run_native_prerequisites(stack, via)
            actual = run_auth(stack, via.client) if prerequisites else False
        else:
            prerequisites = quiet(before, 0)
            actual = run_legacy(stack, via) if prerequisites else False
        native_log = stack.logs()[1]
        after = phase_snapshot(native_log)
        phase = phase_reconciled(before, after, bridge_scenario)
        early = native_log.count("HZLVPS_PHASE early-held")
        early_consistent = 0 <= early <= 1 and early <= after.held
        print(f"C6J_EARLY_RESULT count={early} held={after.held} consistent={early_consistent}", flush=True)
        log = (via.root / "raw.private.log").read_text(errors="replace")
        bridge = bridge_reconciled(log, bridge_scenario)
        keys = key_reconciled(log, a.scenario)
        print(f"C6J_LIVE_RESULT prerequisites={prerequisites} original={actual} receipt={receipt} phase={phase} bridge={bridge} keys={keys} early_consistent={early_consistent}", flush=True)
        return 0 if prerequisites and actual and receipt and phase and bridge and keys and early_consistent else 1
    except Exception as error:
        print("C6J_STACK_FAIL " + type(error).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        if via.root and (via.root / "raw.private.log").exists():
            key_reconciled((via.root / "raw.private.log").read_text(errors="replace"), a.scenario)
        via.stop()
        stack.stop()

if __name__ == "__main__":
    raise SystemExit(main())
