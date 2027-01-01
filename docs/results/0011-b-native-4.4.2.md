# 0011-B — actual native and status regression, Velocity 4.4.2

Source `b470d4cc8dbe085dc65a18455373936efa591dd0`; exact own JAR SHA-256 `844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0` [artifact](../../artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar) verified remotely before running. Java Temurin 25.0.5.1+2, Python 3.12.16; all locked inputs verified. Actual command:

```sh
python3 -B work/source/integration/live_viaproxy_bridge.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/inputs/hzlvps-admission.jar --own-spigot work/inputs/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/recovered/hzlvps-legacy-compatibility.jar --bridge-sha 844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0 --scenario native --allow-isolated-cleartext-synthetic --scratch work/live0011-b-native-4.4.2
```

Exit 0. 3/3 wire checks, 10/10 actual status probes, encrypted-only synthetic fixture rejects cleartext before commands, **17/17 native authentication/gameplay assertions, 0 failed, 0 blocked**, actual simultaneous native peers alive with keepalives for 45 seconds and independent cleanup. Bridge enabled but 0 normalization markers for both legacy protocols, as required for the native route. All three isolated JVMs stop cleanly. Status-only probes are not login coverage. Native protocol 778 uses the explicitly authorized synthetic-only loopback frontend in this run; no production secure ingress, graphical client, original remote address, full gameplay/survival or 779 login claim. Sanitized harness results only:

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
BOOT_STATUS_PENDING attempt=1 EOFError
BOOT_STATUS_PENDING attempt=2 EOFError
BOOT_STATUS_PENDING attempt=3 EOFError
BOOT_STATUS_PENDING attempt=4 EOFError
PASS BOOT native status ready attempt=5
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0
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
CLIENT_WIRE_TRACE login:3:2,login:2:46
CLIENT_PLAY_TRACE 
CLIENT_TX_TRACE login:0:15,login:0:28
CLIENT_END closed=False state=login config_cycles=0 chunks=0 logins=0 fixture=FixtureUser keepalives=0 death_packets=0
NATIVE_REGRESSION_ENCRYPTED_ONLY_REFUSES_CLEARTEXT passed=True
PASS CLIENT isolated-viaproxy-cleartext LoginSuccess decoded (loopback only)
PASS AUTH-001 actual unregistered client reaches waiting play
PASS AUTH-002 no credential or backend join before authentication
PASS AUTH-003 mismatched confirmation creates no account or backend join
PASS AUTH-010 backend native login matches active HZL identity after registration
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
PASS AUTH-005 registration transferred to original Spigot and delivered world chunks
CLIENT_WIRE_TRACE login:3:2,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:63,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:25:91,0:51:65,0:66:9,0:74:65,0:100:36,0:25:60,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:177,0:125:215,0:125:133,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:46:8,0:125:135,0:125:155,0:121:0,1:46:8,1:126:6,1:25:91,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:2,1:74:61,1:125:141,1:72:38,1:72:38,1:102:8,1:45:40,1:116:31,1:100:36,1:40:5,1:131:5,1:132:1,1:97:2,1:84:1,1:19:50,1:17:2037,1:89:25,1:125:58,1:125:68,1:116:9,1:76:170,1:134:291,1:102:8,1:135:32,1:107:9,1:106:6,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:135:12,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:116:9,1:116:9,1:116:9,1:116:9
CLIENT_TX_TRACE login:0:15,login:0:28,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:33,play:44:0,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4
CLIENT_END closed=False state=play config_cycles=1 chunks=58 logins=2 fixture=FixtureUser keepalives=3 death_packets=0
PASS CLIENT isolated-viaproxy-cleartext LoginSuccess decoded (loopback only)
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
CLIENT_WIRE_TRACE login:3:2,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0
CLIENT_PLAY_TRACE 0:25:91,0:51:65,0:66:9,0:74:65,0:100:36,0:25:60,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:153,0:125:175,0:125:162,0:125:133,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:125:159,0:46:8
CLIENT_TX_TRACE login:0:15,login:0:28,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8,play:28:8
CLIENT_END closed=False state=play config_cycles=0 chunks=9 logins=1 fixture=FixtureUser keepalives=2 death_packets=0
PASS CLIENT isolated-viaproxy-cleartext LoginSuccess decoded (loopback only)
PASS AUTH-008 fresh reconnect requires login
PASS AUTH-009 correct password reaches original Spigot world
PASS AUTH-011 correct password resets fail counter and reaches native backend as bound identity
PASS AUTH-012 primary world Bukkit help command and client response
PASS CLIENT isolated-viaproxy-cleartext LoginSuccess decoded (loopback only)
PASS AUTH-013 distinct unregistered peer stays in waiting area while primary plays
PASS AUTH-014 distinct authenticated native peers coexist with matching UUIDs
GAMEPLAY concurrent_seconds=45.11 primary_keepalives=2 peer_keepalives=1 native_keepalive_received=3 primary_deaths=0 peer_deaths=0 native_deaths=0
PASS AUTH-015 both living clients remain in world for 45 seconds with native keepalives
PASS AUTH-016 both players receive actual Bukkit help responses after shared session
CLIENT_WIRE_TRACE login:3:2,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:63,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:25:91,0:51:65,0:66:9,0:74:65,0:100:36,0:25:60,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:17:935,0:17:935,0:125:177,0:125:215,0:125:133,0:125:155,0:121:0,1:46:8,1:126:6,1:25:91,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:2,1:74:61,1:125:141,1:72:38,1:72:38,1:72:38,1:102:8,1:45:40,1:116:31,1:100:36,1:40:5,1:131:5,1:132:1,1:97:6,1:142:45,1:84:1,1:19:50,1:17:2037,1:125:58,1:125:68,1:89:25,1:76:170,1:134:291,1:102:8,1:135:32,1:107:9,1:106:6,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:9308,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:0:0,1:1:48,1:102:8,1:135:42,1:0:0,1:135:12,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:9308,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:116:9,1:55:10,1:116:9,1:116:9,1:116:9,1:55:10,1:116:9,1:116:9,1:116:9,1:55:10,1:116:9,1:0:0,1:1:47,1:102:8,1:135:12,1:0:0,1:0:0,1:1:47,1:102:11,1:135:12
CLIENT_TX_TRACE login:0:15,login:0:28,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:33,play:44:0,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:28:8,play:28:8
CLIENT_END closed=False state=play config_cycles=1 chunks=58 logins=2 fixture=FixturePeer keepalives=4 death_packets=0
PASS AUTH-017 peer disconnect leaves primary playable
CLIENT_WIRE_TRACE login:3:2,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:63,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:25:91,0:51:65,0:66:9,0:74:65,0:100:36,0:25:60,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:153,0:125:175,0:125:162,0:125:133,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:121:0,1:125:134,1:46:8,1:126:6,1:25:91,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:170,1:74:61,1:125:141,1:72:38,1:72:38,1:102:8,1:45:40,1:116:31,1:100:36,1:40:5,1:131:5,1:132:1,1:97:2,1:84:1,1:19:50,1:17:2037,1:125:58,1:89:25,1:125:68,1:134:291,1:102:8,1:135:42,1:107:9,1:106:6,1:13:0,1:47:9308,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:116:9,1:116:9,1:116:9,1:72:19,1:116:9,1:125:340,1:125:148,1:125:230,1:125:231,1:125:237,1:125:226,1:125:231,1:125:243,1:125:232,1:125:251,1:116:9,1:125:141,1:72:38,1:0:0,1:1:48,1:102:8,1:135:12,1:0:0,1:55:8,1:102:8,1:135:32,1:142:49,1:36:42
CLIENT_TX_TRACE login:0:15,login:0:28,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:33,play:44:0,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:28:8,play:28:8
CLIENT_END closed=False state=play config_cycles=1 chunks=58 logins=2 fixture=FixtureUser keepalives=4 death_packets=0
AUTH_RESULT passed=17 failed=0 blocked=0
BRIDGE_EVIDENCE enabled=True protocol47=0 protocol107=0
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
EXIT=0
```
