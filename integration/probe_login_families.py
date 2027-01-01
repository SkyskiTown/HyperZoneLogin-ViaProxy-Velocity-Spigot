#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""0012-A: credential-free Login Hello wire observations through unmodified ViaProxy.

Synthetic loopback only. The frontend client sends exactly two pre-compression
frames and never sends an encryption response, login ACK, password or command.
The original Relay only classifies the first translated 778 hello and response;
this probe neither edits them nor proves waiting play/auth/gameplay.
"""
import argparse
import pathlib
import socket
import struct
import time
from types import SimpleNamespace

from legacy_wire_observer import Relay
from live_stack_boot import NAME, Stack, offline_uuid, path_args, string, vint
from live_viaproxy import ViaFixture

# Retest all three 0011-A controls, then the six mandatory new families.
# Protocol 47 here is modern VarInt-framed 1.8.x, NOT pre-Netty 1.4.2.
PROTOCOLS = (778, 47, 107, 5, 340, 393, 759, 766, 779)
NAME_ONLY = (47, 107, 5, 340, 393)
WITH_UUID = (766, 778, 779)
CONTROLS = {778: ("canonical", "offline"), 47: ("nil", "online"), 107: ("nil", "online")}
IDENTITIES = ("canonical", "nil", "other")
AUTH_REQUESTS = ("offline", "online")
OBSERVE_SECONDS = 8.0


def _frame(body):
    return vint(len(body)) + body


def login_frames(protocol, port):
    """Return fixed synthetic handshake + login start; no arbitrary name/host."""
    if type(protocol) is not int or protocol not in PROTOCOLS:
        raise ValueError("unsupported modern fixture protocol")
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("invalid fixture port")
    handshake = _frame(b"\0" + vint(protocol) + string("localhost") + struct.pack(">H", port) + b"\2")
    hello = b"\0" + string(NAME)
    if protocol == 759:
        # 1.19.0: absent optional profile public-key data. No UUID field.
        hello += b"\0"
    elif protocol in WITH_UUID:
        # 1.20.2+: mandatory UUID. Use our known synthetic offline identity,
        # never a nil or externally claimed identity.
        hello += offline_uuid(NAME).bytes
    elif protocol not in NAME_ONLY:
        raise AssertionError("missing reviewed hello format")
    return handshake, _frame(hello)


def complete_record(records):
    """Require one complete translated session; never guess from a partial one."""
    if len(records) != 1 or len(records[0]) != 2 or None in records[0]:
        return None
    return tuple(records[0])


def valid_observation(protocol, record):
    if protocol not in PROTOCOLS or record is None:
        return False
    if record[0] not in IDENTITIES or record[1] not in AUTH_REQUESTS:
        return False
    # For new families capture evidence only, do not presume a UUID defect.
    return protocol not in CONTROLS or record == CONTROLS[protocol]


def probe(via, relay, protocol):
    """Exactly one bounded, non-authenticating attempt against fixture loopback."""
    if not via.ready or via.process is None or via.process.poll() is not None:
        raise RuntimeError("ViaProxy fixture not ready")
    handshake, hello = login_frames(protocol, via.port)
    initial = len(relay.records())
    try:
        with socket.create_connection(("127.0.0.1", via.port), timeout=3) as client:
            client.settimeout(3)
            client.sendall(handshake)
            client.sendall(hello)
            deadline = time.monotonic() + OBSERVE_SECONDS
            while time.monotonic() < deadline:
                records = relay.records()[initial:]
                if len(records) > 1:
                    print(f"FAIL OBSERVATION protocol={protocol} ambiguous_sessions={len(records)}", flush=True)
                    return None
                record = complete_record(records)
                if record is not None:
                    return record
                time.sleep(.05)
    except OSError as error:
        print(f"PROBE_TRANSPORT protocol={protocol} error={type(error).__name__}", flush=True)
    # Do not run another family after an ambiguous/incomplete relay record:
    # a delayed record could otherwise be falsely attributed to a later probe.
    print(f"FAIL OBSERVATION protocol={protocol} incomplete_or_missing_session", flush=True)
    return None


def run(via, relay):
    passed = failed = blocked = 0
    aborted = False
    for protocol in PROTOCOLS:
        if aborted:
            print(f"BLOCKED OBSERVATION protocol={protocol} previous_session_unresolved", flush=True)
            blocked += 1
            continue
        record = probe(via, relay, protocol)
        if record is None:
            failed += 1
            aborted = True
            continue
        ok = valid_observation(protocol, record)
        # The unchanged observer returns only bounded classifications, not raw data.
        print(f"{'PASS' if ok else 'FAIL'} OBSERVATION protocol={protocol} "
              f"uuid_type={record[0]} auth_request={record[1]} "
              f"control={protocol in CONTROLS}", flush=True)
        if ok:
            passed += 1
        else:
            failed += 1
    print(f"OBSERVATION_RESULT passed={passed} failed={failed} blocked={blocked} "
          "scope=translated_pre_auth_wire_only", flush=True)
    return failed == 0 and blocked == 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    path_args(p)
    p.add_argument("--viaproxy", type=pathlib.Path, required=True)
    p.add_argument("--allow-isolated-cleartext-synthetic", action="store_true", required=True)
    a = p.parse_args()
    if not a.diagnostics or a.gameplay or a.connection_debug or a.backend_debug:
        p.error("requires isolated diagnostics only; no gameplay or extra raw tracing")
    stack = Stack(a)
    relay = via = None
    try:
        stack.start()
        relay = Relay(stack.vp)
        # Use official 3.5.1 unmodified; NO 0011-B adapter JAR is installed.
        via = ViaFixture(SimpleNamespace(root=stack.root, a=stack.a, vp=relay.port), a.viaproxy)
        via.start()
        return 0 if run(via, relay) else 1
    except Exception as error:
        print(f"PROBE_STACK_FAIL {type(error).__name__}; see present case records; "
              "unreached cases NOT RUN", flush=True)
        return 1
    finally:
        if via:
            via.stop()
        if relay:
            relay.close()
        stack.stop()


if __name__ == "__main__":
    raise SystemExit(main())
