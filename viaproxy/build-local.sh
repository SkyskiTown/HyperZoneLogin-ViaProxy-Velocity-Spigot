#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
if [[ $# != 3 ]]; then echo "usage: bash viaproxy/build-local.sh JAVA_HOME OFFICIAL_VIAPROXY_JAR EMPTY_OUTPUT_DIR" >&2; exit 2; fi
root="$(cd "$(dirname "$0")/.." && pwd)"
java_home="$(realpath "$1")"; api="$(realpath "$2")"; out="$(realpath -m "$3")"
expected=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
[[ "$(sha256sum "$api" | cut -d' ' -f1)" == "$expected" ]]
[[ "$("$java_home/bin/javac" -version 2>&1)" == javac\ 25* ]]
[[ ! -e "$out" ]]; mkdir -p "$out/classes" "$out/test"
{ find "$root/viaproxy/src/main/java" -name '*.java' -print; printf '%s\n' "$root/core/src/main/java/org/hzlvps/bridge/ClientVersionMetadata.java" "$root/core/src/main/java/org/hzlvps/bridge/VersionMetadataKey.java"; } | sort > "$out/main.sources"
find "$root/viaproxy/src/test/java" -name '*.java' -print | sort > "$out/test.sources"
"$java_home/bin/javac" -proc:none --release 25 -encoding UTF-8 -cp "$api" -d "$out/classes" @"$out/main.sources"
cp "$root/viaproxy/src/main/resources/viaproxy.yml" "$out/classes/"
mkdir "$out/classes/LICENSES"
cp "$root/LICENSES/GPL-3.0-or-later.txt" "$out/classes/LICENSES/"
"$java_home/bin/jar" --create --date=2027-01-01T00:00:00Z --file "$out/hzlvps-legacy-compatibility.jar" -C "$out/classes" .
"$java_home/bin/javac" -proc:none --release 25 -encoding UTF-8 -cp "$api:$out/classes" -d "$out/test" @"$out/test.sources"
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.LegacyHelloTest
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.HopKeyBindingTest
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.PreNetty164PreludeTest
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.PreNetty164StatusTest
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.PreNetty164LoginBoundaryTest
"$java_home/bin/java" -ea -cp "$api:$out/classes:$out/test" org.hzlvps.viaproxy.PreNetty164EncryptionBoundaryTest
sha256sum "$out/hzlvps-legacy-compatibility.jar"
