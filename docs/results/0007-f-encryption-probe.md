# Run 0007-F: actual 4.4.1 login diagnostic

Test source e087d1b4df3a36be4f470f8975765e8debb2574f. Six pinned input checks, four actual startup and all three real status/listener probes passed this time. Prior direct Spigot status EOF is intermittent, not yet resolved. Packet trace (state, ID, length only) identifies actual clientbound login key-exchange request ID 1, 61-byte payload. The prior client fixture could not handle this packet, so it stopped before authentication. AUTH-001–009 explicitly BLOCKED; both processes shut down cleanly. Official HZL source for the exact pinned commit confirms offline clients on 1.20.5+ negotiate encryption, and 26.4 uses X25519/HKDF with ApplyOptions acknowledgement; the test fixture must implement this, not disable transport security. Next revision uses existing local cryptography 50.0.0 and an independently authored client-side protocol implementation (X25519/HKDF/HMAC/AES-CFB8), no real external account, no upstream software modifications, no production or public listener. Anonymous encrypted transport does not establish authenticated server identity.

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
PASS WIRE original Spigot status protocol 778
PASS WIRE Velocity status response
PASS WIRE HZL actual waiting listener reachable
CLIENT_WIRE_TRACE login:1:61
FAIL AUTH registration flow FixtureError unexpected encryption challenge
BLOCKED AUTH-001 incomplete flow; see preceding results
BLOCKED AUTH-002 incomplete flow; see preceding results
BLOCKED AUTH-003 incomplete flow; see preceding results
BLOCKED AUTH-004 incomplete flow; see preceding results
BLOCKED AUTH-005 incomplete flow; see preceding results
BLOCKED AUTH-006 registration prerequisite
BLOCKED AUTH-007 registration prerequisite
BLOCKED AUTH-008 registration prerequisite
BLOCKED AUTH-009 registration prerequisite
AUTH_RESULT passed=0 failed=1 blocked=9
STOP isolated process exit=0
STOP isolated process exit=0
```
