#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Re-run prior selected translated live scenarios on the exact C6J+C6I pair."""
import argparse
from pathlib import Path
from live_stack_boot import path_args
from live_phase_regression import FAMILIES
from live_phase_766 import EvidenceClient, check_receipt, phase_markers
from live_phase_native_mixed import phase_snapshot, quiet
from live_hop_receipt_779 import BRIDGE_SHA, ExperimentStack, HopFixture, key_reconciled
import live_auth_766

TRANSLATED = {**FAMILIES, "766": live_auth_766}

def early_consistent(log, held):
    early = log.count("HZLVPS_PHASE early-held")
    exact = 0 <= early <= 1 and early <= held
    print(f"C6K_EARLY_RESULT count={early} held={held} exact={exact}", flush=True)
    return exact

def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--family", choices=TRANSLATED, required=True)
    p.add_argument("--ack-delay-ms", type=int, choices=(0,350), default=0)
    p.add_argument("--viaproxy", type=Path, required=True)
    p.add_argument("--bridge", type=Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("private isolated fixture only; no debugger")
    if a.family != "766" and a.ack_delay_ms:
        p.error("only 766 has the prior delayed ACK scenario")
    a.mode = "barrier"
    stack = ExperimentStack(a)
    via = HopFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    selected = TRANSLATED[a.family]
    evidence = []
    try:
        print(f"C6K_PRIOR candidate={a.version} family={a.family} delay_ms={a.ack_delay_ms}", flush=True)
        stack.start()
        via.start()
        pre = quiet(phase_snapshot(stack.logs()[1]), 0)
        if a.family == "766":
            original = selected.run(stack, via, lambda v: EvidenceClient(v, a.ack_delay_ms, evidence)) if pre else False
            receipt = check_receipt(evidence)
        else:
            original = selected.run(stack, via) if pre else False
            # No new localized-message claim for these older-client oracles.
            receipt = True
        native_log = stack.logs()[1]
        markers = phase_markers(native_log, "barrier", a.ack_delay_ms)
        early = early_consistent(native_log, phase_snapshot(native_log).held)
        bridge_log = (via.root / "raw.private.log").read_text(errors="replace")
        bridge = selected.normalization_markers(bridge_log)
        keys = key_reconciled(bridge_log, "prior")
        print(f"C6K_PRIOR_RESULT prerequisites={pre} original={original} receipt={receipt} phase={markers} bridge={bridge} keys={keys} early={early}", flush=True)
        return 0 if pre and original and receipt and markers and bridge and keys and early else 1
    except Exception as error:
        print("C6K_PRIOR_STACK_FAIL " + type(error).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()

if __name__ == "__main__":
    raise SystemExit(main())
