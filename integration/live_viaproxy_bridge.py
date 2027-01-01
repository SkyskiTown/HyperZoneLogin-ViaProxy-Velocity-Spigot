#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Isolated actual tests of our GPL ViaProxy component; no production use."""
import argparse
import pathlib
import shutil
from types import SimpleNamespace
from live_stack_boot import Stack, path_args, check
from live_hzl_auth import run_auth, Client, FixtureError
from live_viaproxy import ViaFixture, STATUS_VERSIONS, status_ping
from live_viaproxy_legacy import run
from probe_legacy_wire import probe
from legacy_wire_observer import Relay
from prepare_hzl_runtime import sha256

class BridgeFixture(ViaFixture):
    def __init__(self, stack, jar, plugin, plugin_sha):
        super().__init__(stack,jar)
        self.plugin=plugin.resolve();self.plugin_sha=plugin_sha
    def extension_options(self):
        check(sha256(self.plugin)==self.plugin_sha,"INPUT own ViaProxy SHA256="+self.plugin_sha)
        plugins=self.root/"plugins";plugins.mkdir(mode=0o700)
        shutil.copyfile(self.plugin,plugins/"hzlvps-legacy-compatibility.jar")
        return ["-Dhzlvps.legacy.fixtureTargetPort="+str(self.stack.vp)]
    def evidence(self):
        # Only count expected sanitized markers; never disclose logs.
        data=(self.root/"raw.private.log").read_text(errors="replace")
        loaded="HZLVPS_LEGACY enabled loopback fixture only" in data
        a=data.count("HZLVPS_LEGACY normalized protocol=47")
        b=data.count("HZLVPS_LEGACY normalized protocol=107")
        print(f"BRIDGE_EVIDENCE enabled={loaded} protocol47={a} protocol107={b}",flush=True)
        return loaded,a,b

def main():
    p=argparse.ArgumentParser(description=__doc__);path_args(p)
    p.add_argument("--viaproxy",type=pathlib.Path,required=True)
    p.add_argument("--bridge",type=pathlib.Path,required=True)
    p.add_argument("--bridge-sha",required=True)
    p.add_argument("--scenario",choices=("probe","legacy","native"),required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.diagnostics or not a.gameplay:p.error("explicit isolated gameplay and diagnostics required")
    stack=Stack(a);relay=None;via=None
    try:
        stack.start()
        target=stack
        if a.scenario=="probe":
            relay=Relay(stack.vp);target=SimpleNamespace(root=stack.root,a=stack.a,vp=relay.port)
        via=BridgeFixture(target,a.viaproxy,a.bridge,a.bridge_sha);via.start()
        if a.scenario=="probe":
            observed=[probe(stack,via,relay,protocol,require_waiting=True) for protocol in (778,47,107)]
            records=relay.records()
            result=all(observed) and records==[("canonical","offline")]*3
            print(f"BRIDGE_WIRE_RESULT exact_canonical_offline={result}",flush=True)
            enabled,x,y=via.evidence()
            return 0 if result and enabled and x==1 and y==1 else 1
        if a.scenario=="legacy":
            result=run(stack,via)
            enabled,x,y=via.evidence()
            return 0 if result and enabled and x>=2 and y>=1 else 1
        wire=stack.wire()
        checks=[]
        for version,protocol in STATUS_VERSIONS:
            try:reported=status_ping(via.port,protocol);ok=reported==protocol
            except Exception:ok=False
            print(f"NATIVE_REGRESSION_STATUS {version} passed={ok}",flush=True);checks.append(ok)
        refused=False
        try:
            with Client(via.port) as c:c.pump(6)
        except FixtureError as error:
            refused=str(error)=="required encryption missing"
        print(f"NATIVE_REGRESSION_ENCRYPTED_ONLY_REFUSES_CLEARTEXT passed={refused}",flush=True)
        result=run_auth(stack,via.client)
        enabled,x,y=via.evidence()
        return 0 if wire and refused and all(checks) and result and enabled and x==0 and y==0 else 1
    except Exception as e:
        print("BRIDGE_STACK_FAIL "+type(e).__name__,flush=True);return 1
    finally:
        if via:via.stop()
        if relay:relay.close()
        stack.stop()
if __name__=="__main__":raise SystemExit(main())
