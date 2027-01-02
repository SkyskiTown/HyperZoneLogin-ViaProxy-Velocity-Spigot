#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
: "${JAVA_HOME:?Java 25}" "${PAPI_JAR:?official PlaceholderAPI 2.12.3}" "${SPIGOT_BUILD_DIR:?verified prior local Spigot build}" "${PAPI_BUILD_DIR:?new output directory}"
[[ "$(sha256sum "$PAPI_JAR"|cut -d' ' -f1)" == fde03259f5af6938f3c33eeb4d814000a1adabf1d2304ce14970be81f609a437 ]]
[[ "$("$JAVA_HOME/bin/javac" -version 2>&1)" == javac\ 25* ]]
[[ ! -e "$PAPI_BUILD_DIR" ]]; mkdir -p "$PAPI_BUILD_DIR/main/META-INF"
mapfile -t src < <(find "$root/placeholderapi/src/main/java" -name '*.java' | sort)
"$JAVA_HOME/bin/javac" -proc:none --release 25 -encoding UTF-8 -g:none -Xlint:all,-classfile -Werror -cp "$PAPI_JAR:$SPIGOT_BUILD_DIR/external/*:$SPIGOT_BUILD_DIR/hzlvps-spigot-admission.jar" -d "$PAPI_BUILD_DIR/main" "${src[@]}"
cp "$root/placeholderapi/src/main/resources/plugin.yml" "$PAPI_BUILD_DIR/main/"
cp "$root/LICENSES/GPL-3.0-or-later.txt" "$PAPI_BUILD_DIR/main/META-INF/LICENSE-GPL-3.0.txt"
"$JAVA_HOME/bin/jar" --create --date=2027-01-01T00:00:00Z --file "$PAPI_BUILD_DIR/hzlvps-version-placeholders.jar" -C "$PAPI_BUILD_DIR/main" .
sha256sum "$PAPI_BUILD_DIR/hzlvps-version-placeholders.jar"
