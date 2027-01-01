# Run 0007-H: real encrypted native client / Velocity 4.4.2

Test source 19ecde6591e9ef71f205fe4bfab6880d41b6de49; same exact code, isolated fresh fixture, versions/hashes below. Java 25.0.5.1+2, local cryptography 50.0.0. Execute integration/live_hzl_auth.py --version 4.4.2 --java-home <Java 25> --spigot <original pinned Spigot> --velocity <pinned Velocity> --hzl <pinned HZL> --own-velocity <0004 artifact> --own-spigot <0005 artifact> --cache <47 verified locked jars> --scratch <fresh private directory>. Passed actual startup, all three status/listener probes, encrypted LoginSuccess, and seven of nine real authentication cases. Mismatched confirmation and wrong password blocked; registration persisted nonplaintext credential and bound profile. Private backend logs show two native player login/join events following registration and correct password, immediately disconnected. Both complete world/chunk cases FAIL as 4.4.1. No demonstrated gameplay or ViaProxy path. Both processes shut down cleanly. No new JAR produced; existing own JARs verified against remote; no private logs, third-party JARs, or account data published. Next diagnostic source adds private native network exception logging, redacted packet metadata, and explicit backend identity/correct-password reset cases without altering upstream software or authentication enforcement.

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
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
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
FAIL AUTH-005 registration transferred to original Spigot and delivered world chunks
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:34,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
PASS AUTH-008 fresh reconnect requires login
FAIL AUTH-009 correct password reaches original Spigot world
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:34,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
AUTH_RESULT passed=7 failed=2 blocked=0
STOP isolated process exit=0
STOP isolated process exit=0
```
