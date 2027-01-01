# 0012-C1 — pre-test authenticated regression on the new bridge artifact

**Pre-test checkpoint; no new result claimed.** Resume 0012-B actual corrected wire report at `b290541ac5430de3d0f8e8c262b794f0d9e1180e`. No source of the adapter, original fixture or dependency changes. The 0012-B 0.0.2-experimental own JAR at `artifacts/viaproxy/0012-B/hzlvps-legacy-compatibility.jar` (21,320 bytes; SHA-256 `4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa`, Git blob `f3ca3f0eeefbe0de72222d542152f078767aee77`) was reproduced byte-for-byte in the previous stage. Recover/read back this exact artifact from immutable GitHub, compare local bytes and all relevant immutable source/test/config/license/dependency blobs before any new test, verify original Spigot, Java 25 and all pinned inputs and 47 runtime libs. No new build, upstream changes, public connections, account sets, production credentials, safety-setting changes, or deployment.

## Exact actual run definition (planned)

Reuse existing committed `integration/live_viaproxy_bridge.py` unchanged. Four separate disposable, isolated loopback stacks; both Velocity candidates and both original authenticated scenarios. Explicit `--diagnostics --gameplay` and synthetic-only cleartext frontend for this test; generated random fixture passwords, no real account or public ingress, keep logs/database private. Password checking and backend admission remain HZL-authoritative. Compare with historical 0011-B results; retain original evidence and record each failure/blocked case.

```sh
python3 -B tested-0012-c1/integration/live_viaproxy_bridge.py --version 4.4.1 --diagnostics --gameplay \\
 --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.1-1.jar \\
 --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/inputs/hzlvps-admission.jar \\
 --own-spigot work/inputs/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 \\
 --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/build-0012-b/hzlvps-legacy-compatibility.jar \\
 --bridge-sha 4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa \\
 --scenario legacy --allow-isolated-cleartext-synthetic --scratch work/live0012-c1-4.4.1-legacy
```

Repeat by replacing candidate, binary, scenario (`legacy` / `native`) and unique scratch together: 4.4.1 legacy, 4.4.2 legacy, 4.4.1 native, 4.4.2 native. Each tests the same exact artifact; independent stack for each run, no shared world/database, no guard policy adjustments. The legacy scenario expects original 11 actual assertions including 47/107 authentication, actual backend join/world chunks, help, incorrect password, continuity, 45-second mixed concurrency and cleanup. Native expects original 17 actual assertions, 3 wire prerequisites, 10 status/pong tests, encrypted-only client refusing unsupported cleartext before command, no actual 47/107 normalization on native route; 45-second native concurrency. Status and wire prerequisites are not gameplay. Capture plugin markers including any unexpected targeted new-protocol normalization in sanitized counts; cases using no such login must not trigger them. Record actual command, immutable source, inputs, actual output, process exit and cases not run. Source verified before tests, archive result in main with readback before a new fixture revision.

0012-C2 will separately review and implement the first additional 340 authenticated protocol fixture. 1.13/1.7.10/1.19/1.20.6/26.4.1, all other families, complete authentication/gameplay, secure ingress, original-address proof, pre-Netty adapter, and long-duration lifecycle are not claimed by C1.
