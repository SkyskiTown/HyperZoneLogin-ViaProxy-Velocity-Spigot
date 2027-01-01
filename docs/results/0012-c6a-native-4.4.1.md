# C6A native phase trace — Velocity 4.4.1

Immutable source `387d511cbccd493531ce3a171f521355eea01611` published and all 247 relevant Git blobs read back before tests. [Verified compile, nine input hashes, 47 cache libraries and 129/129 local/public offline tests](0012-c6a-native-preflight.md). Original stack and exact own 0012-B source/artifact unchanged. Command as [pre-test checkpoint](../CHECKPOINT-0012-C6A-NATIVE.md), candidate 4.4.1, scratch `work/live0012-c6a-native-4.4.1`. Separate sequential JVMs.

Diagnostic 12/12, exit 0, **not acceptance** because JDI suspension changed observed timing. HZL overVerify call #275, release bridge StartUpdate #276/#278 on client channel 10332; HZL result sender #277/#279/#280 schedules typed SystemChat packet 10654, while the protocol encoder is still PLAY at StartUpdate. The actual client ACK #281 arrives before queued write #285; #282–284 switch state and install outbound queue, so the exact same object 10654 encodes only after return to PLAY (#302). This demonstrates the successful interleaving of the race. Original C6 4.4.1 failure remains preserved.

