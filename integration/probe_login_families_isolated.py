#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-A2: repeat the modern wire survey in independent disposable stacks.

One group per fresh loopback stack; no security-setting changes, no adapter,
no authentication response, no arbitrary host/name or production endpoint.
"""
import argparse
import pathlib
from types import SimpleNamespace

from legacy_wire_observer import Relay
from live_stack_boot import Stack, path_args
from live_viaproxy import ViaFixture
from probe_login_families import CONTROLS, probe, valid_observation

GROUPS = {
    "controls": (778, 47, 107),
    "early": (5, 340, 393),
    "late": (759, 766, 779),
}


def run_group(via, relay, group):
    if group not in GROUPS:
        raise ValueError("unsupported fixture group")
    passed = failed = blocked = 0
    aborted = False
    for protocol in GROUPS[group]:
        if aborted:
            print(f"BLOCKED OBSERVATION protocol={protocol} previous_session_unresolved", flush=True)
            blocked += 1
            continue
        record = probe(via, relay, protocol)
        if record is None:
            failed += 1
            aborted = True
            continue
        ok = valid_observation(protocol, record)
        print(f"{'PASS' if ok else 'FAIL'} OBSERVATION protocol={protocol} "
              f"uuid_type={record[0]} auth_request={record[1]} "
              f"control={protocol in CONTROLS}", flush=True)
        if ok:
            passed += 1
        else:
            failed += 1
    print(f"GROUP_RESULT group={group} passed={passed} failed={failed} blocked={blocked} "
          "scope=translated_pre_auth_wire_only", flush=True)
    return failed == 0 and blocked == 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    p.add_argument("--group", choices=tuple(GROUPS), required=True)
    a = p.parse_args()
    if not a.diagnostics or a.gameplay or a.connection_debug or a.backend_debug:
        p.error("requires isolated diagnostics only; no gameplay or extra raw tracing")
    print(f"GROUP_START group={a.group} maximum_attempts={len(GROUPS[a.group])}", flush=True)
    stack = Stack(a)
    relay = via = None
    try:
        stack.start()
        relay = Relay(stack.vp)
        via = ViaFixture(SimpleNamespace(root=stack.root, a=stack.a, vp=relay.port), a.viaproxy)
        via.start()
        return 0 if run_group(via, relay, a.group) else 1
    except Exception as error:
        print(f"PROBE_STACK_FAIL {type(error).__name__}; see present case records; "
              "unreached cases NOT RUN", flush=True)
        return 1
    finally:
        if via:
            via.stop()
        if relay:
            relay.close()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
