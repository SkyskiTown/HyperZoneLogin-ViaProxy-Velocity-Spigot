# 0012-C6H — isolated version-binding diagnosis, pre-test

C6G actual 779 -> 778 failed both candidates before waiting play: [preserved C6G results](results/0012-c6g-summary.md). Prior 200/200 selected tests remain valid. Static review of the exact original authorized JARs (unmodified `javap -p -c`, no source reconstruction) found:
- ViaProxy 3.5.1 `net.raphimc.viaproxy.proxy.packethandler.LoginPacketHandler.handleP2S` calls its bundled `SessionKeys26_4.create` using `ProxyConnection.getClientVersion().getOriginalVersion()` for the upstream exchange.
- In exact HZL weekly `icu.h2l.login.inject.network.netty.NettyLoginSessionHandler.handleKeyExchangeResponse`, the receiving native handler calls the official Velocity `SessionKeyExchange.deriveServerSide` using `MinecraftConnection.getProtocolVersion().getProtocol()` and rejects a mismatch. The real C6G pair is displayed as 26.4.1 <-> 26.4. Both denied the proof and no backend player entered.
- The observed mismatch is therefore a candidate root cause in which the two sides bind different protocols. C6H must confirm the cryptographic library interface behavior without any connections. Do not weaken/recompute a real failed proof, manipulate global session protocol, modify upstream artifacts, or bypass HZL.

## Predetermined offline oracle

Run exact official ViaProxy and each exact official Velocity artifact separately, Java 25. SHA-256:
- ViaProxy 3.5.1: `d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c`
- Velocity 4.4.1: `b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78`
- Velocity 4.4.2: `14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d`

Three independent ephemeral key pairs/rounds for each candidate, four pairings per round. Matching versions 778/778 and 779/779 must match; mismatching versions 779/778 and 778/779 must mismatch. Print only version numbers, boolean match/expectation and counts, not keys, digests, salts or credentials. No networking, no actual HZL verification relaxation, no changes to any program or JAR. The hypothetical 779/779 library check is not an actual 779 backend or frontend support claim. Negative controls must remain rejected. The chosen APIs are the very pinned library methods referenced by the observed native and ViaProxy call sites.

```sh
work/jdk/bin/java --class-path "work/inputs/ViaProxy-3.5.1.jar:work/inputs/velocity-$v-1.jar" \
 work/source/integration/VersionBindingEvidence.java
```

Source on main with immutable readback before running. Preserve actual returns and counts after execution; ordinary public protocol CI runs on source addition, the separate pinned-library offline diagnostic uses the exact local official JARs. No private Spigot is necessary for this diagnostic. Even a successful C6H confirms version binding independently, not a repaired 779 actual login. Next review authorized public packet-handler extension or compatible official upstream fix, preserving all encryption and actual login validation, before any runtime compatibility implementation.
