#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Independently cross-check our built artifact with exact original receiving library.
set -euo pipefail
[[ $# == 5 ]] || { echo "usage: test-hop-peer.sh JAVA_HOME VIAPROXY_JAR VELOCITY_JAR OWN_JAR EMPTY_DIR" >&2; exit 2; }
root="$(cd "$(dirname "$0")/.." && pwd)"
java="$(realpath "$1")"; via="$(realpath "$2")"; vel="$(realpath "$3")"; own="$(realpath "$4")"; out="$(realpath -m "$5")"
[[ "$("$java/bin/javac" -version 2>&1)" == javac\ 25* ]]
[[ "$(sha256sum "$via" | cut -d' ' -f1)" == d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c ]]
case "$(sha256sum "$vel" | cut -d' ' -f1)" in
 b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78|14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d) ;;
 *) exit 2 ;;
esac
[[ ! -e "$out" ]]; mkdir -p "$out"
"$java/bin/javac" -proc:none --release 25 -encoding UTF-8 -cp "$via:$own:$vel" -d "$out" "$root/viaproxy/src/test/cross/java/org/hzlvps/viaproxy/HopKeyPeerTest.java"
"$java/bin/java" -ea -cp "$via:$own:$vel:$out" org.hzlvps.viaproxy.HopKeyPeerTest
