# 0009 C/D reproduction manifest

- Isolated local Linux execution; Eclipse Temurin OpenJDK 25.0.5.1+2-LTS, Python 3.12.16, cryptography 50.0.0. Original Spigot 26.4 (protocol 778); 4.4.1 and 4.4.2 stable Velocity builds in separate scratch roots; pinned HZL weekly file only for the owner-approved isolated test. The actual JAR and lock hashes are in each results record.
- No new own binary built: own Velocity and Spigot admission JARs are exact prior checkpoint artifacts 0004 and 0005, respectively. No third-party or user Spigot JAR redistributed, no real passwords or server data included.
- C source: `3a1a162fdbccac03b84fe07e768e976df0f891dd`. D source: `0167aac70c57c3406eecee4daadd52bdf1f08aa0`. Each source committed to main, remotely fetched and byte-compared before execution. Body of commands as run (local paths, not production endpoints). The final pipeline writes local diagnostic transcripts; raw server logs and temporary worlds/credentials remain excluded from GitHub.
- C uses default normal difficulty; D explicitly uses peaceful only when `--gameplay` is enabled and rejects dead open sockets as active, including separate native combat-kill observations. This is a narrowed controlled verification of auth, connection and commands, not a survival/combat or respawn test. Neither core nor admission plugin settings are changed.

### C (normal)

~~~sh
python3 -B work/verified0009/integration/live_hzl_auth.py --version 4.4.1 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.1-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-c41 2>&1 | tee work/results0009/game-c41.txt
python3 -B work/verified0009/integration/live_hzl_auth.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-c42 2>&1 | tee work/results0009/game-c42.txt
~~~

### D (peaceful)

~~~sh
(cd work/verified0009/integration && python3 -B -m unittest -v test_gameplay_liveness test_teleport_778 2>&1 | tee ../../results0009/unit-d.txt; exit ${PIPESTATUS[0]})
python3 -B work/verified0009/integration/live_hzl_auth.py --version 4.4.1 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.1-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-d41 2>&1 | tee work/results0009/game-d41.txt; exit ${PIPESTATUS[0]}
python3 -B work/verified0009/integration/live_hzl_auth.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-d42 2>&1 | tee work/results0009/game-d42.txt; exit ${PIPESTATUS[0]}
~~~

Use the immutable source commits for each run, not the latest mixed checkpoint. The two commands in each phase were executed concurrently in separate scratch roots with independently allocated loopback ports and keys.
