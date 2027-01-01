# 0008-B — upstream decoder diagnostics, 4.4.2

- Exact tested source `b86b94351fb49e9c047e3a26b5ac74ca0ed5f3bc` (all four Python modules read back and verified); isolated Java 25, previous SHA-256-pinned inputs, official HZL weekly, unchanged original Spigot, no ViaProxy. No new own binary produced.
- Command: `python3 -B work/verified0008/integration/live_hzl_auth.py --version 4.4.2 --diagnostics --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0008-b`
- Exit 1, reported 10 PASS / 1 FAIL. Raw case counts are preserved below. AUTH-005 failed. AUTH-009 recorded a PASS because a new configuration cycle and 9 genuine backend chunks reached the client following correct password, but the client also closed in that same pump and the legacy assertion did not check that closure before declaring success. **This is evidence of chunk delivery, not a successful stable-world test.** Both transfers closed unexpectedly; first registration transfer had no new-world chunks. AUTH-010 and AUTH-011 passed independently, as did password rejection and credential persistence. Both processes stopped cleanly.
- Upstream decoder reporting did not yield an explicit exception in the private proxy log. Backend play packets were emitted and at least nine native chunk packets were observed. No root cause proven. Further private capture of actual exceptions/connection-handler arguments is needed. Tighten world predicate to require an open connection and sustained observation after backend chunks.
- No raw logs, credentials, databases, worlds or third-party JARs published.

## Actual test output
```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
DIAGNOSTIC native network DEBUG enabled in private fixture only
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
CLIENT requires cryptography 50.0.0
PASS WIRE original Spigot status protocol 778
PASS WIRE Velocity status response
PASS WIRE HZL actual waiting listener reachable
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
PASS AUTH-001 actual unregistered client reaches waiting play
PASS AUTH-002 no credential or backend join before authentication
PASS AUTH-003 mismatched confirmation creates no account or backend join
PASS AUTH-010 backend native login matches active HZL identity after registration
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
FAIL AUTH-005 registration transferred to original Spigot and delivered world chunks
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:34,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:51:65,0:66:9,0:74:65,0:100:36,0:25:31,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:17:935,0:17:935,0:125:177,0:125:215,0:125:133,0:46:8,0:125:135,0:125:155,0:121:0,1:46:8,1:126:6,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:2,1:74:61,1:125:141,1:72:38,1:72:38,1:102:8,1:45:40,1:116:29,1:100:36,1:40:5,1:131:5,1:132:1,1:97:6,1:84:1,1:19:50,1:17:2037,1:89:25,1:125:58,1:125:68,1:33:140
CLIENT_TX_TRACE login:0:15,login:0:28,login:1:77,login:5:0,login:3:0,config:0:14,config:7:1,config:3:0,play:0:5,play:44:0,play:28:8,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:1,play:44:0
CLIENT_END closed=True state=play config_cycles=1 chunks=9 logins=2
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0
CLIENT_PLAY_TRACE 0:51:65,0:66:9,0:74:65,0:100:36,0:25:31,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:153,0:125:175,0:125:162,0:125:133,0:47:55866,0:47:55866,0:45:36,0:46:8,0:125:159
CLIENT_TX_TRACE login:0:15,login:0:28,login:1:77,login:5:0,login:3:0,config:0:14,config:7:1,config:3:0,play:0:5,play:44:0,play:28:8
CLIENT_END closed=False state=play config_cycles=0 chunks=9 logins=1
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
PASS AUTH-008 fresh reconnect requires login
PASS AUTH-009 correct password reaches original Spigot world
PASS AUTH-011 correct password resets fail counter and reaches native backend as bound identity
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:34,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:51:65,0:66:9,0:74:65,0:100:36,0:25:31,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:153,0:125:175,0:125:162,0:125:133,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:121:0,1:125:134,1:46:8,1:126:6,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:170,1:74:61,1:125:141,1:72:38,1:72:38,1:102:8,1:45:40,1:116:31,1:100:36,1:40:5,1:131:5,1:132:1,1:97:6,1:84:1,1:19:50,1:17:2037,1:89:25,1:134:291,1:102:8,1:135:42,1:107:9,1:106:6,1:125:58,1:125:68,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:9308,1:47:7259,1:47:7259,1:12:1,1:33:140
CLIENT_TX_TRACE login:0:15,login:0:28,login:1:77,login:5:0,login:3:0,config:0:14,config:7:1,config:3:0,play:0:5,play:44:0,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:1,play:44:0,play:11:4
CLIENT_END closed=True state=play config_cycles=1 chunks=18 logins=2
AUTH_RESULT passed=10 failed=1 blocked=0
STOP isolated process exit=0
STOP isolated process exit=0
```
