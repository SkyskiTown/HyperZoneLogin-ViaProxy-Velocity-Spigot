#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Real wire diagnosis only: protocol 778, 47, 107; no credential submission."""
import argparse
import pathlib
import time
from types import SimpleNamespace
from live_stack_boot import Stack, path_args
from live_hzl_auth import wait_play
from live_viaproxy import ViaFixture
from live_viaproxy_legacy import LegacyClient
from legacy_wire_observer import Relay

def probe(stack,via,relay,protocol,*,require_waiting=False):
    initial=len(relay.records())
    client=via.client("FixtureUser") if protocol==778 else LegacyClient(via,protocol)
    with client:
        try:waiting=wait_play(client)
        except Exception as e:
            print("PROBE_CLIENT_EXCEPTION "+type(e).__name__,flush=True);waiting=False
    deadline=time.monotonic()+3
    while time.monotonic()<deadline:
        rec=relay.records()[initial:]
        if len(rec)==1 and all(rec[0]):break
        time.sleep(.15)
    rec=relay.records()[initial:]
    if len(rec)!=1 or not all(rec[0]):
        print(f"FAIL OBSERVE protocol={protocol} count={len(rec)}",flush=True);return False
    identity,auth=rec[0]
    print(f"OBSERVE protocol={protocol} uuid_type={identity} auth_request={auth} waiting_play={waiting}",flush=True)
    # Require actual valid observation; do not equate observation with login success.
    return identity in ("nil","canonical","other") and auth in ("online","offline") and (waiting or not require_waiting)

def main():
    p=argparse.ArgumentParser(description=__doc__);path_args(p)
    p.add_argument("--viaproxy",type=pathlib.Path,required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.diagnostics:p.error("explicit isolated diagnostics required")
    stack=Stack(a); relay=None;via=None
    try:
        stack.start()
        relay=Relay(stack.vp)
        # ViaProxy targets this transparent loopback relay, not a different server.
        via=ViaFixture(SimpleNamespace(root=stack.root,a=stack.a,vp=relay.port),a.viaproxy)
        via.start()
        results=[probe(stack,via,relay,p) for p in (778,47,107)]
        print(f"OBSERVATION_RESULT passed={sum(results)} failed={len(results)-sum(results)}",flush=True)
        return 0 if all(results) else 1
    except Exception as e:
        print("PROBE_STACK_FAIL "+type(e).__name__,flush=True);return 1
    finally:
        if via:via.stop()
        if relay:relay.close()
        stack.stop()
if __name__=="__main__":raise SystemExit(main())