## Actual sanitized fixture output

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
DIAGNOSTIC native network DEBUG enabled in private fixture only
DIAGNOSTIC private JDI observer started
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
BOOT_STATUS_PENDING attempt=1 EOFError
PASS BOOT native status ready attempt=2
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS INPUT own ViaProxy SHA256=4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
DIAGNOSTIC native-phase metadata only; not acceptance
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-001 actual unregistered waiting and no backend admission
PASS C766-002 mismatched confirmation creates no account or join
PASS C766-003 real registration persisted nonplaintext credential and bound profile
PASS C766-004 real Spigot admission, new configuration, batch receipt, chunks and matching backend profile
PASS C766-005 real backend Bukkit help and client response
CLIENT_766_END state=play closed=False logins=2 configs=2 reconfigurations=1 registry_packets=16 known_packs=2 chunks=58 batch_starts=6 batch_replies=6 keepalives=2 deaths=0 negative_teleport_ids=1 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:17,play:17,play:108,play:108,play:108,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108,play:108,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:75,play:108,play:119,play:65,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:117,play:108,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:100,play:108,play:108,play:108,play:108
PASS C766-006 first authenticated disconnect observed by backend
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-007 registered identity reconnects to waiting, no backend join
PASS C766-008 actual wrong password increments failure count without admission
CLIENT_766_END state=play closed=False logins=1 configs=1 reconfigurations=0 registry_packets=8 known_packs=1 chunks=9 batch_starts=0 batch_replies=0 keepalives=1 deaths=0 negative_teleport_ids=0 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:17,play:17,play:108,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:108,play:108,play:108,play:39,play:39,play:39,play:39,play:39,play:37,play:38,play:108
PASS CLIENT_766 login profile and strict handling decoded; configuration entered
PASS C766-009 reconnect after incorrect password waits for authorization
PASS C766-010 correct password restores same identity, new configuration/batches/chunks and clears failures
PASS C766-011 reauthenticated player receives real Bukkit help
CLIENT_766_END state=play closed=False logins=2 configs=2 reconfigurations=1 registry_packets=16 known_packs=2 chunks=58 batch_starts=6 batch_replies=6 keepalives=2 deaths=0 negative_teleport_ids=1 login_queries=0 cookie_requests=0
CLIENT_766_RX_IDS login:3,login:2,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:25,play:43,play:17,play:17,play:108,play:108,play:56,play:64,play:90,play:86,play:25,play:34,play:39,play:39,play:39,play:39,play:39,play:108,play:108,play:39,play:39,play:39,play:39,play:37,play:38,play:105,config:1,config:12,config:14,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:7,config:13,config:3,play:108,play:38,play:109,play:25,play:43,play:15,play:11,play:56,play:83,play:31,play:119,play:65,play:64,play:90,play:108,play:62,play:62,play:88,play:37,play:100,play:86,play:34,play:113,play:114,play:84,play:19,play:17,play:75,play:108,play:116,play:88,play:117,play:93,play:92,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:108,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:13,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:39,play:12,play:100,play:100,play:100,play:108,play:108,play:108,play:108,play:108,play:108,play:108,play:108
PASS C766-012 final authenticated disconnect observed by backend
AUTH_766_RESULT passed=12 failed=0 blocked=0
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[] rejected=0 exact=True
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
STOP private JDI observer exit=0
PROCESS_EXIT=0
```

## Selected actual type/phase/call-site metadata

Numeric event/thread/channel/packet identifiers are local to this diagnostic JVM, not player identities. Selected trace lines only; generated lambda implementation suffix removed; no raw logs or payloads published.

```text
NATIVE#275 thread=9074 HZL icu.h2l.login.auth.offline.service.OfflineAuthService.loginInternal bci=567
FRAME#275 index=0 icu.h2l.login.auth.offline.service.OfflineAuthService.loginInternal line=274 bci=567
FRAME#275 index=1 icu.h2l.login.auth.offline.service.OfflineAuthService.login line=191 bci=17
FRAME#275 index=2 icu.h2l.login.auth.offline.command.LoginCommand.execute line=47 bci=101
FRAME#275 index=3 icu.h2l.login.manager.HyperChatCommandManagerImpl.executeProxyFallback line=296 bci=126
FRAME#275 index=4 icu.h2l.login.manager.HyperChatCommandManagerImpl.registerToProxyFallback$lambda$1 line=178 bci=27
FRAME#275 index=5 icu.h2l.login.manager.HyperChatCommandManagerImpl$$Lambda/<generated>.invoke line=-1 bci=16
FRAME#275 index=6 icu.h2l.api.command.HyperChatBrigadierContext.execute line=70 bci=25
FRAME#275 index=7 icu.h2l.api.command.HyperChatBrigadierContext.execute$default line=65 bci=31
FRAME#275 index=8 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands.loginPassword$lambda$0 line=46 bci=40
FRAME#275 index=9 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands$$Lambda/<generated>.run line=-1 bci=5
NATIVE#276 thread=10330 WRITE write channel=10332 conn=10331 state=PLAY pending=false packet=9311 class=com.velocitypowered.proxy.protocol.packet.config.StartUpdatePacket parsedRawId=-1
FRAME#276 index=0 com.velocitypowered.proxy.connection.MinecraftConnection.write line=254 bci=0
FRAME#276 index=1 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic.releaseToVelocity$lambda$0 line=145 bci=122
FRAME#276 index=2 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic$$Lambda/<generated>.run line=-1 bci=12
NATIVE#277 thread=9074 HZL icu.h2l.login.auth.offline.command.LoginCommand.execute bci=169
FRAME#277 index=0 icu.h2l.login.auth.offline.command.LoginCommand.execute line=50 bci=169
FRAME#277 index=1 icu.h2l.login.manager.HyperChatCommandManagerImpl.executeProxyFallback line=296 bci=126
FRAME#277 index=2 icu.h2l.login.manager.HyperChatCommandManagerImpl.registerToProxyFallback$lambda$1 line=178 bci=27
FRAME#277 index=3 icu.h2l.login.manager.HyperChatCommandManagerImpl$$Lambda/<generated>.invoke line=-1 bci=16
FRAME#277 index=4 icu.h2l.api.command.HyperChatBrigadierContext.execute line=70 bci=25
FRAME#277 index=5 icu.h2l.api.command.HyperChatBrigadierContext.execute$default line=65 bci=31
FRAME#277 index=6 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands.loginPassword$lambda$0 line=46 bci=40
FRAME#277 index=7 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands$$Lambda/<generated>.run line=-1 bci=5
NATIVE#278 thread=10330 ENCODE channel=10332 encoder=10333 state=PLAY direction=CLIENTBOUND packet=9311 class=com.velocitypowered.proxy.protocol.packet.config.StartUpdatePacket id=121
FRAME#278 index=0 com.velocitypowered.proxy.protocol.netty.MinecraftEncoder.encode line=53 bci=10
FRAME#278 index=1 com.velocitypowered.proxy.protocol.netty.MinecraftEncoder.encode line=32 bci=7
FRAME#278 index=7 com.velocitypowered.proxy.connection.MinecraftConnection.write line=255 bci=26
FRAME#278 index=8 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic.releaseToVelocity$lambda$0 line=145 bci=122
FRAME#278 index=9 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic$$Lambda/<generated>.run line=-1 bci=12
NATIVE#279 thread=9074 PLAYER sendMessage channel=10332 conn=10331 state=PLAY pending=false
FRAME#279 index=0 com.velocitypowered.proxy.connection.client.ConnectedPlayer.sendMessage line=426 bci=0
FRAME#279 index=1 icu.h2l.login.auth.offline.command.LoginCommand.execute line=50 bci=169
FRAME#279 index=2 icu.h2l.login.manager.HyperChatCommandManagerImpl.executeProxyFallback line=296 bci=126
FRAME#279 index=3 icu.h2l.login.manager.HyperChatCommandManagerImpl.registerToProxyFallback$lambda$1 line=178 bci=27
FRAME#279 index=4 icu.h2l.login.manager.HyperChatCommandManagerImpl$$Lambda/<generated>.invoke line=-1 bci=16
FRAME#279 index=5 icu.h2l.api.command.HyperChatBrigadierContext.execute line=70 bci=25
FRAME#279 index=6 icu.h2l.api.command.HyperChatBrigadierContext.execute$default line=65 bci=31
FRAME#279 index=7 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands.loginPassword$lambda$0 line=46 bci=40
FRAME#279 index=8 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands$$Lambda/<generated>.run line=-1 bci=5
NATIVE#280 thread=9074 WRITE write channel=10332 conn=10331 state=PLAY pending=false packet=10654 class=com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket parsedRawId=-1
FRAME#280 index=0 com.velocitypowered.proxy.connection.MinecraftConnection.write line=254 bci=0
FRAME#280 index=1 com.velocitypowered.proxy.connection.client.ConnectedPlayer.sendMessage line=429 bci=32
FRAME#280 index=2 icu.h2l.login.auth.offline.command.LoginCommand.execute line=50 bci=169
FRAME#280 index=3 icu.h2l.login.manager.HyperChatCommandManagerImpl.executeProxyFallback line=296 bci=126
FRAME#280 index=4 icu.h2l.login.manager.HyperChatCommandManagerImpl.registerToProxyFallback$lambda$1 line=178 bci=27
FRAME#280 index=5 icu.h2l.login.manager.HyperChatCommandManagerImpl$$Lambda/<generated>.invoke line=-1 bci=16
FRAME#280 index=6 icu.h2l.api.command.HyperChatBrigadierContext.execute line=70 bci=25
FRAME#280 index=7 icu.h2l.api.command.HyperChatBrigadierContext.execute$default line=65 bci=31
FRAME#280 index=8 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands.loginPassword$lambda$0 line=46 bci=40
FRAME#280 index=9 icu.h2l.login.auth.offline.command.OfflineAuthBrigadierCommands$$Lambda/<generated>.run line=-1 bci=5
NATIVE#281 thread=10330 DECODE channel=10332 decoder=10334 state=PLAY direction=SERVERBOUND raw=10655 packet=8786 class=com.velocitypowered.proxy.protocol.packet.config.FinishedUpdatePacket id=16
NATIVE#282 thread=10330 CONN_STATE channel=10332 conn=10331 old=PLAY next=CONFIG pending=false
FRAME#282 index=0 com.velocitypowered.proxy.connection.MinecraftConnection.setState line=392 bci=0
FRAME#282 index=1 com.velocitypowered.proxy.connection.MinecraftConnection.setActiveSessionHandler line=514 bci=44
FRAME#282 index=2 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic.releaseToVelocity$lambda$0$0 line=139 bci=35
FRAME#282 index=3 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic$$Lambda/<generated>.invoke line=-1 bci=12
FRAME#282 index=4 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandler.handle line=286 bci=54
FRAME#282 index=6 com.velocitypowered.proxy.connection.MinecraftConnection.channelRead line=174 bci=61
FRAME#282 index=8 com.velocitypowered.proxy.protocol.netty.MinecraftDecoder.tryDecode line=98 bci=169
FRAME#282 index=9 com.velocitypowered.proxy.protocol.netty.MinecraftDecoder.channelRead line=62 bci=15
NATIVE#283 thread=10330 ENCODER_STATE encoder=10333 old=PLAY next=CONFIG
NATIVE#284 thread=10330 QUEUE_INSTALL channel=10332 conn=10331 state=CONFIG pending=false
FRAME#284 index=0 com.velocitypowered.proxy.connection.MinecraftConnection.addPlayPacketQueueOutboundHandler line=450 bci=0
FRAME#284 index=1 com.velocitypowered.proxy.connection.MinecraftConnection.addPlayPacketQueueHandler line=437 bci=1
FRAME#284 index=2 com.velocitypowered.proxy.connection.MinecraftConnection.setState line=420 bci=149
FRAME#284 index=3 com.velocitypowered.proxy.connection.MinecraftConnection.setActiveSessionHandler line=514 bci=44
FRAME#284 index=4 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic.releaseToVelocity$lambda$0$0 line=139 bci=35
FRAME#284 index=5 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandlerLogic$$Lambda/<generated>.invoke line=-1 bci=12
FRAME#284 index=6 icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandler.handle line=286 bci=54
FRAME#284 index=8 com.velocitypowered.proxy.connection.MinecraftConnection.channelRead line=174 bci=61
FRAME#284 index=10 com.velocitypowered.proxy.protocol.netty.MinecraftDecoder.tryDecode line=98 bci=169
FRAME#284 index=11 com.velocitypowered.proxy.protocol.netty.MinecraftDecoder.channelRead line=62 bci=15
NATIVE#285 thread=10330 QUEUE write channel=10332 packet=10654 class=com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket parsedRawId=-1
FRAME#285 index=0 com.velocitypowered.proxy.protocol.netty.PlayPacketQueueOutboundHandler.write line=59 bci=0
NATIVE#302 thread=10330 ENCODE channel=10332 encoder=10333 state=PLAY direction=CLIENTBOUND packet=10654 class=com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket id=125
FRAME#302 index=0 com.velocitypowered.proxy.protocol.netty.MinecraftEncoder.encode line=53 bci=10
FRAME#302 index=1 com.velocitypowered.proxy.protocol.netty.MinecraftEncoder.encode line=32 bci=7
FRAME#302 index=5 com.velocitypowered.proxy.protocol.netty.PlayPacketQueueOutboundHandler.releaseQueue line=92 bci=29
FRAME#302 index=6 com.velocitypowered.proxy.protocol.netty.PlayPacketQueueOutboundHandler.handlerRemoved line=84 bci=13
FRAME#302 index=12 com.velocitypowered.proxy.connection.MinecraftConnection.setState line=425 bci=187
FRAME#302 index=13 com.velocitypowered.proxy.connection.MinecraftConnection.setActiveSessionHandler line=514 bci=44
FRAME#302 index=16 com.velocitypowered.proxy.connection.MinecraftConnection.channelRead line=174 bci=61
FRAME#302 index=18 com.velocitypowered.proxy.protocol.netty.PlayPacketQueueInboundHandler.channelRead line=70 bci=25
```
