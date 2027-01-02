#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Local Java 25 only. No network, no Actions, no game servers, no production files.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
if [[ -z "${JAVA_HOME:-}" || ! -x "$JAVA_HOME/bin/javac" ]]; then
    echo "Provide verified Java 25 via JAVA_HOME" >&2; exit 78
fi
javac="$JAVA_HOME/bin/javac"
java="$JAVA_HOME/bin/java"
jar="$JAVA_HOME/bin/jar"
if ! "$javac" -version 2>&1 | grep -Eq '^javac 25([.]|$)'; then
    echo "Java 25 required" >&2; exit 78
fi
out="${CORE_BUILD_DIR:-$root/work/core-build}"
# Never remove caller-supplied directories or existing artifacts.
if [[ -e "$out" ]]; then echo "Build output exists; choose a fresh path" >&2; exit 78; fi
mkdir -p "$out/main" "$out/test"
mapfile -t main < <(find core/src/main/java -name '*.java' | LC_ALL=C sort)
mapfile -t tests < <(find core/src/test/java -name '*.java' | LC_ALL=C sort)
"$javac" --release 25 -encoding UTF-8 -g:none -Xlint:all -Werror -d "$out/main" "${main[@]}"
"$javac" --release 25 -encoding UTF-8 -g:none -Xlint:all -Werror -cp "$out/main" -d "$out/test" "${tests[@]}"
mkdir -p "$out/main/META-INF"
cp LICENSES/GPL-3.0-or-later.txt "$out/main/META-INF/LICENSE-GPL-3.0-or-later.txt"
cp core/NOTICE.txt "$out/main/META-INF/NOTICE.txt"
# Keep entry ordering and timestamp deterministic for clean-checkout reproduction.
"$jar" --create --date=2027-01-01T00:00:00Z --file "$out/forwarding-core.jar" -C "$out/main" .
fixture=$(python3 core/src/test/fixtures/generate_forwarding_v1_fixture.py)
"$java" -cp "$out/main:$out/test" org.hzlvps.bridge.ForwardingCoreTest "$fixture"
admission_fixture=$(python3 core/src/test/fixtures/generate_admission_v1_fixture.py)
"$java" -cp "$out/main:$out/test" org.hzlvps.bridge.AdmissionCoreTest "$admission_fixture"
read -r front back < <(python3 core/src/test/fixtures/generate_version_metadata_fixture.py)
"$java" -cp "$out/main:$out/test" org.hzlvps.bridge.ClientVersionMetadataTest "$front" "$back"
sha256sum "$out/forwarding-core.jar"
