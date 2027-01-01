#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Private native state/type/call-site evidence; debugger runs never acceptance."""
import argparse
import pathlib
import re

from live_stack_boot import Stack, path_args
from live_viaproxy_bridge import BridgeFixture
from live_auth_766 import run, normalization_markers


class NativeTraceStack(Stack):
    def connection_trace_source(self):
        return pathlib.Path(__file__).with_name("NativePhaseTrace.java").resolve()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--bridge", type=pathlib.Path, required=True)
    p.add_argument("--bridge-sha", required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not (a.diagnostics and a.gameplay and a.connection_debug) or a.backend_debug:
        p.error("requires explicit native loopback trace, diagnostic and synthetic gameplay flags")
    if not re.fullmatch("[0-9a-f]{64}", a.bridge_sha):
        p.error("requires pinned own artifact SHA-256")
    stack = NativeTraceStack(a)
    via = BridgeFixture(stack, a.viaproxy, a.bridge, a.bridge_sha)
    try:
        stack.start()
        trace_file = stack.proxy / "connection-trace.private.txt"
        if stack.observer is None or stack.observer.poll() is not None:
            raise RuntimeError("native JDI observer unavailable")
        if "ATTACHED native phase metadata only" not in trace_file.read_text(errors="replace"):
            raise RuntimeError("native JDI observer not attached")
        via.start()
        print("DIAGNOSTIC native-phase metadata only; not acceptance", flush=True)
        outcome = run(stack, via)
        marker = normalization_markers((via.root / "raw.private.log").read_text(errors="replace"))
        if stack.observer.poll() is not None:
            raise RuntimeError("native JDI observer exited before scenario end")
        return 0 if outcome and marker else 1
    except Exception as e:
        print("NATIVE_DIAGNOSTIC_766_FAIL " + type(e).__name__, flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
