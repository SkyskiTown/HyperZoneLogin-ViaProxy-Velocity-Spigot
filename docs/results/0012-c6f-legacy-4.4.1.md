# C6F — legacy / Velocity 4.4.1: PASS

[Predeclared C6F scope and exact invocation](../CHECKPOINT-0012-C6F-NATIVE-MIXED.md).
Tested immutable main commit `3212595fe654a45ad8366c24c009be4a46e72d0e` (291/291 tree blob hashes verified, all three staged files read back exactly). Local protocol regression 141/141, public [run 53150708416](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53150708416) 141/141. Exact C6B experimental own Velocity JAR, original Spigot, official ViaProxy, official HZL, locked 47 HZL dependencies and prior own Spigot/ViaProxy JARs. Fresh isolated loopback; no JDI, no external accounts, no production.

Original selected assertions: **11/11**, failed=0, blocked=0. Runner exit=0; service exits (ViaProxy, Velocity, Spigot)=0,0,0. No new localized success receipt claim. The following is the sanitized actual runner evidence; original fixture-only counters retained. Not full-gate or full-family acceptance.

```text
C1_PHASE_REGRESSION scenario=legacy candidate=4.4.1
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
PASS BOOT native status ready attempt=2
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS LEG-001 native encrypted account registration establishes identity
PASS LEG-002 1.8.9 real translated waiting play and no backend admission
PASS LEG-003 1.8.9 wrong password rejected by actual HZL
PASS LEG-004 1.8.9 reconnect waits for authorization
PASS LEG-005 1.8.9 translated correct login, native join/chunks and same account/UUID
PASS LEG-006 1.8.9 real Bukkit command through ViaProxy
PASS LEG-007 1.9 distinct unregistered peer waits while 1.8.9 plays
PASS LEG-008 1.9 registration, native join/chunks, distinct identity
LEGACY_CONCURRENT seconds=45.05 primary_keepalives=2 peer_keepalives=1 primary_deaths=0 peer_deaths=0
PASS LEG-009 mixed 1.8.9 and 1.9 alive for 45 seconds with keepalives
PASS LEG-010 both old clients receive actual Bukkit help
PASS LEG-011 1.9 exits without breaking 1.8.9
LEGACY_RESULT passed=11 failed=0 blocked=0
C1_PHASE_RESULT pre_armed=0 armed=4 starts=3 held=1 released=[0, 1, 0] enabled=1 failed=0 exact=True
C1_BRIDGE_RESULT enabled=1 normalizations=[(47, 2), (107, 1)] rejected=0 exact=True
C1_PHASE_LIVE_RESULT prerequisites=True original=True phase=True bridge=True
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
```
