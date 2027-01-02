#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Run real PlaceholderAPI parser with exact pinned dependency and passive observer, preserving C6P original checks."""
import argparse, collections, pathlib, re, shutil, sys
import live_c6p_version as version
from prepare_hzl_runtime import sha256

PAPI_SHA="fde03259f5af6938f3c33eeb4d814000a1adabf1d2304ce14970be81f609a437"
EXPANSION_SHA="7ab5b4cef5ba245c50f7f459cde1751a063440a87cb333d30aa1ba7a83d5065f"
class PapiStack(version.VersionStack):
    options=None
    def fixture_additions(self):
        flags=super().fixture_additions()
        p=self.options
        plugin_dir=self.backend/'plugins'
        for jar,expected,name in [(p.papi_jar,PAPI_SHA,'PlaceholderAPI.jar'),
              (p.papi_expansion,EXPANSION_SHA,'hzlvps-version-placeholders.jar'),
              (p.papi_observer,p.observer_sha,'hzlvps-papi-observer.jar')]:
            if sha256(jar)!=expected:raise RuntimeError("Wrong pinned dependency: "+name)
            shutil.copyfile(jar,plugin_dir/name)
            print("PASS PAPI INPUT "+name+" SHA256="+expected,flush=True)
        cfg=plugin_dir/'PlaceholderAPI';cfg.mkdir(mode=0o700)
        (cfg/'config.yml').write_text("check_updates: false\ncloud_enabled: false\nuse_adventure_provided_replacer: false\n")
        return flags

def main():
    p=argparse.ArgumentParser(add_help=False)
    p.add_argument('--papi-jar',required=True,type=pathlib.Path)
    p.add_argument('--papi-expansion',required=True,type=pathlib.Path)
    p.add_argument('--papi-observer',required=True,type=pathlib.Path)
    p.add_argument('--observer-sha',required=True)
    own,rest=p.parse_known_args()
    if not re.fullmatch(r'[a-f0-9]{64}',own.observer_sha):p.error("pin observer SHA-256")
    PapiStack.options=own;version.VersionStack=PapiStack
    args=sys.argv;sys.argv=[args[0],*rest]
    try:rc=version.main()
    finally:sys.argv=args
    s=PapiStack.instance
    if s is None:return 1
    bl,_=s.logs()
    observed=collections.Counter(re.findall(r'HZLVPS_PAPI joined ([^\r\n]+)',bl))
    marker=bl.count('HZLVPS_PAPI startup unknown=true unsupported=true')
    stale_true=bl.count('HZLVPS_PAPI stale unknown=true')
    stale_false=bl.count('HZLVPS_PAPI stale unknown=false')
    if 'legacy' in rest:
        wanted=collections.Counter({'unknown|unknown|unknown':1,'1.8.x|47|26.4':1,'1.9|107|26.4':1})
    elif '779' in rest:wanted=collections.Counter({'26.4.1|779|26.4':3})
    else:wanted=collections.Counter({'1.7.6-1.7.10|5|26.4':2})
    if 'wrong' in rest:wanted=collections.Counter({'unknown|unknown|unknown':sum(wanted.values())})
    exact=observed==wanted and marker==1 and stale_true==sum(wanted.values()) and stale_false==0
    print(f"C6P_PAPI_RESULT observed={sorted(observed.items())} expected={sorted(wanted.items())} startup={marker} stale_good={stale_true} stale_bad={stale_false} exact={exact}",flush=True)
    return 0 if rc==0 and exact else 1
if __name__=='__main__':raise SystemExit(main())
