# Actual C6 translation boundary diagnosis, Velocity 4.4.1

Diagnostic source `907ccc430878a77a4de2e69ed1972f81ccdbec80`; unchanged original and own jars, same fixture. Test runner 1; nine selected cases passed, exception and three cases blocked; all three services and trace exited 0. No acceptance under debugger. The same connection and wrapper identifiers correlate native incoming ID 125 at pipeline entry in CONFIGURATION with outgoing ID 125 at writeToBuffer, and next P2S unknown 125 with all four states CONFIGURATION. Normal preceding play packets 125 translated to 108. Original 121 start configuration translated to 105. Exact bundled 26.4 enum ID 125 is SYSTEM_CHAT in PLAY and invalid in CONFIGURATION (0–21). Thus the invalid number was already present at ViaVersion's clientbound input, not manufactured by translation. The unchanged-number output is incompatible with protocol 766 configuration. The sender class and precise upstream ordering cause still require native-side evidence; no payload examined. HZL pinned LoginCommand calls OfflineAuthService.login/loginAs, then sends Result.message; OfflineAuthService.loginInternal calls submitCredential and overVerify before returning LOGIN_SUCCESS. This static order is a specific candidate for a late success message, not proof that the observed packet came from that call. Next trace native packet type, state and call-site metadata, then implement a narrowly scoped proper-state emission/serialization fix only after source-layer attribution. The 4.4.2 first-login configuration stall remains an independent unresolved observation.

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
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:17,play:17,play:108,play:108,play:108,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:38,play:108,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:75,play:108,play:108,play:119,play:65,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:117,play:100,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:100,play:108,play:108,play:108
PASS C766-006 first authenticated disconnect observed by backend
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-007 registered identity reconnects to waiting, no backend join
PASS C766-008 actual wrong password increments failure count without admission
CLIENT_766_END state=play closed=False logins=1 configs=1 reconfigurations=0 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=2 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:64,play:90,play:17,play:17,play:108,play:108,play:108,play:108,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:38
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-009 reconnect after incorrect password waits for authorization
CLIENT_766_END state=config closed=False logins=1 configs=1 reconfigurations=1 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=1 deaths=0 negative_teleport_ids=1 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:56,play:64,play:90,play:86,play:17,play:17,play:25,play:34,play:39,play:39,play:39,play:39,play:108,play:108,play:108,play:108,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:105,config:125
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

## State-only metadata

