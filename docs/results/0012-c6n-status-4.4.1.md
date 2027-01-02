# C6N 1.6.4 STATUS only — 4.4.1 — PASS

Exact predeclared [live procedure](../CHECKPOINT-0012-C6N-STATUS164-LIVE.md) source `cdb7a7be1c7f3c64e142875ec9d1ac2839fc492a`, exact own experimental C6N JAR `d25d83993ccfcb68636f0c611d731735751678c8949da09ad7c5196fbc0c338e`. Exact C6J/0005 and original five inputs and HZL dependencies. Local/public Python 164/164, actual public CI 53247449472 job 164896707406. Four distinct services (original backend, Velocity, feature-disabled ViaProxy, enabled ViaProxy). Case-level observations only, no raw traffic/logs/credentials. No gameplay/old LOGIN success claim.

```text
C6N_STATUS_LIVE candidate=4.4.1
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=f990e5255683901a281577c54d5c4edd1ea3806c544c3074194f8486a3d5b58a
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
PASS BOOT native status ready attempt=2
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=d25d83993ccfcb68636f0c611d731735751678c8949da09ad7c5196fbc0c338e
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
STOP ViaProxy isolated process exit=0
PASS C6N-S01 feature disabled, modern status normal and no old response or adapter marker
PASS C6N-S02 direct original Velocity native status fields
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=d25d83993ccfcb68636f0c611d731735751678c8949da09ad7c5196fbc0c338e
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS C6N-S03 modern ViaProxy via native and protocol-5 status/pong unchanged
PASS C6N-S04 old 1.6.4 exact extended status matches actual direct native fields and closes
PASS C6N-S05 fragmented old 1.6.4 status matches actual fields and closes
PASS C6N-S06 wrong host rejected without response
PASS C6N-S07 wrong port rejected without response
PASS C6N-S08 wrong old version rejected without response
PASS C6N-S09 wrong declared length rejected without response
PASS C6N-S10 wrong channel rejected without response
PASS C6N-S11 old LOGIN refused before any reply/admission
PASS C6N-S12 coalesced trailing byte refused
PASS C6N-S13 incomplete old request times out closed without response
PASS C6N-S14 modern native status/pong still exact after negative cases
C6J_KEY_RESULT enabled=1 sent=0 confirmed=0 rejected=0 exact=True
PASS C6N-S15 no auth/account/world admission, phase transition, keybinding or UUID normalization
STOP isolated process exit=0
STOP isolated process exit=0
PASS C6N-S16 actual original backend stopped, old status request receives no fake response
C6N_STATUS_MARKERS requested=1 translated=3 origin=2 written=2 write_failed=0 rejected=9 reasons={"deadline": 1, "login-unsupported": 1, "malformed": 5, "scope-or-trailing": 1, "unproven-response": 1}
PASS C6N-S17 exact real backend-origin and old response/rejection markers
STOP ViaProxy isolated process exit=0
C6N_STATUS_RESULT passed=17 failed=0 blocked=0
C6N_RUN_EXIT=0
```
