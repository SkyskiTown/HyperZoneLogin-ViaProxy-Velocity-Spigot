# 0006 run A — Original Spigot real socket test (PASS, scoped)

Test fixture immutable source `9fbe5c3eca76d62b2d079c286175199d7d6ec049`, revised fixture and docs were remote-read/hash-verified before test. Same unchanged 0005 backend/observer JARs from immutable results commit `f59a4dd94f0e9429ebf8a7c99cebd16005317d45`, local SHA-256 independently verified before launch. Exact user's read-only Spigot 26.4 SHA-256 bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5 verified before and after. Temurin Java 25.0.5.1+2; original server started in a fresh private loopback directory under the owner's isolated EULA approval. Command: `python3 spigot/src/test/fixtures/live_backend.py --spigot <original-pinned-jar> --java-home <java25> --build <verified-0005-build> --scratch <fresh-private-directory>`.

Exit 0, all 13 scoped cases passed including startup, ten negative connection/security tests, no rejected attempt reached native prelogin, positive native login-finished. Real TCP sockets and original server; trusted proxy behavior was independently simulated using synthetic forwarding/profile fields and fresh random test keys, not a real Velocity/HZL/real client. Native whitelist remained explicitly enabled/enforced; only the fictional identity was in this private fixture's whitelist. Passive native prelogin observer matched IP/UUID once, no mismatches; actual wire login-finished exact UUID, name and all fixture properties. No claim of game configuration completion/play/world entry or real HZL account registration/password auth, actual Velocity/Spigot chain, ViaProxy translation, all-client coverage, or production readiness. Preserve previous failure record and run evidence.

- PASS LIVE-000 original pinned Spigot started with guard and isolated loopback
- PASS LIVE-001 direct client with no trusted reply times out
- PASS LIVE-002 pre-hello login acknowledgement rejected
- PASS LIVE-003 forged forwarding signature
- PASS LIVE-004 wrong forwarding transaction
- PASS LIVE-005 signed wrong UUID
- PASS LIVE-006 signed wrong username
- PASS LIVE-007 malformed response flag
- PASS LIVE-008 signed metadata without admission proof rejected
- PASS LIVE-009 wrong admission MAC rejected
- PASS LIVE-010 proof replay across two physical sockets rejected
- PASS LIVE-011 rejected attempts never trigger native fixture prelogin
- PASS LIVE-012 synthetic signed identity reaches original native login finished; exact IP UUID and properties
- SPIGOT_LIVE passed=13 failed=0

Binaries unchanged since 0005, no new build in this fixture-only revision:
- [hzlvps-spigot-admission.jar](../../artifacts/spigot/0005/hzlvps-spigot-admission.jar) SHA-256 `5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9`.
- [hzlvps-fixture-observer.jar](../../artifacts/spigot/0005/hzlvps-fixture-observer.jar) SHA-256 `2f21170460cae2756daa2ebce6463999513f302b0f724b9daf9da9e6ec6bb1f7`.

Server process stopped (exit collected); no generated worlds, raw logs, data, secrets, or third-party binary published. Prior 0005 native whitelist refusal remains at [run B](0005-spigot-live-run-b.md). Next work: live official Velocity + HZL loading/registration/password and actual channel integration, then world/configuration, ViaProxy and all-client protocol tests; independent startup readiness guard and secure legacy transport remain required.
