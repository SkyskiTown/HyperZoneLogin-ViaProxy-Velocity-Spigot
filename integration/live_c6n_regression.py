#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Preserve original selected actual oracles but pin C6N artifact and ENABLE
old status hook. A true old status round-trip precedes each modern scenario."""
import argparse
import sys
from live_c6n_status164 import BRIDGE_SHA,query_old,projection
from live_stack_boot import status
from live_hop_receipt_779 import HopFixture as OldHopFixture

class C6NFixture(OldHopFixture):
    instance=None
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        C6NFixture.instance=self
    def extension_options(self):
        return [*super().extension_options(),"-Dhzlvps.preNetty164.statusFixtureOnly=true"]
    def start(self,**kwargs):
        super().start(**kwargs)
        expected=projection(status(self.stack.vp))
        ok=query_old(self.port)==expected
        print(f"C6N_REGRESSION_PRECONDITION actual_old_status={ok}",flush=True)
        if not ok:raise RuntimeError("old status precondition not accepted")

def main():
    p=argparse.ArgumentParser(add_help=False)
    p.add_argument("--driver",required=True,choices=("prior","hop"))
    a,rest=p.parse_known_args()
    if a.driver=="prior":
        import live_c6k_prior as driver
    else:
        import live_hop_receipt_779 as driver
    # Substitute only the exact artifact pin and scoped fixture setup;
    # all original authentication/gameplay, receipt, phase, UUID and key
    # checks, labels, timeouts, and runner are unchanged.
    driver.BRIDGE_SHA=BRIDGE_SHA
    driver.HopFixture=C6NFixture
    saved=sys.argv
    sys.argv=[saved[0],*rest]
    try:
        rc=driver.main()
    finally:
        sys.argv=saved
    fixture=C6NFixture.instance
    if fixture is None or not (fixture.root/"raw.private.log").is_file():
        print("C6N_REGRESSION_STATUS_RESULT observed=False; old status markers NOT RUN",flush=True)
        return 1
    log=(fixture.root/"raw.private.log").read_text(errors="replace")
    markers=tuple(log.count("HZLVPS_164_STATUS "+mark) for mark in
        ("requested loopback fixture only","request-translated","actual-backend-response","response-written","rejected reason=","write-failed"))
    exact=markers==(1,1,1,1,0,0)
    print(f"C6N_REGRESSION_STATUS_RESULT requested={markers[0]} translated={markers[1]} origin={markers[2]} written={markers[3]} rejected={markers[4]} write_failed={markers[5]} exact={exact}",flush=True)
    return 0 if rc==0 and exact else 1

if __name__=="__main__":
    raise SystemExit(main())
