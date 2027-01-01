#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Read-only state metadata for C6. Debugger perturbs timing: never acceptance."""
import argparse
import pathlib
import re
import subprocess
import time

from live_stack_boot import Stack, path_args
from live_viaproxy_bridge import BridgeFixture
from live_auth_766 import run, normalization_markers

class TracedVia(BridgeFixture):
    def extension_options(self):
        return [*super().extension_options(),
                "-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:0"]

def attach(stack, via):
    raw=(via.root/"raw.private.log").read_text(errors="replace")
    matches=re.findall(r"Listening for transport dt_socket at address: (\d{1,5})\b",raw)
    if len(matches)!=1:
        raise RuntimeError("diagnostic port absent or ambiguous")
    log=via.root/"state-metadata.private.txt"
    source=pathlib.Path(__file__).with_name("ViaStateTrace.java").resolve()
    with log.open("wb") as out:
        trace=subprocess.Popen([str(stack.a.java_home/"bin/java"),"--add-modules","jdk.jdi",
                                str(source),matches[0]],cwd=via.root,stdout=out,stderr=subprocess.STDOUT)
    try:
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            if trace.poll() is not None:
                raise RuntimeError("state trace exited before readiness")
            if "ATTACHED state metadata only" in log.read_text(errors="replace"):
                return trace
            time.sleep(.2)
        raise RuntimeError("state trace attachment deadline")
    except BaseException:
        trace.terminate()
        trace.wait(timeout=10)
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy",type=pathlib.Path,required=True)
    p.add_argument("--bridge",type=pathlib.Path,required=True)
    p.add_argument("--bridge-sha",required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("requires isolated gameplay, with ViaProxy state trace only")
    if not re.fullmatch(r"[0-9a-f]{64}",a.bridge_sha):
        p.error("requires exact own artifact hash")
    stack=Stack(a)
    via=TracedVia(stack,a.viaproxy,a.bridge,a.bridge_sha)
    trace=None
    try:
        stack.start();via.start()
        trace=attach(stack,via)
        print("DIAGNOSTIC state-only JDI attached; not acceptance",flush=True)
        outcome=run(stack,via)
        marker=normalization_markers((via.root/"raw.private.log").read_text(errors="replace"))
        if trace.poll() is not None:
            raise RuntimeError("state trace ended before scenario")
        return 0 if outcome and marker else 1
    except Exception as e:
        print("DIAGNOSTIC_766_FAIL "+type(e).__name__,flush=True)
        return 1
    finally:
        via.stop()
        if trace is not None:
            try:trace.wait(timeout=5)
            except subprocess.TimeoutExpired:
                trace.terminate()
                try:trace.wait(timeout=5)
                except subprocess.TimeoutExpired:trace.kill();trace.wait()
            print("STOP JDI trace exit="+str(trace.returncode),flush=True)
        stack.stop()

if __name__=="__main__":
    raise SystemExit(main())
