# 0012-C6 independent repeat — Velocity 4.4.2

Same exact source `4c6cc409458500b2ba0a1f6633c5ae0c12ec9015` and verified inputs, fresh isolated stack, sequential test. Runner exit 0, all component exit 0. All 12 cases reached and passed including initial and subsequent admission. Actual state/configuration and gameplay evidence in fixture transcript. This successful repeat does not supersede the original 0/12 first attempt; intermittent initial configuration stall remains unresolved. No core or adapter changes.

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
PASS INPUT own ViaProxy SHA256=4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-001 actual unregistered waiting and no backend admission
PASS C766-002 mismatched confirmation creates no account or join
PASS C766-003 real registration persisted nonplaintext credential and bound profile
PASS C766-004 real Spigot admission, new configuration, batch receipt, chunks and matching backend profile
PASS C766-005 real backend Bukkit help and client response
CLIENT_766_END state=play closed=False logins=2 configs=2 reconfigurations=1 registry_packets=16 known_packs=2 chunks=58 batch_starts=7 batch_replies=7 keepalives=2 deaths=0 negative_teleport_ids=1 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:17,play:17,play:108,play:108,play:108,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:108,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:75,play:108,play:108,play:119,play:65,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:117,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:13,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:108,play:108,play:108
PASS C766-006 first authenticated disconnect observed by backend
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-007 registered identity reconnects to waiting, no backend join
PASS C766-008 actual wrong password increments failure count without admission
CLIENT_766_END state=play closed=False logins=1 configs=1 reconfigurations=0 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=1 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:17,play:17,play:108,play:108,play:108,play:108,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-009 reconnect after incorrect password waits for authorization
PASS C766-010 correct password restores same identity, new configuration/batches/chunks and clears failures
PASS C766-011 reauthenticated player receives real Bukkit help
CLIENT_766_END state=play closed=False logins=2 configs=2 reconfigurations=1 registry_packets=16 known_packs=2 chunks=58 batch_starts=6 batch_replies=6 keepalives=2 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:17,play:17,play:108,play:108,play:108,play:108,play:39,play:39,play:37,play:38,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:108,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:75,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:108,play:108,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:100,play:108,play:108,play:108,play:108,play:108,play:108,play:108,play:108
PASS C766-012 final authenticated disconnect observed by backend
AUTH_766_RESULT passed=12 failed=0 blocked=0
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[] rejected=0 exact=True
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
```
