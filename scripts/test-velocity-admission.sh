#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Local compilation and synthetic API tests, not a proxy/game-server launch.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
: "${JAVA_HOME:?verified Java 25 required}" "${VELOCITY_JAR:?pinned Velocity JAR required}" "${HZL_JAR:?pinned HZL JAR required}" "${VELOCITY_BUILD_DIR:?fresh output path required}"
javac="$JAVA_HOME/bin/javac"; java="$JAVA_HOME/bin/java"; jar="$JAVA_HOME/bin/jar"
"$javac" -version 2>&1 | grep -Eq '^javac 25([.]|$)'
vhash=$(sha256sum "$VELOCITY_JAR" | cut -d' ' -f1)
hhash=$(sha256sum "$HZL_JAR" | cut -d' ' -f1)
case "$vhash" in
  b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78) version=4.4.1 ;;
  14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d) version=4.4.2 ;;
  *) echo "Unpinned Velocity artifact"; exit 78 ;;
esac
[[ "$hhash" == afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3 ]]
out="$VELOCITY_BUILD_DIR"
if [[ -e "$out" ]]; then echo "Build output already exists"; exit 78; fi
mkdir -p "$out/main" "$out/test" "$out/fixtures"
printf 'Pinned Velocity %s, HZL weekly 12d55c6a\n' "$version"
mapfile -t core < <(find core/src/main/java -name '*.java' | LC_ALL=C sort)
mapfile -t main < <(find velocity/src/main/java -name '*.java' | LC_ALL=C sort)
mapfile -t tests < <(find velocity/src/test/java -name '*.java' | LC_ALL=C sort)
# HZL Kotlin compiler annotations are not bundled in this bootstrap JAR;
# ignore external classfile annotation diagnostics only, retain all source lint + Werror.
"$javac" --release 25 -encoding UTF-8 -g:none -proc:none -Xlint:all,-classfile -Werror -cp "$VELOCITY_JAR:$HZL_JAR" -d "$out/main" "${core[@]}" "${main[@]}"
"$javac" --release 25 -encoding UTF-8 -g:none -proc:none -Xlint:all,-classfile -Werror -cp "$out/main:$VELOCITY_JAR:$HZL_JAR" -d "$out/test" "${tests[@]}"
cp velocity/src/main/resources/velocity-plugin.json "$out/main/"
mkdir -p "$out/main/META-INF"
cp LICENSES/GPL-3.0-or-later.txt LICENSES/AGPL-3.0-or-later.txt "$out/main/META-INF/"
cp velocity/NOTICE.txt "$out/main/META-INF/NOTICE.txt"
"$jar" --create --date=2027-01-01T00:00:00Z --file "$out/hzlvps-admission.jar" -C "$out/main" .
"$java" -cp "$out/main:$out/test:$VELOCITY_JAR:$HZL_JAR" org.hzlvps.velocity.VelocityAdmissionTest "$out/fixtures"
"$java" -cp "$out/main:$out/test:$VELOCITY_JAR:$HZL_JAR" org.hzlvps.velocity.PhaseChatBarrierTest "$out/fixtures"
sha256sum "$out/hzlvps-admission.jar"
