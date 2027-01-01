#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# User-supplied pinned Spigot, extracted external dependencies only, no downloads/Actions.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"; cd "$root"
: "${JAVA_HOME:?verified Java 25}" "${SPIGOT_JAR:?original pinned Spigot jar}" "${SPIGOT_BUILD_DIR:?fresh output path}"
javac="$JAVA_HOME/bin/javac"; java="$JAVA_HOME/bin/java"; jar="$JAVA_HOME/bin/jar"
"$javac" -version 2>&1 | grep -Eq '^javac 25([.]|$)'
[[ "$(sha256sum "$SPIGOT_JAR" | cut -d' ' -f1)" == bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5 ]]
out="$SPIGOT_BUILD_DIR"; if [[ -e "$out" ]]; then echo "Output exists"; exit 78; fi
mkdir -p "$out"/{external,main,test,probe}
python3 - "$SPIGOT_JAR" "$out/external" <<'PY'
import pathlib, sys, zipfile, shutil
src, dest = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
with zipfile.ZipFile(src) as z:
    names = [n for n in z.namelist() if n.endswith(".jar") and (n.startswith("META-INF/versions/") or n.startswith("META-INF/libraries/"))]
    assert len([n for n in names if n.startswith("META-INF/versions/")]) == 1
    for name in names:
        target = dest / pathlib.PurePosixPath(name).name
        if target.exists(): raise RuntimeError("Duplicate nested dependency name")
        with z.open(name) as f, target.open("xb") as out: shutil.copyfileobj(f,out)
PY
cp="$out/external/*"
mapfile -t core < <(find core/src/main/java -name '*.java' | LC_ALL=C sort)
mapfile -t main < <(find spigot/src/main/java -name '*.java' | LC_ALL=C sort)
mapfile -t tests < <(find spigot/src/test/java -name '*.java' | LC_ALL=C sort)
mapfile -t probe < <(find spigot/src/test/probe/java -name '*.java' | LC_ALL=C sort)
# External compiled classfile annotations can be incomplete; all source lint warnings fatal.
"$javac" --release 25 -encoding UTF-8 -g:none -proc:none -Xlint:all,-classfile -Werror -cp "$cp" -d "$out/main" "${core[@]}" "${main[@]}"
"$javac" --release 25 -encoding UTF-8 -g:none -proc:none -Xlint:all,-classfile -Werror -cp "$out/main:$cp" -d "$out/test" "${tests[@]}"
"$javac" --release 25 -encoding UTF-8 -g:none -proc:none -Xlint:all,-classfile -Werror -cp "$cp" -d "$out/probe" "${probe[@]}"
cp spigot/src/main/resources/plugin.yml "$out/main/"
cp spigot/src/test/probe/resources/plugin.yml "$out/probe/"
mkdir -p "$out/main/META-INF" "$out/probe/META-INF"
cp LICENSES/GPL-3.0-or-later.txt "$out/main/META-INF/"
cp spigot/NOTICE.txt "$out/main/META-INF/NOTICE.txt"
cp LICENSES/GPL-3.0-or-later.txt "$out/probe/META-INF/"
"$jar" --create --date=2027-01-01T00:00:00Z --file "$out/hzlvps-spigot-admission.jar" -C "$out/main" .
"$jar" --create --date=2027-01-01T00:00:00Z --file "$out/hzlvps-fixture-observer.jar" -C "$out/probe" .
"$java" -cp "$out/main:$out/test:$cp" org.hzlvps.spigot.SpigotWireTest
sha256sum "$out/hzlvps-spigot-admission.jar" "$out/hzlvps-fixture-observer.jar"
