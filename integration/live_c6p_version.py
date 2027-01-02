#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""C6P initial actual metadata regression. Existing original tests and their oracles remain unchanged."""
import argparse, collections, os, pathlib, re, secrets, sys
from live_c6n_regression import C6NFixture
from live_hop_receipt_779 import ExperimentStack as BaseStack
from prepare_hzl_runtime import sha256

VIA_SHA='cbdf0b252eb3dd83c045981fe91a5ecea961bbaf56f9b341ffd2cfbf42e47d4e'
VELOCITY_SHA='05815ec2bb044a36b793be625eb06d416e138f65a7a531e531928da30b3c09bf'
SPIGOT_SHA='0a381bd72644be95c540dc4d086bdf92664b90ab5fef08c166e3daf101f11d1c'
class VersionStack(BaseStack):
    instance=None
    mode='good'
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);VersionStack.instance=self
    def own_velocity_sha(self): return VELOCITY_SHA
    def own_spigot_sha(self): return SPIGOT_SHA
    def fixture_additions(self):
        self.version_path=self.proxy/'plugins/hzlvps-admission/version-metadata.key'
        self.via_key=self.root/'via-version.key'
        key=secrets.token_bytes(32)
        for path,data in [(self.version_path,key),(self.via_key,key if self.mode=='good' else secrets.token_bytes(32))]:
            with os.fdopen(os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as out:out.write(data)
        return ['-Dhzlvps.versionMetadata.fixtureOnly=true']
class VersionFixture(C6NFixture):
    def extension_options(self):
        return [*super().extension_options(),'-Dhzlvps.versionMetadata.keyFile='+str(self.stack.via_key)]

def main():
    p=argparse.ArgumentParser(add_help=False)
    p.add_argument('--driver',required=True,choices=('prior','hop'))
    p.add_argument('--key-mode',choices=('good','wrong'),required=True)
    known,rest=p.parse_known_args();VersionStack.mode=known.key_mode
    if known.driver=='prior':
        import live_c6k_prior as driver
        expected=collections.Counter({5:2})
    else:
        import live_hop_receipt_779 as driver
        if '779' in rest:expected=collections.Counter({779:3})
        elif 'legacy' in rest:expected=collections.Counter({47:1,107:1})
        else:p.error('prior 5, hop 779 or legacy only')
    driver.BRIDGE_SHA=VIA_SHA;driver.HopFixture=VersionFixture;driver.ExperimentStack=VersionStack
    saved=sys.argv;sys.argv=[saved[0],*rest]
    try:rc=driver.main()
    finally:sys.argv=saved
    s=VersionStack.instance;via=C6NFixture.instance
    if s is None or via is None:return 1
    bl,_=s.logs();vlog=(via.root/'raw.private.log').read_text(errors='replace')
    # Velocity's console logger is not included in the diagnostic network appender.
    # Read its single original stdout source, never combine duplicated streams.
    vl=(s.proxy/'server.raw.log').read_text(errors='replace')
    observations=collections.Counter(int(x) for x in re.findall(r'HZLVPS_VERSION backend observed protocol=(\d+) version=',bl))
    unknown=bl.count('HZLVPS_VERSION backend unknown')
    front=(vlog.count('HZLVPS_VERSION front observed'),vl.count('HZLVPS_VERSION front verified'),vl.count('HZLVPS_VERSION backend bound'))
    # Selected genuine joins: 5 reconnect twice, mixed direct native control + 47 + 107, 779 three actual admissions.
    # Check exact observed versions, and require both independent hop marker families with no missing backend bind.
    expected_unknown=1 if known.driver=='hop' and 'legacy' in rest else 0
    if known.key_mode=='wrong':expected_unknown+=sum(expected.values());want=collections.Counter();
    else:want=expected
    marker_valid=(front[2]==sum(want.values()) and (front[1]>=front[2] and front[0]>=front[1] if known.key_mode=='good' else front[1]==0))
    exact=observations==want and unknown==expected_unknown and marker_valid
    print(f'C6P_VERSION_RESULT mode={known.key_mode} observed={sorted(observations.items())} expected={sorted(want.items())} unknown={unknown} expected_unknown={expected_unknown} front_observed={front[0]} front_verified={front[1]} backend_bound={front[2]} exact={exact}',flush=True)
    markers=tuple(vlog.count('HZLVPS_164_STATUS '+m) for m in ('requested loopback fixture only','request-translated','actual-backend-response','response-written','rejected reason=','write-failed'))
    print(f'C6P_OLD_STATUS_RESULT exact={markers==(1,1,1,1,0,0)}',flush=True)
    return 0 if rc==0 and exact and markers==(1,1,1,1,0,0) else 1
if __name__=='__main__':raise SystemExit(main())
