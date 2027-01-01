# 0004 run A — Velocity 4.4.1 actual local build/API result

Immutable source `56f74936138d1ebcdd90a21b1e57e514b8addd16`, 26 text source/test/build/doc/license files remote-read and Git blob-verified before compilation. Java Temurin 25.0.5.1+2. Official Velocity 4.4.1 build 1 and HZL weekly 12d55c6a exact SHA checked in build script; see source checkpoint and script. Command: `JAVA_HOME=<java25> VELOCITY_JAR=<verified-4.4.1> HZL_JAR=<verified-weekly> VELOCITY_BUILD_DIR=<fresh-dir> bash scripts/test-velocity-admission.sh`.

Exit 0; all 15 synthetic configuration/event tests against actual Velocity JAR passed. Actual companion compiled against actual Velocity runtime and HZL types; this is NOT a live proxy/ HZL load/login, and no valid authenticated proof generated through an HZL runtime. No game server, other proxy or client started. All real connection, auth and legacy tests NOT RUN. Java source lint + Werror used as specified in script. JAR listing reviewed: only own classes, metadata and license texts. [Experimental JAR](../../artifacts/velocity/0004/velocity-4.4.1/hzlvps-admission.jar), 51912 bytes, SHA-256 `cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f`, Git blob `e02afe669dfc9aafd30918df3340f0f63284aa5c`. NOT fit for deployment.

- PASS VEL-001 pinned target config
- PASS VEL-002 target name mismatch
- PASS VEL-003 target address mismatch
- PASS VEL-004 target port mismatch
- PASS VEL-005 no hostnames or wildcard target
- PASS VEL-006 duplicate or unknown config field
- PASS VEL-007 absent/invalid key and invalid port
- PASS VEL-008 obvious forwarding key reuse rejected
- PASS VEL-009 recheck forwarding key after config load
- PASS VEL-010 config close erases access
- PASS VEL-011 admission event denied when disabled, even if pre-filled reply
- PASS VEL-012 unrelated channel left untouched
- PASS VEL-013 configured but no actual Velocity runtime cannot sign
- PASS VEL-014 malformed and oversized configuration
- PASS VEL-015 defensive configuration key copy
- VELOCITY_API passed=15 failed=0