```text
ARM net.raphimc.viaproxy.proxy.client2proxy.Client2ProxyHandler.channelRead0
ARM net.raphimc.viaproxy.proxy.proxy2server.Proxy2ServerHandler.channelRead0
ARM net.raphimc.viaproxy.proxy.session.ProxyConnection.setC2pConnectionState
ARM net.raphimc.viaproxy.proxy.session.ProxyConnection.setP2sConnectionState
ARM com.viaversion.viaversion.connection.ProtocolInfoImpl.setClientState
ARM com.viaversion.viaversion.connection.ProtocolInfoImpl.setServerState
ARM com.viaversion.viaversion.protocol.ProtocolPipelineImpl.transform
ARM com.viaversion.viaversion.connection.UserConnectionImpl.writeToBuffer
ATTACHED state metadata only
TRANSLATOR#24 setClientState next=LOGIN client=? server=?
TRANSLATOR#24 setServerState next=LOGIN client=LOGIN server=?
SESSION#41 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#51 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#98 setClientState next=LOGIN client=? server=?
TRANSLATOR#98 setServerState next=LOGIN client=LOGIN server=?
SESSION#51 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#51 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#51 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#51 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#51 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#98 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
TRANSLATOR#98 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#51 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=197 direction=CLIENTBOUND state=CONFIGURATION original=15
AFTER#55 wrapper=197 direction=CLIENTBOUND original=15 mapped=14 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#51 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=207 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=207 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=223 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=224 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=224 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=234 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=237 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=237 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=240 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=240 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=243 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=244 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=245 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=246 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=246 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=249 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=250 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=251 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=252 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=253 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=254 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=255 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=256 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=257 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=258 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=259 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=260 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=261 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=261 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=264 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=265 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=265 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=268 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=271 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=272 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=272 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=275 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=276 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=277 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=278 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=279 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=280 direction=CLIENTBOUND state=CONFIGURATION original=14
AFTER#55 wrapper=280 direction=CLIENTBOUND original=14 mapped=13 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=285 direction=CLIENTBOUND state=CONFIGURATION original=3
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#51 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#51 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#51 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#98 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
SESSION#51 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
BEFORE#55 wrapper=318 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=318 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=323 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=323 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=326 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=326 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=429 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=429 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=445 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=445 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=PLAY
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
AFTER#55 wrapper=448 direction=CLIENTBOUND original=121 mapped=105 client=PLAY server=CONFIGURATION
PACKET#51 P2S class=S2CPlayStartConfigurationPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#51 C2P class=C2SPlayConfigurationAcknowledgedPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
SESSION#51 setC2pConnectionState next=CONFIGURATION c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#51 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
SESSION#51 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=PLAY viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=462 direction=CLIENTBOUND state=CONFIGURATION original=1
AFTER#55 wrapper=462 direction=CLIENTBOUND original=1 mapped=1 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=S2CConfigCustomPayloadPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=466 direction=CLIENTBOUND state=CONFIGURATION original=13
AFTER#55 wrapper=466 direction=CLIENTBOUND original=13 mapped=12 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=12 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=470 direction=CLIENTBOUND state=CONFIGURATION original=15
AFTER#55 wrapper=470 direction=CLIENTBOUND original=15 mapped=14 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#51 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=476 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=476 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=479 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=479 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=482 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=482 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=485 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=485 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=488 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=488 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=491 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=492 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=493 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=494 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=495 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=496 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=497 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=498 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=499 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=500 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=501 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=502 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=503 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=504 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=504 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=507 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=507 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=510 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#55 wrapper=510 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=513 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=514 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=515 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=516 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=517 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=518 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=519 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=520 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=521 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=522 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=523 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=524 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=525 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#55 wrapper=526 direction=CLIENTBOUND state=CONFIGURATION original=14
AFTER#55 wrapper=526 direction=CLIENTBOUND original=14 mapped=13 client=CONFIGURATION server=CONFIGURATION
PACKET#51 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#55 wrapper=530 direction=CLIENTBOUND state=CONFIGURATION original=3
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#51 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#51 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#51 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#98 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#98 setClientState next=PLAY client=PLAY server=PLAY
SESSION#51 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
BEFORE#55 wrapper=624 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=624 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=672 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=672 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=675 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=675 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=923 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=923 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=926 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=926 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=929 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=929 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=932 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=932 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=935 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=935 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=938 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=938 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=941 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=941 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=944 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=944 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=947 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=947 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#55 wrapper=950 direction=CLIENTBOUND state=PLAY original=125
AFTER#55 wrapper=950 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
TRANSLATOR#961 setClientState next=LOGIN client=? server=?
TRANSLATOR#961 setServerState next=LOGIN client=LOGIN server=?
SESSION#966 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#967 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#972 setClientState next=LOGIN client=? server=?
TRANSLATOR#972 setServerState next=LOGIN client=LOGIN server=?
SESSION#967 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#967 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#967 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#967 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#967 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#972 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
TRANSLATOR#972 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#967 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=996 direction=CLIENTBOUND state=CONFIGURATION original=15
AFTER#971 wrapper=996 direction=CLIENTBOUND original=15 mapped=14 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#967 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1002 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1002 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1005 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1006 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1006 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1009 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1010 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1010 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1013 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1013 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1016 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1017 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1018 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1019 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1019 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1022 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1023 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1024 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1025 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1026 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1027 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1028 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1029 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1030 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1031 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1032 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1033 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1034 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1034 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1037 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1038 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1038 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1041 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1042 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1043 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#971 wrapper=1043 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1046 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1047 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1048 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1049 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1050 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#971 wrapper=1051 direction=CLIENTBOUND state=CONFIGURATION original=14
AFTER#971 wrapper=1051 direction=CLIENTBOUND original=14 mapped=13 client=CONFIGURATION server=CONFIGURATION
PACKET#967 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#971 wrapper=1054 direction=CLIENTBOUND state=CONFIGURATION original=3
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#967 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#967 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#967 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#972 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#972 setClientState next=PLAY client=PLAY server=PLAY
SESSION#967 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
BEFORE#971 wrapper=1077 direction=CLIENTBOUND state=PLAY original=125
AFTER#971 wrapper=1077 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#971 wrapper=1080 direction=CLIENTBOUND state=PLAY original=125
AFTER#971 wrapper=1080 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#971 wrapper=1083 direction=CLIENTBOUND state=PLAY original=125
AFTER#971 wrapper=1083 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#971 wrapper=1086 direction=CLIENTBOUND state=PLAY original=125
AFTER#971 wrapper=1086 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#971 wrapper=1140 direction=CLIENTBOUND state=PLAY original=125
AFTER#971 wrapper=1140 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
TRANSLATOR#1153 setClientState next=LOGIN client=? server=?
TRANSLATOR#1153 setServerState next=LOGIN client=LOGIN server=?
SESSION#1158 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
SESSION#1159 setC2pConnectionState next=LOGIN c2p=HANDSHAKING p2s=HANDSHAKING viaClient=? viaServer=?
TRANSLATOR#1164 setClientState next=LOGIN client=? server=?
TRANSLATOR#1164 setServerState next=LOGIN client=LOGIN server=?
SESSION#1159 setP2sConnectionState next=LOGIN c2p=LOGIN p2s=HANDSHAKING viaClient=LOGIN viaServer=LOGIN
PACKET#1159 P2S class=S2CLoginGameProfilePacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#1159 C2P class=C2SLoginAcknowledgedPacket id=-1 c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
SESSION#1159 setC2pConnectionState next=CONFIGURATION c2p=LOGIN p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
PACKET#1159 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=LOGIN viaClient=LOGIN viaServer=LOGIN
TRANSLATOR#1164 setClientState next=CONFIGURATION client=LOGIN server=LOGIN
TRANSLATOR#1164 setServerState next=CONFIGURATION client=CONFIGURATION server=LOGIN
SESSION#1159 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=LOGIN viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1188 direction=CLIENTBOUND state=CONFIGURATION original=15
AFTER#1163 wrapper=1188 direction=CLIENTBOUND original=15 mapped=14 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=S2CConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#1159 C2P class=C2SConfigSelectKnownPacksPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1194 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1194 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1197 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1198 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1198 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1201 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1202 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1202 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1205 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1205 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1208 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1209 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1210 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1211 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1211 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1214 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1215 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1216 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1217 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1218 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1219 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1220 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1221 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1222 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1223 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1224 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1225 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1226 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1226 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1229 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1230 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1230 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1233 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1234 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1235 direction=CLIENTBOUND state=CONFIGURATION original=7
AFTER#1163 wrapper=1235 direction=CLIENTBOUND original=7 mapped=7 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=7 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1238 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1239 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1240 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1241 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1242 direction=CLIENTBOUND state=CONFIGURATION original=7
BEFORE#1163 wrapper=1243 direction=CLIENTBOUND state=CONFIGURATION original=14
AFTER#1163 wrapper=1243 direction=CLIENTBOUND original=14 mapped=13 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=13 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1246 direction=CLIENTBOUND state=CONFIGURATION original=3
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setServerState next=PLAY client=CONFIGURATION server=PLAY
PACKET#1159 P2S class=S2CConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
PACKET#1159 C2P class=C2SConfigFinishConfigurationPacket id=-1 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
SESSION#1159 setC2pConnectionState next=PLAY c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=CONFIGURATION server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
TRANSLATOR#1164 setClientState next=PLAY client=PLAY server=PLAY
SESSION#1159 setP2sConnectionState next=PLAY c2p=PLAY p2s=CONFIGURATION viaClient=PLAY viaServer=PLAY
BEFORE#1163 wrapper=1296 direction=CLIENTBOUND state=PLAY original=125
AFTER#1163 wrapper=1296 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#1163 wrapper=1299 direction=CLIENTBOUND state=PLAY original=125
AFTER#1163 wrapper=1299 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#1163 wrapper=1302 direction=CLIENTBOUND state=PLAY original=125
AFTER#1163 wrapper=1302 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
BEFORE#1163 wrapper=1305 direction=CLIENTBOUND state=PLAY original=125
AFTER#1163 wrapper=1305 direction=CLIENTBOUND original=125 mapped=108 client=PLAY server=PLAY
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=PLAY
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setServerState next=CONFIGURATION client=PLAY server=CONFIGURATION
AFTER#1163 wrapper=1329 direction=CLIENTBOUND original=121 mapped=105 client=PLAY server=CONFIGURATION
PACKET#1159 P2S class=S2CPlayStartConfigurationPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
PACKET#1159 C2P class=C2SPlayConfigurationAcknowledgedPacket id=-1 c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
SESSION#1159 setC2pConnectionState next=CONFIGURATION c2p=PLAY p2s=PLAY viaClient=PLAY viaServer=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=PLAY server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
TRANSLATOR#1164 setClientState next=CONFIGURATION client=CONFIGURATION server=CONFIGURATION
SESSION#1159 setP2sConnectionState next=CONFIGURATION c2p=CONFIGURATION p2s=PLAY viaClient=CONFIGURATION viaServer=CONFIGURATION
BEFORE#1163 wrapper=1338 direction=CLIENTBOUND state=CONFIGURATION original=125
AFTER#1163 wrapper=1338 direction=CLIENTBOUND original=125 mapped=125 client=CONFIGURATION server=CONFIGURATION
PACKET#1159 P2S class=UnknownPacket id=125 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
PACKET#1159 C2P class=UnknownPacket id=0 c2p=CONFIGURATION p2s=CONFIGURATION viaClient=CONFIGURATION viaServer=CONFIGURATION
```
