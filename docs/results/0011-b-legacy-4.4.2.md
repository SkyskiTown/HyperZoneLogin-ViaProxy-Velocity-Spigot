# 0011-B — actual legacy auth/world/concurrency, Velocity 4.4.2

Source `b470d4cc8dbe085dc65a18455373936efa591dd0`, exact own JAR `844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0` [artifact](../../artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar) archived and byte-verified before running. Java Temurin 25.0.5.1+2, Python 3.12.16, official pinned and original input artifacts verified by the harness. Actual command:

```sh
python3 -B work/source/integration/live_viaproxy_bridge.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/inputs/hzlvps-admission.jar --own-spigot work/inputs/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/recovered/hzlvps-legacy-compatibility.jar --bridge-sha 844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0 --scenario legacy --allow-isolated-cleartext-synthetic --scratch work/live0011-b-legacy-4.4.2
```

Exit 0, **11/11 pass, 0 failed, 0 blocked.** Native encrypted direct fixture registers the synthetic account; translated protocol 47 checks unauthenticated isolation, incorrect password, reconnect, authentic correct login, same identity and actual world/chunks, and Bukkit command. Protocol 107 distinct synthetic account waits then registers, joins, receives chunks, retains distinct UUID; both are alive with keepalives for 45 seconds, receive help, and peer cleanup leaves primary functional. Bridge markers 47 twice, 107 once. All three isolated JVMs stop cleanly. These are real protocol fixtures, not installed graphical client builds, and use an explicit isolated synthetic cleartext ViaProxy frontend; no secure public ingress, original address, survival/respawn, external identity, complete family or production claim. Sanitized harness output follows, not private raw logs/data:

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
PASS BOOT native status ready attempt=2
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
CLIENT encrypted options acknowledged; awaiting encrypted LoginSuccess
PASS CLIENT encrypted LoginSuccess decoded (loopback only)
CLIENT_WIRE_TRACE login:1:61,login:6:1,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0,config:1:34,config:13:19,config:15:21,config:7:21632,config:7:1538,config:7:2046,config:7:1486,config:7:2997,config:7:5008,config:7:388,config:7:1525,config:7:220,config:7:1354,config:7:1899,config:7:402,config:7:429,config:7:440,config:7:935,config:7:204,config:7:10730,config:7:14671,config:7:3746,config:7:5764,config:7:4945,config:7:31704,config:7:3896,config:7:1402,config:7:93,config:7:219,config:7:835,config:7:67,config:7:4154,config:7:1520,config:7:46641,config:7:2556,config:7:35325,config:7:3040,config:14:60905,config:3:0
CLIENT_PLAY_TRACE 0:51:65,0:66:9,0:74:65,0:100:36,0:25:31,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:17:935,0:17:935,0:125:177,0:125:215,0:125:133,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:125:155,0:121:0,1:46:8,1:126:6,1:51:104,1:15:1,1:11:2,1:66:9,1:108:1,1:137:4038,1:35:5,1:78:8,1:76:2,1:74:61,1:125:141,1:72:38,1:72:38,1:102:8,1:45:40,1:116:31,1:100:36,1:40:5,1:131:5,1:132:1,1:97:6,1:84:1,1:19:50,1:17:2037,1:125:58,1:125:68,1:89:25,1:76:170,1:134:291,1:102:8,1:135:32,1:107:9,1:106:6,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:9308,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:135:12,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:116:9,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:13:0,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:47:7259,1:12:1,1:116:9,1:116:9,1:116:9,1:116:9
CLIENT_TX_TRACE login:0:15,login:0:28,login:1:77,login:5:0,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8,play:16:0,config:0:14,config:7:1,config:3:0,play:28:8,play:0:33,play:44:0,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4,play:11:4
CLIENT_END closed=False state=play config_cycles=1 chunks=58 logins=2 fixture=FixtureUser keepalives=2 death_packets=0
PASS LEG-001 native encrypted account registration establishes identity
PASS LEGACY_LOGIN_PROFILE protocol=47 synthetic=FixtureUser
PASS LEG-002 1.8.9 real translated waiting play and no backend admission
PASS LEG-003 1.8.9 wrong password rejected by actual HZL
LEGACY_END protocol=47 name=FixtureUser state=play closed=False logins=1 chunks=9 respawns=0 keepalives=1 deaths=0
LEGACY_RX_IDS login:3,login:2,play:63,play:1,play:57,play:8,play:18,play:5,play:63,play:5,play:33,play:33,play:33,play:55,play:28,play:33,play:33,play:2,play:2,play:2,play:2,play:33,play:33,play:33,play:33,play:68,play:0,play:2
PASS LEGACY_LOGIN_PROFILE protocol=47 synthetic=FixtureUser
PASS LEG-004 1.8.9 reconnect waits for authorization
PASS LEG-005 1.8.9 translated correct login, native join/chunks and same account/UUID
PASS LEG-006 1.8.9 real Bukkit command through ViaProxy
PASS LEGACY_LOGIN_PROFILE protocol=107 synthetic=FixturePeer
PASS LEG-007 1.9 distinct unregistered peer waits while 1.8.9 plays
PASS LEG-008 1.9 registration, native join/chunks, distinct identity
LEGACY_CONCURRENT seconds=45.05 primary_keepalives=2 peer_keepalives=1 primary_deaths=0 peer_deaths=0
PASS LEG-009 mixed 1.8.9 and 1.9 alive for 45 seconds with keepalives
PASS LEG-010 both old clients receive actual Bukkit help
LEGACY_END protocol=107 name=FixturePeer state=play closed=False logins=2 chunks=58 respawns=0 keepalives=4 deaths=0
LEGACY_RX_IDS login:3,login:2,play:24,play:35,play:43,play:46,play:59,play:67,play:24,play:67,play:32,play:32,play:32,play:15,play:15,play:15,play:32,play:32,play:32,play:32,play:32,play:32,play:53,play:31,play:7,play:15,play:31,play:72,play:24,play:35,play:24,play:69,play:7,play:13,play:43,play:55,play:27,play:46,play:59,play:15,play:45,play:45,play:45,play:57,play:53,play:68,play:67,play:67,play:22,play:20,play:15,play:15,play:57,play:75,play:62,play:61,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:75,play:5,play:52,play:57,play:75,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32
PASS LEG-011 1.9 exits without breaking 1.8.9
LEGACY_END protocol=47 name=FixtureUser state=play closed=False logins=2 chunks=58 respawns=0 keepalives=4 deaths=0
LEGACY_RX_IDS login:3,login:2,play:63,play:1,play:57,play:8,play:18,play:5,play:63,play:5,play:33,play:33,play:33,play:2,play:2,play:2,play:2,play:55,play:28,play:33,play:33,play:33,play:33,play:33,play:33,play:68,play:0,play:2,play:0,play:71,play:63,play:1,play:63,play:69,play:55,play:28,play:65,play:57,play:9,play:8,play:18,play:2,play:56,play:56,play:28,play:68,play:3,play:5,play:5,play:47,play:48,play:2,play:2,play:3,play:28,play:32,play:6,play:31,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33,play:33
LEGACY_RESULT passed=11 failed=0 blocked=0
BRIDGE_EVIDENCE enabled=True protocol47=2 protocol107=1
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
EXIT=0
```
