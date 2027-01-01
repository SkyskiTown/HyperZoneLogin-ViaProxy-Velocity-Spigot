# 0012-A — pre-auth wire survey of six additional modern protocol families

**Pre-test scope, no result claimed.** Resume the immutable validated 0011-B checkpoint and the 0012 plan from main `2b094af7c9b590c924f85340411577aa473e7949`. Do not replace any previous artifact, change the 0011-B adapter's scope, claim a completed family, or test public endpoints. Test the official, unmodified ViaProxy instance without the 0011-B adapter first. The only new functionality here is a synthetic diagnostic fixture, not a new application JAR.

## Reviewed format and graph sources

- [ViaProxy 3.5.1 build.gradle, blob d7e812747d5664e7fcf073a4c69b16638cf8cda1](https://github.com/ViaVersion/ViaProxy/blob/a4d3818602a880297923c0a233c4cf554163c4dc/build.gradle) pins NetMinecraft 3.1.9, ViaVersion and ViaBackwards 5.13.2, ViaRewind 4.2.1.
- [NetMinecraft 3.1.9 Login Hello codec, blob 9da3010e1c8e7d6b0a8ff54500fdcd62c0b92a0e](https://github.com/RaphiMC/NetMinecraft/blob/ccf3bf6d9867d1887edb72cf0dfd29e0a76bc5b6/packets/src/main/java/net/raphimc/netminecraft/packet/impl/login/C2SLoginHelloPacket.java): the selected older clients send a username; 1.19.0 additionally sends an optional public key indicator (false in this synthetic fixture) and no UUID; from protocol 1.20.2 the UUID field is mandatory. No upstream source is copied.
- [ViaVersion 5.13.2 protocol ID registry, blob fbfb39e9a7f447d15ae793de304ef4c9259731aa](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/api/src/main/java/com/viaversion/viaversion/api/protocol/version/ProtocolVersion.java).
- [ViaRewind 4.2.1 registration, blob 715c6609778d3e9220fdc453b99843b2ce5ba9b9](https://github.com/ViaVersion/ViaRewind/blob/35dbcfc39929210f7adfb923c9fa931425e3f3da/common/src/main/java/com/viaversion/viarewind/api/ViaRewindPlatform.java) registers older clients 1.7.6–1.7.10 -> 1.8 -> 1.9. [ViaBackwards 5.13.2 registration, blob d92ceea2ae51c372d69da6f07fb7bf7c9e87dba9](https://github.com/ViaVersion/ViaBackwards/blob/c6f0041a73dabe8b627c6be5fcaf73c9ce4aa69d/common/src/main/java/com/viaversion/viabackwards/api/ViaBackwardsPlatform.java) provides the 1.9 through 26.4 older-client direction, including 340, 393, 759, 766. [ViaVersion 5.13.2 ProtocolManagerImpl, blob 186f3ff1c5a9e90a42a9865166e27f50401a7b91](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/common/src/main/java/com/viaversion/viaversion/protocol/ProtocolManagerImpl.java) registers 779 -> 778 in the newer-client direction. Registration evidence is not runtime behavior.
- [ViaProxy 3.5.1 LoginPacketHandler, blob 4a029eaf47dc4c46e9919d5cc5bc15a5a237b3a4](https://github.com/ViaVersion/ViaProxy/blob/a4d3818602a880297923c0a233c4cf554163c4dc/src/main/java/net/raphimc/viaproxy/proxy/packethandler/LoginPacketHandler.java) uses the client's supplied UUID if present, otherwise the standard offline name-based profile; the translated downstream wire value must be measured separately.

| Protocol | Client version | Login Hello after packet ID and name |
|---|---|---|
| 5 | 1.7.10 | no extra fields |
| 47 / 107 | 1.8.9 / 1.9 (control) | no extra fields |
| 340 | 1.12.2 | no extra fields |
| 393 | 1.13 | no extra fields |
| 759 | 1.19.0 | optional key data absent (one false byte) |
| 766 | 1.20.6 | 16-byte synthetic canonical offline UUID |
| 778 | 26.4 (control) | same UUID |
| 779 | 26.4.1 | same UUID |

Modern VarInt-framed login only; pre-Netty 47 is explicitly excluded. Only exact loopback fixture sockets, known synthetic name, two pre-encryption frames; no encryption response, login acknowledgement, credentials, commands, game packets, public traffic or external accounts. Existing unmodified read-only TCP observer records only downstream identity classification and initial authentication request; it does not preserve raw bytes. Each protocol is attempted sequentially. If a session is ambiguous/incomplete, block the remaining attempts to prevent misattribution. A valid observation is not authentication success. The 0011-A unmodified controls must reproduce native canonical/offline and 47/107 nil/online; no assumed outcome for each new family.

## Before and after testing

Commit complete fixture and exact unit assertions to main, then independently read back the immutable revision and check Git blob hashes before executing. The existing integration scripts and all dependency pins remain unchanged. Pure Python 3.12 unit tests (13 new test methods + all 34 historical tests):

```sh
python3 -B -m unittest discover -s integration -p 'test_*.py' -v
```

For live observations, use a clean isolated scratch for each Velocity candidate, actual original Spigot 26.4 and Java 25 plus the exact original own admission JARs, official ViaProxy 3.5.1 and HZL weekly, the 47 individually verified HZL runtime dependencies and the pinned Velocity candidate specified in [dependency review](DEPENDENCY-REVIEW.md), `integration/live_stack_boot.py`, `integration/prepare_hzl_runtime.py` and `integration/live_viaproxy.py`. Reverify Java and all other input hashes prior to use; no substitutes. Use the published unchanged fixture:

```sh
python3 -B integration/probe_login_families.py --version 4.4.1 --diagnostics \
  --java-home "$JDK25" --spigot "$ORIGINAL_SPIGOT" --velocity "$VELOCITY_441" \
  --hzl "$HZL" --own-velocity "$OWN_VELOCITY" --own-spigot "$OWN_SPIGOT" \
  --cache "$HZL_CACHE" --viaproxy "$VIAPROXY" --allow-isolated-cleartext-synthetic \
  --scratch "$ISOLATED_RUN_441"
```

Repeat with 4.4.2, its pinned JAR and independent scratch. Archive per-candidate sanitized observations and actual failure/blockers; do not broaden the compatibility component on the basis of version numbers or fixture-only tests. Subsequent authenticated login, password rejection, correct profile, world/chunks, command and reconnect tests are separate checkpoints; full release gates all remain open. No new third-party dependency, branch, workflow, application binary, topology alteration or deployment.

Pre-Netty design to be reviewed separately following ADR-001; no adapter implementation included here.
