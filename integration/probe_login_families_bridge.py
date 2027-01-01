#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-B: credential-free post-fix wire regression on independent loopback stacks.

Reuse exact reviewed 0012-A2 protocol frames and grouping. Only the separately
built, hashed own ViaProxy plugin may normalize the nil UUID. No auth response,
commands, passwords, public endpoint or upstream binary modification.
"""
import argparse
from collections import Counter
import pathlib
import re
from types import SimpleNamespace

from legacy_wire_observer import Relay
from live_stack_boot import Stack, path_args
from live_viaproxy_bridge import BridgeFixture
from probe_login_families import probe
from probe_login_families_isolated import GROUPS

TARGETS = frozenset((5, 47, 107, 340, 393, 759))
EXPECTED = ("canonical", "offline")


def expected_markers(group):
    if group not in GROUPS:
        raise ValueError("unsupported reviewed group")
    return Counter(p for p in GROUPS[group] if p in TARGETS)


def normalization_evidence(log, group):
    """Classify only our plugin's sanitized marker counts; no raw log output."""
    loaded = log.count("HZLVPS_LEGACY enabled loopback fixture only")
    counts = Counter(int(pid) for pid in re.findall(r"HZLVPS_LEGACY normalized protocol=([0-9]+)\b", log))
    rejected = log.count("HZLVPS_LEGACY rejected invalid hello")
    ok = loaded == 1 and counts == expected_markers(group) and rejected == 0
    print(f"BRIDGE_GROUP_EVIDENCE group={group} enabled_count={loaded} "
          f"normalizations={sorted(counts.items())} rejected={rejected} exact={ok}", flush=True)
    return ok


def run_group(via, relay, group):
    if group not in GROUPS:
        raise ValueError("unsupported reviewed group")
    passed = failed = blocked = 0
    unresolved = False
    for protocol in GROUPS[group]:
        if unresolved:
            print(f"BLOCKED FIXED_WIRE protocol={protocol} previous_session_unresolved", flush=True)
            blocked += 1
            continue
        record = probe(via, relay, protocol)
        if record is None:
            print(f"FAIL FIXED_WIRE protocol={protocol} missing_or_ambiguous", flush=True)
            failed += 1
            unresolved = True
            continue
        ok = record == EXPECTED
        print(f"{'PASS' if ok else 'FAIL'} FIXED_WIRE protocol={protocol} "
              f"uuid_type={record[0]} auth_request={record[1]} "
              f"targeted={protocol in TARGETS}", flush=True)
        if ok:
            passed += 1
        else:
            failed += 1
    print(f"FIXED_WIRE_RESULT group={group} passed={passed} failed={failed} blocked={blocked} "
          "scope=translated_pre_auth_wire_only", flush=True)
    return failed == 0 and blocked == 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--bridge", type=pathlib.Path, required=True)
    p.add_argument("--bridge-sha", required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    p.add_argument("--group", choices=tuple(GROUPS), required=True)
    a = p.parse_args()
    if not a.diagnostics or a.gameplay or a.connection_debug or a.backend_debug:
        p.error("requires isolated diagnostics only; no gameplay or extra raw tracing")
    if not re.fullmatch(r"[0-9a-f]{64}", a.bridge_sha):
        p.error("requires the exact published own artifact SHA-256")
    print(f"FIXED_WIRE_START group={a.group} maximum_attempts={len(GROUPS[a.group])}", flush=True)
    stack = Stack(a)
    relay = via = None
    try:
        stack.start()
        relay = Relay(stack.vp)
        via = BridgeFixture(SimpleNamespace(root=stack.root, a=stack.a, vp=relay.port),
                            a.viaproxy, a.bridge, a.bridge_sha)
        via.start()
        observed = run_group(via, relay, a.group)
        log = (via.root/"raw.private.log").read_text(errors="replace")
        marker_check = normalization_evidence(log, a.group)
        return 0 if observed and marker_check else 1
    except Exception as error:
        print(f"FIXED_WIRE_STACK_FAIL {type(error).__name__}; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        if via:
            via.stop()
        if relay:
            relay.close()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
