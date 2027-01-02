#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""No-password cold-start 766 diagnostic on exact C6J+C6I; not a fix."""
import argparse
from pathlib import Path
import time
from live_auth_766 import Client766, CONFIG_SB, normalization_markers
from live_hzl_auth import wait_play, observe, joins
from live_phase_native_mixed import phase_snapshot, quiet
from live_hop_receipt_779 import ExperimentStack, HopFixture, BRIDGE_SHA, key_reconciled
from live_stack_boot import path_args

class StartupClient(Client766):
    def __init__(self, via):
        self.login_acks = self.initial_settings = 0
        super().__init__(via)
    def send(self, pid, data=b""):
        # First call original send and count successfully transmitted packet type only.
        super().send(pid, data)
        if self.state == "login" and pid == 3:
            self.login_acks += 1
        elif self.state == "config" and pid == CONFIG_SB["settings"]:
            self.initial_settings += 1

def classify(client, waiting):
    if waiting:
        if (client.login_completed and client.state == "play" and not client.closed
            and client.login_acks == client.initial_settings == client.config_completions == 1
            and client.reconfigurations == 0 and client.registries > 0
            and client.known_pack_requests > 0 and client.play_logins == 1):
            return "waiting-config-complete"
        return "unexpected-waiting-counters"
    if (client.login_completed and client.state == "config" and not client.closed
        and client.login_acks == client.initial_settings == 1
        and client.config_completions == client.registries == client.known_pack_requests == 0
        and client.play_logins == 0):
        return "historical-empty-config-stall"
    return "other-no-waiting"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy",type=Path,required=True)
    p.add_argument("--bridge",type=Path,required=True)
    p.add_argument("--settle-ms",type=int,choices=(0,3000),required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic",action="store_true",required=True)
    a=p.parse_args()
    if not a.diagnostics or not a.gameplay or a.connection_debug or a.backend_debug:
        p.error("isolated diagnostic only, no debugger")
    a.mode="barrier"
    stack=ExperimentStack(a)
    via=HopFixture(stack,a.viaproxy,a.bridge,BRIDGE_SHA)
    try:
        print(f"C6L_STARTUP candidate={a.version} settle_ms={a.settle_ms}",flush=True)
        stack.start()
        via.start()
        if a.settle_ms:
            time.sleep(a.settle_ms/1000)
        before=phase_snapshot(stack.logs()[1])
        initial_auth, profiles=observe(stack)
        clean=quiet(before,0) and initial_auth is None and not profiles and joins(stack)==0
        if not clean:
            print("C6L_RESULT precondition=False; probe NOT RUN",flush=True)
            return 1
        with StartupClient(via) as client:
            waiting=wait_play(client)
            result=classify(client,waiting)
            current_auth, current_profiles=observe(stack)
            safe=current_auth is None and not current_profiles and joins(stack)==0
            print(f"C6L_CLIENT outcome={result} state={client.state} closed={client.closed} login_completed={client.login_completed} "
                  f"sent_ack={client.login_acks} sent_settings={client.initial_settings} configs={client.config_completions} "
                  f"registry={client.registries} packs={client.known_pack_requests} play_logins={client.play_logins} "
                  f"no_admission={safe}",flush=True)
        native=phase_snapshot(stack.logs()[1])
        phase=quiet(native,1) and native.armed==1
        log=(via.root/"raw.private.log").read_text(errors="replace")
        ingress=log.count("Connected successfully! Switching to CONFIGURATION state")
        finish=log.count("Configuration finished! Switching to PLAY state")
        bridge=normalization_markers(log)
        keys=key_reconciled(log,"coldstart")
        print(f"C6L_OBSERVATION via_config_enter={ingress} via_play_enter={finish} native_arm={native.armed} "
              f"phase_quiet={phase} bridge={bridge} keys={keys}",flush=True)
        passed=result=="waiting-config-complete" and safe and phase and bridge and keys and ingress==finish==1
        print(f"C6L_RESULT passed={passed} outcome={result} no_admission={safe}",flush=True)
        return 0 if passed else 1
    except Exception as error:
        print("C6L_STACK_FAIL "+type(error).__name__+"; unreached probe NOT RUN",flush=True)
        return 1
    finally:
        via.stop()
        stack.stop()

if __name__=="__main__":
    raise SystemExit(main())
