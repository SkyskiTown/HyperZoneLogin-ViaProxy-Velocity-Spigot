# 0005 run B — isolated original Spigot live backend socket test (FAIL)

Run used immutable source `ff518e0fa453227cb535df0ad71fb288aa28b3ff`; live fixture script hash verified from remote source; both previously saved and read-back own binaries from commit `f59a4dd94f0e9429ebf8a7c99cebd16005317d45` independently SHA-checked immediately before launch. Test command: `python3 spigot/src/test/fixtures/live_backend.py --spigot <pinned-user-original> --java-home <verified-Java25> --build <verified-run-a> --scratch <fresh-private-directory>`. Exact original user Spigot 26.4, Java 25; private loopback only; artificial identity and per-run random keys. User-approved isolated EULA. No public server or actual HZL/ViaProxy client session.

Exit 1. 12/13 checks passed; positive native login-finished failed. All 10 negative connection/security cases rejected and the passive native prelogin observer confirmed no rejected attempt reached native prelogin. The valid synthetic proof **did** reach original native prelogin, with exact expected IP and UUID (observer MATCH once); native Spigot then refused the user because the test fixture whitelist did not include it. Native whitelist remains effective, as intended. Do not count the positive login-finished or property test as passed. The failure is a test fixture configuration issue, not yet proof that the next positive attempt will finish. Next revision must explicitly pre-authorize only the fictional test identity within a new isolated whitelist; never change the original server's whitelist. Record separately and re-run all tests.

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
- FAIL LIVE-012 synthetic signed identity reaches original native login finished; exact IP UUID and properties: AssertionError: native login finished missing
- SPIGOT_LIVE passed=12 failed=1

No new JAR built in this run; exact prior binaries preserved:
- [hzlvps-spigot-admission.jar](../../artifacts/spigot/0005/hzlvps-spigot-admission.jar), SHA-256 `5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9`.
- [hzlvps-fixture-observer.jar](../../artifacts/spigot/0005/hzlvps-fixture-observer.jar), SHA-256 `2f21170460cae2756daa2ebce6463999513f302b0f724b9daf9da9e6ec6bb1f7`.

Server stopped (process exit collected), no raw log, world, generated config or run secrets published. Local sanitized diagnostic categories: startup and guard installed; observer matched once; native whitelist denied the fixture; guard shutdown observed. No actual game configuration/play/world entry, HZL account auth or protocol coverage proved.
