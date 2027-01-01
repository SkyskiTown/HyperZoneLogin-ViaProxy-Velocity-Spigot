# 0012-C6 read-only state trace (diagnosis, not acceptance)

Source `dd02b294a653d3dc642a88e3e9c37d7376dd1e3c`, exact unchanged official/own artifacts and fixture. Actual diagnostic runner exit 1, fixture nine passed, one exception, three blocked. All three service exits and JDI trace exit 0. Debugger perturbation means not a formal acceptance run. State metadata confirms at Proxy2ServerHandler entry on the third connection, after Start Configuration and the client's Configuration Acknowledged, both ProxyConnection states and both ViaVersion ProtocolInfo states report CONFIGURATION, yet the packet object is UnknownPacket id=125. It subsequently reaches the actual 766 client and is rejected. This rules out a purely client-side state parsing error for that observation and identifies the invalid output upstream of the fixture. It does not identify whether the origin is native play data emitted too late or translator/packet handling behavior; do not drop the packet or bypass auth. Next isolate the native pre-translation and post-translation packet IDs and states on the same synthetic connection.

## Sanitized actual fixture transcript

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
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
DIAGNOSTIC state-only JDI attached; not acceptance
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-001 actual unregistered waiting and no backend admission
PASS C766-002 mismatched confirmation creates no account or join
PASS C766-003 real registration persisted nonplaintext credential and bound profile
PASS C766-004 real Spigot admission, new configuration, batch receipt, chunks and matching backend profile
PASS C766-005 real backend Bukkit help and client response
CLIENT_766_END state=play closed=False logins=2 configs=2 reconfigurations=1 registry_packets=16 known_packs=2 chunks=58 batch_starts=6 batch_replies=6 keepalives=3 deaths=0 negative_teleport_ids=1 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:17,play:17,play:108,play:108,play:108,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:38,play:108,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:108,play:108,play:75,play:119,play:65,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:117,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:108,play:108,play:108,play:108
PASS C766-006 first authenticated disconnect observed by backend
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-007 registered identity reconnects to waiting, no backend join
PASS C766-008 actual wrong password increments failure count without admission
CLIENT_766_END state=play closed=False logins=1 configs=1 reconfigurations=0 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=2 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:17,play:17,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:108,play:108,play:108,play:108,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:38
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-009 reconnect after incorrect password waits for authorization
CLIENT_766_END state=config closed=False logins=1 configs=1 reconfigurations=1 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=1 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:17,play:17,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:108,play:108,play:108,play:105,config:125
FAIL C766_EXCEPTION FixtureError 766 unknown configuration packet
BLOCKED C766-010 prerequisite not reached
BLOCKED C766-011 prerequisite not reached
BLOCKED C766-012 prerequisite not reached
AUTH_766_RESULT passed=9 failed=1 blocked=3
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[] rejected=0 exact=True
STOP ViaProxy isolated process exit=0
STOP JDI trace exit=0
STOP isolated process exit=0
STOP isolated process exit=0
```

## Read-only state-only trace

```text
ARM net.raphimc.viaproxy.proxy.proxy2server.Proxy2ServerHandler.channelRead0
ARM net.raphimc.viaproxy.proxy.client2proxy.Client2ProxyHandler.channelRead0
ARM com.viaversion.viaversion.connection.ProtocolInfoImpl.setClientState
ARM com.viaversion.viaversion.connection.ProtocolInfoImpl.setServerState
ARM net.raphimc.viaproxy.proxy.session.ProxyConnection.setC2pConnectionState
ARM net.raphimc.viaproxy.proxy.session.ProxyConnection.setP2sConnectionState
ATTACHED state metadata only
TRANSLATOR#8 setClientState next=LOGIN client=? server=?
TRANSLATOR#8 setServerState next=LOGIN client=LOGIN server=?
SESSION#28 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#38 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#82 setClientState next=LOGIN client=? server=?
TRANSLATOR#82 setServerState next=LOGIN client=LOGIN server=?
SESSION#38 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#38 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#38 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#38 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#82 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
PACKET#38 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=LOGIN
TRANSLATOR#82 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#38 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#38 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#38 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#38 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#82 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
SESSION#38 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=PLAY
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
PACKET#38 P2S class=S2CPlayStartConfigurationPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#38 C2P class=C2SPlayConfigurationAcknowledgedPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
SESSION#38 setC2pConnectionState next=CONFIGURATION c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#38 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
SESSION#38 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=PLAY viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=S2CConfigCustomPayloadPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=12 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#38 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#38 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#38 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#38 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#82 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#82 setClientState next=PLAY client=PLAY server=PLAY
SESSION#38 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
TRANSLATOR#512 setClientState next=LOGIN client=? server=?
TRANSLATOR#512 setServerState next=LOGIN client=LOGIN server=?
SESSION#516 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#517 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#519 setClientState next=LOGIN client=? server=?
TRANSLATOR#519 setServerState next=LOGIN client=LOGIN server=?
SESSION#517 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#517 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#517 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#517 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#517 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#519 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
TRANSLATOR#519 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#517 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#517 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#517 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#517 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#517 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#519 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#519 setClientState next=PLAY client=PLAY server=PLAY
SESSION#517 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
TRANSLATOR#572 setClientState next=LOGIN client=? server=?
TRANSLATOR#572 setServerState next=LOGIN client=LOGIN server=?
SESSION#576 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#577 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#579 setClientState next=LOGIN client=? server=?
TRANSLATOR#579 setServerState next=LOGIN client=LOGIN server=?
SESSION#577 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#577 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#577 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#577 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#577 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#579 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
TRANSLATOR#579 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#577 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#577 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#577 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#577 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#579 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#579 setClientState next=PLAY client=PLAY server=PLAY
SESSION#577 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=PLAY
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
PACKET#577 P2S class=S2CPlayStartConfigurationPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#577 C2P class=C2SPlayConfigurationAcknowledgedPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
SESSION#577 setC2pConnectionState next=CONFIGURATION c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#579 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
SESSION#577 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=PLAY viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 P2S class=UnknownPacket id=125 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#577 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
```
