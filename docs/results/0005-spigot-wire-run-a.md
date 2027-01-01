# 0005 run A — Original Spigot 26.4 actual compile/native wire tests

Immutable source `ff518e0fa453227cb535df0ad71fb288aa28b3ff`. All 33 required source/test/build/doc/license files read from that remote commit and Git blob verified before compilation. Exact original Spigot SHA-256 bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5; nested external runtime/API/dependency jars extracted locally only. Java Temurin 25.0.5.1+2. Command: `JAVA_HOME=<java25> SPIGOT_JAR=<pinned-original> SPIGOT_BUILD_DIR=<fresh-dir> bash scripts/test-spigot-admission.sh`.

Exit 0. Twelve native codec/raw packet checks passed. Actual original Spigot and both own components compiled, native packet codecs executed. This run does NOT start a server or demonstrate auth, TCP isolation, actual HZL, ViaProxy, world entry or any client compatibility. A separate guarded real socket fixture run follows using the persisted artifact. JAR contents reviewed, only our classes plus plugin metadata/licenses; no upstream classes/JARs included. Observer is test-only and must never be deployed.

- [hzlvps-spigot-admission.jar](../../artifacts/spigot/0005/hzlvps-spigot-admission.jar): 55777 bytes, SHA-256 `5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9`, Git blob `696dd85f95e122c68c4c7d36683ca9c3e6e04bb8`.
- [hzlvps-fixture-observer.jar](../../artifacts/spigot/0005/hzlvps-fixture-observer.jar): 14517 bytes, SHA-256 `2f21170460cae2756daa2ebce6463999513f302b0f724b9daf9da9e6ec6bb1f7`, Git blob `2187b2603ccfd3150098c44d5a03bd6a814a71fa`.

- PASS SPW-001 actual native hello packet ID
- PASS SPW-002 actual native declined query packet ID and wire
- PASS SPW-003 actual native outgoing query codec writes exact data
- PASS SPW-004 preserve accepted raw payload and reader index
- PASS SPW-005 reject invalid flag
- PASS SPW-006 decline cannot contain payload
- PASS SPW-007 reject wrong ID
- PASS SPW-008 reject noncanonical packet ID
- PASS SPW-009 reject noncanonical transaction ID
- PASS SPW-010 reject overflow and negative transaction
- PASS SPW-011 reject all truncated header prefixes
- PASS SPW-012 reject oversized raw payload
- SPIGOT_WIRE passed=12 failed=0
