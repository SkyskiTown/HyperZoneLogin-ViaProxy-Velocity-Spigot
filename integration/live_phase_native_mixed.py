#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rerun the original C1 isolated native and mixed legacy scenarios on C6B."""
import argparse
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
import time

from live_hzl_auth import Client, FixtureError, joins, observe, run_auth
from live_phase_766 import BRIDGE_SHA, ExperimentStack
from live_stack_boot import path_args
from live_viaproxy import STATUS_VERSIONS, status_ping
from live_viaproxy_bridge import BridgeFixture
from live_viaproxy_legacy import run as run_legacy


@dataclass(frozen=True)
class PhaseSnapshot:
    enabled: int
    armed: int
    starts: int
    held: int
    released: tuple
    failed: int


def phase_snapshot(log):
    return PhaseSnapshot(
        log.count("HZLVPS_PHASE enabled isolated loopback only"),
        log.count("HZLVPS_PHASE armed"),
        len(re.findall(r"HZLVPS_PHASE start(?:\s|$)", log)),
        len(re.findall(r"HZLVPS_PHASE held(?:\s|$)", log)),
        tuple(int(n) for n in re.findall(r"HZLVPS_PHASE released count=([0-9]+)(?:\s|$)", log)),
        log.count("HZLVPS_PHASE failed reason="))


def quiet(snapshot, max_arms):
    return (snapshot.enabled == 1 and 0 <= snapshot.armed <= max_arms and
            snapshot.starts == snapshot.held == snapshot.failed == 0 and not snapshot.released)


def phase_reconciled(before, after, scenario):
    if scenario not in ("legacy", "native"):
        raise ValueError("unknown C1 scenario")
    # The native refused transport may reach prelogin but must not authorize
    # a phase transition. Measure its arm count separately rather than assigning
    # the refusal to the four authenticated-flow connections.
    exact = (quiet(before, 1 if scenario == "native" else 0) and
             after.enabled == 1 and after.armed - before.armed == 4 and
             after.starts == 3 and len(after.released) == 3 and
             sum(after.released) == after.held and after.failed == 0)
    print(f"C1_PHASE_RESULT pre_armed={before.armed} armed={after.armed} "
          f"starts={after.starts} held={after.held} released={list(after.released)} "
          f"enabled={after.enabled} failed={after.failed} exact={exact}", flush=True)
    return exact


def bridge_reconciled(log, scenario):
    if scenario not in ("legacy", "native"):
        raise ValueError("unknown C1 scenario")
    enabled = log.count("HZLVPS_LEGACY enabled loopback fixture only")
    counts = Counter(int(n) for n in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b", log))
    rejected = log.count("HZLVPS_LEGACY rejected invalid hello")
    expected = Counter({47: 2, 107: 1}) if scenario == "legacy" else Counter()
    exact = enabled == 1 and counts == expected and rejected == 0
    print(f"C1_BRIDGE_RESULT enabled={enabled} normalizations={sorted(counts.items())} "
          f"rejected={rejected} exact={exact}", flush=True)
    return exact


def run_native_prerequisites(stack, via):
    # The same original C1 status/wire and encrypted-only refusal cases.
    wire = stack.wire()
    status = []
    for version, protocol in STATUS_VERSIONS:
        try:
            ok = status_ping(via.port, protocol) == protocol
        except Exception:
            ok = False
        print(f"NATIVE_REGRESSION_STATUS {version} passed={ok}", flush=True)
        status.append(ok)

    clean = quiet(phase_snapshot(stack.logs()[1]), 0)
    refused = False
    try:
        with Client(via.port) as c:
            c.pump(6)
    except FixtureError as error:
        refused = str(error) == "required encryption missing"
    print(f"NATIVE_REGRESSION_ENCRYPTED_ONLY_REFUSES_CLEARTEXT passed={refused}", flush=True)
    # Allow exactly the preceding isolated refusal's async close to complete.
    time.sleep(1)
    before = phase_snapshot(stack.logs()[1])
    auth, profiles = observe(stack)
    no_admission = auth is None and not profiles and joins(stack) == 0
    safe = clean and quiet(before, 1) and no_admission
    print(f"C1_NATIVE_PRECONDITION wire={wire} status={sum(status)}/{len(status)} "
          f"refused={refused} phase_quiet={safe} refusal_armed={before.armed} "
          f"no_backend_admission={no_admission}", flush=True)
    return wire and all(status) and refused and safe, before


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--scenario", choices=("legacy", "native"), required=True)
    p.add_argument("--viaproxy", type=Path, required=True)
    p.add_argument("--bridge", type=Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("authorized isolated gameplay diagnostics only; no debugger")
    a.mode = "barrier"
    stack = ExperimentStack(a)
    via = BridgeFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    try:
        print(f"C1_PHASE_REGRESSION scenario={a.scenario} candidate={a.version}", flush=True)
        stack.start()
        via.start()
        before = phase_snapshot(stack.logs()[1])
        if a.scenario == "legacy":
            prerequisites = quiet(before, 0)
            actual = run_legacy(stack, via) if prerequisites else False
        else:
            prerequisites, before = run_native_prerequisites(stack, via)
            actual = run_auth(stack, via.client) if prerequisites else False
        phase = phase_reconciled(before, phase_snapshot(stack.logs()[1]), a.scenario)
        bridge = bridge_reconciled((via.root / "raw.private.log").read_text(errors="replace"), a.scenario)
        print(f"C1_PHASE_LIVE_RESULT prerequisites={prerequisites} original={actual} "
              f"phase={phase} bridge={bridge}", flush=True)
        return 0 if prerequisites and actual and phase and bridge else 1
    except Exception as error:
        print("C1_PHASE_STACK_FAIL " + type(error).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
