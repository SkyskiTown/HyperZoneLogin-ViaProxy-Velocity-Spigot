# C6F — native / Velocity 4.4.1: PASS

[Predeclared C6F scope and exact invocation](../CHECKPOINT-0012-C6F-NATIVE-MIXED.md).
Tested immutable main commit `3212595fe654a45ad8366c24c009be4a46e72d0e` (291/291 tree blob hashes verified, all three staged files read back exactly). Local protocol regression 141/141, public [run 53150708416](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53150708416) 141/141. Exact C6B experimental own Velocity JAR, original Spigot, official ViaProxy, official HZL, locked 47 HZL dependencies and prior own Spigot/ViaProxy JARs. Fresh isolated loopback; no JDI, no external accounts, no production.

Original selected assertions: **17/17**, failed=0, blocked=0. Runner exit=0; service exits (ViaProxy, Velocity, Spigot)=0,0,0. Native candidate additionally checks original wire/status and explicit encrypted-only client's legitimate refusal of the test-only cleartext ingress. The following is the sanitized actual runner evidence; original fixture-only counters retained. Not full-gate or full-family acceptance.

```text
C1_PHASE_REGRESSION scenario=native candidate=4.4.1
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
BOOT_STATUS_PENDING attempt=1 EOFError
BOOT_STATUS_PENDING attempt=2 EOFError
PASS BOOT native status ready attempt=3
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS WIRE original Spigot status protocol 778
PASS WIRE Velocity status response
PASS WIRE HZL actual waiting listener reachable
NATIVE_REGRESSION_STATUS 1.7.2 passed=True
NATIVE_REGRESSION_STATUS 1.7.10 passed=True
NATIVE_REGRESSION_STATUS 1.8.9 passed=True
NATIVE_REGRESSION_STATUS 1.9 passed=True
NATIVE_REGRESSION_STATUS 1.12.2 passed=True
NATIVE_REGRESSION_STATUS 1.13 passed=True
NATIVE_REGRESSION_STATUS 1.19.0 passed=True
NATIVE_REGRESSION_STATUS 1.20.6 passed=True
NATIVE_REGRESSION_STATUS 26.4 passed=True
NATIVE_REGRESSION_STATUS 26.4.1 passed=True
NATIVE_REGRESSION_ENCRYPTED_ONLY_REFUSES_CLEARTEXT passed=True
C1_NATIVE_PRECONDITION wire=True status=10/10 refused=True phase_quiet=True refusal_armed=1 no_backend_admission=True
PASS AUTH-001 actual unregistered client reaches waiting play
PASS AUTH-002 no credential or backend join before authentication
PASS AUTH-003 mismatched confirmation creates no account or backend join
PASS AUTH-010 backend native login matches active HZL identity after registration
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
PASS AUTH-005 registration transferred to original Spigot and delivered world chunks
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
PASS AUTH-008 fresh reconnect requires login
PASS AUTH-009 correct password reaches original Spigot world
PASS AUTH-011 correct password resets fail counter and reaches native backend as bound identity
PASS AUTH-012 primary world Bukkit help command and client response
PASS AUTH-013 distinct unregistered peer stays in waiting area while primary plays
PASS AUTH-014 distinct authenticated native peers coexist with matching UUIDs
GAMEPLAY concurrent_seconds=45.04 primary_keepalives=2 peer_keepalives=1 native_keepalive_received=3 primary_deaths=0 peer_deaths=0 native_deaths=0
PASS AUTH-015 both living clients remain in world for 45 seconds with native keepalives
PASS AUTH-016 both players receive actual Bukkit help responses after shared session
PASS AUTH-017 peer disconnect leaves primary playable
AUTH_RESULT passed=17 failed=0 blocked=0
C1_PHASE_RESULT pre_armed=1 armed=5 starts=3 held=1 released=[0, 1, 0] enabled=1 failed=0 exact=True
C1_BRIDGE_RESULT enabled=1 normalizations=[] rejected=0 exact=True
C1_PHASE_LIVE_RESULT prerequisites=True original=True phase=True bridge=True
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
```
