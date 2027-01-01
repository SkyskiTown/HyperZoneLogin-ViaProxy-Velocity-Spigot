# 0012-C2 — first new synthetic authenticated 1.12.2 fixture

**Pre-test scope.** First new authenticated modern family, protocol 340 only. Reuse exact 0012-B own JAR and untouched official upstream components, exact original user Spigot, both Velocity candidates, Java 25 and existing dependency/cache pins. C1 authenticated regression evidence is archived separately before this source is committed. This is not a production client, a graphical client, or other family acceptance. HZL alone owns registration, password and admission; no auth bypass, public endpoint, external account or guard-policy changes.

## Pinned protocol evidence

- [ViaVersion 5.13.2 clientbound enum](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/common/src/main/java/com/viaversion/viaversion/protocols/v1_12to1_12_1/packet/ClientboundPackets1_12_1.java), Git blob `6618fc066097468db82bb699f125c28a6b6f2846`: login/play join 0x23, chat 0x0f, health 0x41, respawn 0x35, position 0x2f, chunk 0x20, disconnect 0x1a, keepalive 0x1f, combat 0x2d.
- [Serverbound enum](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/common/src/main/java/com/viaversion/viaversion/protocols/v1_12to1_12_1/packet/ServerboundPackets1_12_1.java), blob `3485ccd49ca048dc1db8cc19c3f3df65624f14ed`: accept teleport 0x00, chat 0x02, client information 0x04, keepalive 0x0b, position+rotation 0x0e.
- [Protocol1_12_1To1_12_2](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/common/src/main/java/com/viaversion/viaversion/protocols/v1_12_1to1_12_2/Protocol1_12_1To1_12_2.java), blob `823b984858ae2317b2c38765e420b619aedf55dc`: both keepalive directions change from VarInt to signed LONG at 1.12.2; previously reviewed enum IDs unchanged. Echo the exact eight bytes.
- [PlayerPacketRewriter1_9](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/common/src/main/java/com/viaversion/viaversion/protocols/v1_8to1_9/rewriter/PlayerPacketRewriter1_9.java), blob `97cabb50da1ebc6a96bff811fc72700618177ca5`: three doubles/two floats/relative flag byte + teleport VarInt; position+rotation response includes on-ground boolean; client settings locale, view-distance byte, chat mode VarInt, color boolean, skin parts byte, hand VarInt. Fixture uses independent 340 packet IDs, no 107 ID guess.
- [NetMinecraft 3.1.9 login profile codec](https://github.com/RaphiMC/NetMinecraft/blob/ccf3bf6d9867d1887edb72cf0dfd29e0a76bc5b6/packets/src/main/java/net/raphimc/netminecraft/packet/impl/login/S2CLoginGameProfilePacket.java), blob `271ab49e01290c991550334f416f96dbb3b117c2`: 1.12.2 UUID string (dashed), profile name string, without later properties; [compression codec](https://github.com/RaphiMC/NetMinecraft/blob/ccf3bf6d9867d1887edb72cf0dfd29e0a76bc5b6/packets/src/main/java/net/raphimc/netminecraft/packet/impl/login/S2CLoginCompressionPacket.java), blob `0a89952da588cd5c7221ecd50872985008b2efcd`: threshold VarInt. Reuse exact previously reviewed 340 handshake/hello from 0012-A (no UUID field on 340 client). No upstream code copied; independently authored minimal bounded fixture.
- Chat component string plus position byte for protocol 340 (1.12-era chat). Handle only client login/play packets needed by the cases; ignore other play payloads, no claim of full world rendering, items or other gameplay semantics. Prior actual 47/107 fixtures are not modified.

## Cases and constraints

Twelve explicit case outcomes: unregistered waiting/no backend admission; mismatched register confirmation; actual persisted nonplaintext registration and bound active profile; actual Spigot join + fresh chunks and matching authenticated backend UUID; actual Bukkit help dispatch/response; first authenticated backend disconnect; registered waiting after reconnect; bad password increments failure count without backend admission; reconnect again waits; correct password restores same account/profile, fresh world/chunks and clears failures; help after reauthentication; final backend disconnect observed. Use exactly three targeted sessions per fresh stack if all cases reached. The client sends synthetically generated hex tokens only, commands limited to register/login and existing harmless Bukkit help, no arbitrary endpoint or account. A backend disconnect marker alone is not proof of complete HZL slot cleanup. Validate exact normalization markers (340 exactly three; none for any other protocol).

Re-use original read-only DB observations and real backend logs in memory, no publication of raw data or credentials. Prior native/legacy fixtures and production binaries remain unchanged.

## Run definition

Commit and read back the exact pre-test source, test, dependencies, own artifact and run definition before test. Reverify 0012-B artifact bytes from GitHub, exact original Spigot and all other pinned inputs plus 47 cache jars, Java 25. No new own application JAR built. Run full Python regression (59 prior + 12 new methods), actual commands in workspace:

```sh
python3 -B -m unittest discover -s tested-0012-c2/integration -p 'test_*.py' -v
python3 -B tested-0012-c2/integration/live_auth_340.py --version 4.4.1 --diagnostics --gameplay \
 --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.1-1.jar \
 --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/inputs/hzlvps-admission.jar \
 --own-spigot work/inputs/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 \
 --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/build-0012-b/hzlvps-legacy-compatibility.jar \
 --bridge-sha 4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa \
 --allow-isolated-cleartext-synthetic --scratch work/live0012-c2-4.4.1
```

Repeat with 4.4.2 and its corresponding exact jar and its own fresh scratch. No protocol-specific acceptance until actual results. Store actual per-case results and all failures/blocks, exact tested immutable source, commands, environment, and sanitized marker counts. Cross-version identity and mixed concurrency for 340, long-duration cleanup, full client semantics, other protocol families, verified secure ingress, original remote client address and pre-Netty adapter remain separate gates.
