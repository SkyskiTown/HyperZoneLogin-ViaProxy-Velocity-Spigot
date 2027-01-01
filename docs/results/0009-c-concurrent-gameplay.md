# 0009-C: concurrent live game checks (failed gameplay assertions retained)

Source: `3a1a162fdbccac03b84fe07e768e976df0f891dd`. Java 25; original Spigot 26.4 protocol 778, official Velocity 4.4.1 / 4.4.2, pinned official HZL weekly test build, unchanged verified own admission JARs. Isolated loopback, EULA authorized, two synthetic accounts; **ViaProxy not in this run**. Both invocations exit 1, 12/12 independent status checks and 15/17 auth/gameplay assertions; no blocked cases. No production changes.

Native server records show both players were slain by naturally spawned Slimes during the 45-second session; combat-kill packets preceded the post-window commands. Commands were decoded but not dispatched after player death. The client still treated an open play socket as alive, and did not implement respawn. Thus AUTH-015 verified connected sockets and keepalive, **not living or playable players**. AUTH-016 and AUTH-017 remain failed. In the next isolated run, explicitly use peaceful difficulty and validate zero native death packets for this narrow concurrent-liveness test, not a survival/respawn claim. No authentication protections relaxed.

### Velocity 4.4.1
Exit: 1; sanitized assertion transcript:
~~~text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
BOOT_STATUS_PENDING attempt=1 EOFError
BOOT_STATUS_PENDING attempt=2 EOFError
PASS BOOT native status ready attempt=3
PASS WIRE original Spigot status protocol 778
PASS WIRE Velocity status response
PASS WIRE HZL actual waiting listener reachable
PASS STATUS backend combined 1/4 exact status and pong
PASS STATUS backend combined 2/4 exact status and pong
PASS STATUS backend combined 3/4 exact status and pong
PASS STATUS backend combined 4/4 exact status and pong
PASS STATUS backend immediate 1/4 exact status and pong
PASS STATUS backend immediate 2/4 exact status and pong
PASS STATUS backend immediate 3/4 exact status and pong
PASS STATUS backend immediate 4/4 exact status and pong
PASS STATUS backend delayed 1/4 exact status and pong
PASS STATUS backend delayed 2/4 exact status and pong
PASS STATUS backend delayed 3/4 exact status and pong
PASS STATUS backend delayed 4/4 exact status and pong
STATUS_RESULT passed=12 failed=0
PASS AUTH-001 actual unregistered client reaches waiting play
PASS AUTH-002 no credential or backend join before authentication
PASS AUTH-003 mismatched confirmation creates no account or backend join
PASS AUTH-010 backend native login matches active HZL identity after registration
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
PASS AUTH-005 registration transferred to original Spigot and delivered world chunks
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
PASS AUTH-008 fresh reconnect requires login
PASS AUTH-009 correct password reaches original Spigot world
PASS AUTH-011 correct password resets fail counter and reaches native backend as bound identity
PASS AUTH-012 primary world Bukkit help command and client response
PASS AUTH-013 distinct unregistered peer stays in waiting area while primary plays
PASS AUTH-014 distinct authenticated native peers coexist with matching UUIDs
GAMEPLAY concurrent_seconds=45.12 primary_keepalives=2 peer_keepalives=1 native_keepalive_received=3
PASS AUTH-015 both clients remain in world for 45 seconds with native keepalives
FAIL AUTH-016 both players receive actual Bukkit help responses after shared session
FAIL AUTH-017 peer disconnect leaves primary playable
AUTH_RESULT passed=15 failed=2 blocked=0
STOP isolated process exit=0
STOP isolated process exit=0
~~~
Native observations (only synthetic identities and packet types):
~~~text
[13:44:37 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:44:37 INFO] [net.minecraft.server.network.ServerGamePacketListenerImpl]: FixtureUser issued server command: /bukkit:help
[13:45:21 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixturePeer was slain by Slime
[13:45:21 DEBUG] [net.minecraft.network.PacketEncoder]: OUT: [play:clientbound/minecraft:player_combat_kill] net.minecraft.network.protocol.game.ClientboundPlayerCombatKillPacket -> 487 bytes
[13:45:23 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixtureUser was slain by Slime
[13:45:23 DEBUG] [net.minecraft.network.PacketEncoder]: OUT: [play:clientbound/minecraft:player_combat_kill] net.minecraft.network.protocol.game.ClientboundPlayerCombatKillPacket -> 487 bytes
[13:45:28 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:45:34 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:45:40 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixturePeer left the game
[13:45:44 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
~~~
### Velocity 4.4.2
Exit: 1; sanitized assertion transcript:
~~~text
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
BOOT_STATUS_PENDING attempt=1 EOFError
PASS BOOT native status ready attempt=2
PASS WIRE original Spigot status protocol 778
PASS WIRE Velocity status response
PASS WIRE HZL actual waiting listener reachable
PASS STATUS backend combined 1/4 exact status and pong
PASS STATUS backend combined 2/4 exact status and pong
PASS STATUS backend combined 3/4 exact status and pong
PASS STATUS backend combined 4/4 exact status and pong
PASS STATUS backend immediate 1/4 exact status and pong
PASS STATUS backend immediate 2/4 exact status and pong
PASS STATUS backend immediate 3/4 exact status and pong
PASS STATUS backend immediate 4/4 exact status and pong
PASS STATUS backend delayed 1/4 exact status and pong
PASS STATUS backend delayed 2/4 exact status and pong
PASS STATUS backend delayed 3/4 exact status and pong
PASS STATUS backend delayed 4/4 exact status and pong
STATUS_RESULT passed=12 failed=0
PASS AUTH-001 actual unregistered client reaches waiting play
PASS AUTH-002 no credential or backend join before authentication
PASS AUTH-003 mismatched confirmation creates no account or backend join
PASS AUTH-010 backend native login matches active HZL identity after registration
PASS AUTH-004 real registration persisted nonplaintext credential and bound active profile
PASS AUTH-005 registration transferred to original Spigot and delivered world chunks
PASS AUTH-006 registered identity reconnects to waiting play
PASS AUTH-007 wrong password increments failed attempts without entering backend
PASS AUTH-008 fresh reconnect requires login
PASS AUTH-009 correct password reaches original Spigot world
PASS AUTH-011 correct password resets fail counter and reaches native backend as bound identity
PASS AUTH-012 primary world Bukkit help command and client response
PASS AUTH-013 distinct unregistered peer stays in waiting area while primary plays
PASS AUTH-014 distinct authenticated native peers coexist with matching UUIDs
GAMEPLAY concurrent_seconds=45.08 primary_keepalives=2 peer_keepalives=1 native_keepalive_received=3
PASS AUTH-015 both clients remain in world for 45 seconds with native keepalives
FAIL AUTH-016 both players receive actual Bukkit help responses after shared session
FAIL AUTH-017 peer disconnect leaves primary playable
AUTH_RESULT passed=15 failed=2 blocked=0
STOP isolated process exit=0
STOP isolated process exit=0
~~~
Native observations (only synthetic identities and packet types):
~~~text
[13:44:37 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:44:37 INFO] [net.minecraft.server.network.ServerGamePacketListenerImpl]: FixtureUser issued server command: /bukkit:help
[13:44:57 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixtureUser was slain by Slime
[13:44:57 DEBUG] [net.minecraft.network.PacketEncoder]: OUT: [play:clientbound/minecraft:player_combat_kill] net.minecraft.network.protocol.game.ClientboundPlayerCombatKillPacket -> 487 bytes
[13:45:05 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixturePeer was slain by Slime
[13:45:05 DEBUG] [net.minecraft.network.PacketEncoder]: OUT: [play:clientbound/minecraft:player_combat_kill] net.minecraft.network.protocol.game.ClientboundPlayerCombatKillPacket -> 487 bytes
[13:45:27 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:45:33 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
[13:45:39 INFO] [net.minecraft.server.MinecraftServer]: System chat: FixturePeer left the game
[13:45:43 DEBUG] [net.minecraft.network.PacketDecoder]:  IN: [play:serverbound/minecraft:chat_command] net.minecraft.network.protocol.game.ServerboundChatCommandPacket -> 13 bytes
~~~
