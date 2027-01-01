#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Public CI: exact official sources, CPU-only standard runner; no original private Spigot, no credentials.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
: "${RUNNER_TEMP:?}" "${CI_OUTPUT_DIR:?}"
stage="$(mktemp -d "$RUNNER_TEMP/hzlvps-ci.XXXXXXXX")"
if [[ -e "$CI_OUTPUT_DIR" ]]; then echo "CI output already present"; exit 78; fi
mkdir -p "$CI_OUTPUT_DIR"
fetch() {
    local url="$1" sha="$2" destination="$3"
    curl --proto '=https' --proto-redir '=https' --fail --location --silent --show-error --retry 2 --max-time 240 "$url" -o "$destination"
    echo "$sha  $destination" | sha256sum --check
}
fetch 'https://github.com/adoptium/temurin25-binaries/releases/download/jdk-25.0.5.1%2B2/OpenJDK25U-jdk_x64_linux_hotspot_25.0.5.1_2.tar.gz' '760f91b22c3efc9bd1b64ff950598231be82928cc807e30691a0e7a2995a62c0' "$stage/java25.tar.gz"
mkdir "$stage/jdk"; tar -xzf "$stage/java25.tar.gz" --strip-components=1 -C "$stage/jdk"
export JAVA_HOME="$stage/jdk"
fetch 'https://fill-data.papermc.io/v1/objects/b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78/velocity-4.4.1-1.jar' 'b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78' "$stage/velocity-4.4.1.jar"
fetch 'https://fill-data.papermc.io/v1/objects/14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d/velocity-4.4.2-1.jar' '14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d' "$stage/velocity-4.4.2.jar"
fetch 'https://github.com/HyperZoneLogin/HyperzoneLogin/releases/download/weekly-2026.W52/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar' 'afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3' "$stage/hzl.jar"
status=0
mkdir -p "$CI_OUTPUT_DIR/core" "$CI_OUTPUT_DIR/velocity-4.4.1" "$CI_OUTPUT_DIR/velocity-4.4.2"
if CORE_BUILD_DIR="$stage/core" bash scripts/test-forwarding-core.sh 2>&1 | tee "$CI_OUTPUT_DIR/core/test-results.txt"; then
    echo 'PASS CI core' | tee "$CI_OUTPUT_DIR/core/status.txt"
else
    status=1; echo 'FAIL CI core' | tee "$CI_OUTPUT_DIR/core/status.txt"
fi
if [[ -f "$stage/core/forwarding-core.jar" ]]; then cp "$stage/core/forwarding-core.jar" "$CI_OUTPUT_DIR/core/"; fi
for version in 4.4.1 4.4.2; do
    if VELOCITY_JAR="$stage/velocity-$version.jar" HZL_JAR="$stage/hzl.jar" VELOCITY_BUILD_DIR="$stage/build-$version" bash scripts/test-velocity-admission.sh 2>&1 | tee "$CI_OUTPUT_DIR/velocity-$version/test-results.txt"; then
        echo "PASS CI Velocity $version" | tee "$CI_OUTPUT_DIR/velocity-$version/status.txt"
    else
        status=1; echo "FAIL CI Velocity $version" | tee "$CI_OUTPUT_DIR/velocity-$version/status.txt"
    fi
    if [[ -f "$stage/build-$version/hzlvps-admission.jar" ]]; then cp "$stage/build-$version/hzlvps-admission.jar" "$CI_OUTPUT_DIR/velocity-$version/"; fi
done
if [[ -f "$CI_OUTPUT_DIR/velocity-4.4.1/hzlvps-admission.jar" && -f "$CI_OUTPUT_DIR/velocity-4.4.2/hzlvps-admission.jar" ]] &&
    cmp -s "$CI_OUTPUT_DIR/velocity-4.4.1/hzlvps-admission.jar" "$CI_OUTPUT_DIR/velocity-4.4.2/hzlvps-admission.jar"; then
    echo 'PASS byte-identical Velocity builds' | tee "$CI_OUTPUT_DIR/compare.txt"
else
    status=1; echo 'FAIL or BLOCKED byte comparison' | tee "$CI_OUTPUT_DIR/compare.txt"
fi
find "$CI_OUTPUT_DIR" -name '*.jar' -type f -print0 | sort -z | xargs -0 -r sha256sum > "$CI_OUTPUT_DIR/SHA256SUMS.txt"
exit "$status"
