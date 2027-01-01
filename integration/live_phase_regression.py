#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Re-run exact previously successful selected translated-family tests with new own phase JAR."""
import argparse
import pathlib

from live_stack_boot import path_args
from live_phase_766 import ExperimentStack, BRIDGE_SHA, phase_markers
from live_viaproxy_bridge import BridgeFixture
import live_auth_5
import live_auth_759
import live_auth_340
import live_auth_393

FAMILIES = {
    "5": live_auth_5,
    "340": live_auth_340,
    "393": live_auth_393,
    "759": live_auth_759,
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--family", choices=FAMILIES, required=True)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--bridge", type=pathlib.Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("explicit isolated gameplay diagnostics only; no debugger")
    a.mode = "barrier"
    stack = ExperimentStack(a)
    via = BridgeFixture(stack, a.viaproxy, a.bridge, BRIDGE_SHA)
    selected = FAMILIES[a.family]
    try:
        print(f"PHASE_PRIOR_REGRESSION family={a.family} candidate={a.version}", flush=True)
        stack.start()
        via.start()
        original = selected.run(stack, via)
        # Reuse strict original fixture's exact normalization oracle and
        # existing barrier oracle: same three sessions, two native transitions.
        bridge = selected.normalization_markers((via.root/"raw.private.log").read_text(errors="replace"))
        markers = phase_markers(stack.logs()[1], "barrier", 0)
        print(f"PHASE_PRIOR_RESULT original={original} markers={markers} bridge={bridge}", flush=True)
        return 0 if original and markers and bridge else 1
    except Exception as error:
        print("PHASE_PRIOR_STACK_FAIL " + type(error).__name__ + "; unreached cases NOT RUN", flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
