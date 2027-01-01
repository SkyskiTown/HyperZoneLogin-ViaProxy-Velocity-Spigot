#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify official ViaProxy config parsing and actual private listener only."""
import argparse
import pathlib
import socket
from types import SimpleNamespace

from live_viaproxy import ViaFixture

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("java_home","viaproxy","scratch"):
        p.add_argument("--"+name.replace("_","-"),type=pathlib.Path,required=True)
    a=p.parse_args()
    root=a.scratch.resolve()
    root.mkdir(mode=0o700,exist_ok=False)
    with socket.socket() as target:
        # No backend listens, so no chance of authenticating against a live server.
        target.bind(("127.0.0.1",0))
        pseudo=SimpleNamespace(root=root,vp=target.getsockname()[1],
                               a=SimpleNamespace(java_home=a.java_home.resolve()))
        via=ViaFixture(pseudo,a.viaproxy)
        try:
            via.start(require_status=False)
            print("VIA_PREFLIGHT_RESULT PASS listener ONLY, status and auth NOT RUN",flush=True)
            return 0
        except Exception as error:
            print("VIA_PREFLIGHT_RESULT FAIL "+type(error).__name__,flush=True)
            return 1
        finally:via.stop()
if __name__=="__main__":raise SystemExit(main())
