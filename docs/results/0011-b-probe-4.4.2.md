# 0011-B — actual UUID correction wire verification, Velocity 4.4.2

Source `b470d4cc8dbe085dc65a18455373936efa591dd0`, immutable source/fixtures byte-verified; exact own GPL JAR SHA-256 `844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0` at [artifact](../../artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar), archived and read back before running. Java Temurin 25.0.5.1+2, Python 3.12.16, locked inputs all verified by harness. Actual command:

```sh
python3 -B work/source/integration/live_viaproxy_bridge.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/inputs/hzlvps-admission.jar --own-spigot work/inputs/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/recovered/hzlvps-legacy-compatibility.jar --bridge-sha 844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0 --scenario probe --allow-isolated-cleartext-synthetic --scratch work/live0011-b-probe-4.4.2
```

Exit 0. Both formerly failing protocols 47 (1.8.9) and 107 (1.9) now send the existing canonical offline UUID on the translated TCP connection, Velocity requests the offline exchange, and each reaches the HZL waiting play stage. Native 778 unchanged. Bridge marker exactly once per legacy connection, no native rewrite. No passwords submitted; does not yet prove HZL authentication, Spigot admission, gameplay, secure production ingress or additional protocols. Only isolated synthetic loopback cleartext. Sanitized harness output (not private raw process logs):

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
PASS BOOT native status ready attempt=1
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS CLIENT isolated-viaproxy-cleartext LoginSuccess decoded (loopback only)
CLIENT_WIRE_TRACE login:3:2,login:2:46,config:15:21,config:7:1026,config:7:46,config:7:186,config:7:4154,config:7:4268,config:7:1015,config:7:3896,config:7:46641,config:7:1520,config:7:1486,config:7:197,config:7:440,config:7:938,config:7:150,config:7:473,config:7:218,config:7:149,config:7:86,config:7:238,config:7:530,config:7:149,config:7:749,config:7:353,config:7:112,config:7:2046,config:7:31704,config:7:835,config:7:1538,config:7:3040,config:7:35325,config:7:14671,config:7:219,config:7:93,config:14:597,config:3:0
CLIENT_PLAY_TRACE 0:25:91,0:51:65,0:66:9,0:74:65,0:100:36,0:25:60,0:40:5,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:47:55866,0:45:36,0:46:8,0:17:935,0:17:935,0:125:177,0:125:215,0:125:133
CLIENT_TX_TRACE login:0:15,login:0:28,login:3:0,config:0:14,config:7:1,config:3:0,play:0:37,play:44:0,play:28:8
CLIENT_END closed=False state=play config_cycles=0 chunks=9 logins=1 fixture=FixtureUser keepalives=1 death_packets=0
OBSERVE protocol=778 uuid_type=canonical auth_request=offline waiting_play=True
PASS LEGACY_LOGIN_PROFILE protocol=47 synthetic=FixtureUser
LEGACY_END protocol=47 name=FixtureUser state=play closed=False logins=1 chunks=9 respawns=0 keepalives=2 deaths=0
LEGACY_RX_IDS login:3,login:2,play:63,play:1,play:57,play:8,play:18,play:5,play:63,play:5,play:33,play:33,play:33,play:55,play:28,play:33,play:33,play:33,play:33,play:33,play:33,play:68,play:0,play:2,play:2,play:2,play:0
OBSERVE protocol=47 uuid_type=canonical auth_request=offline waiting_play=True
PASS LEGACY_LOGIN_PROFILE protocol=107 synthetic=FixtureUser
LEGACY_END protocol=107 name=FixtureUser state=play closed=False logins=1 chunks=9 respawns=0 keepalives=1 deaths=0
LEGACY_RX_IDS login:3,login:2,play:24,play:35,play:43,play:46,play:59,play:67,play:24,play:67,play:7,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:32,play:53,play:31,play:15,play:15,play:15
OBSERVE protocol=107 uuid_type=canonical auth_request=offline waiting_play=True
BRIDGE_WIRE_RESULT exact_canonical_offline=True
BRIDGE_EVIDENCE enabled=True protocol47=1 protocol107=1
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
EXIT=0
```
