# 0012-C6G — protocol 779 selected real authentication and game regression (pre-test definition)

C6F historical-prior regression is a separate checkpoint. This checkpoint extends only the synthetic client tests, not the own bridge/phase binary. Use the exact C6B experimental own Velocity JAR and prior own Spigot and ViaProxy compatibility JARs, original 26.4 Spigot, official HZL weekly, all 47 locked runtime dependencies and the original two Velocity candidates; see [C6F pins/constraints](CHECKPOINT-0012-C6F-NATIVE-MIXED.md). Default off, explicit loopback synthetic fixture only; no upstream modifications, no production, no external account, no new trust mode.

## Reviewed packet scope

On the exact official ViaProxy 3.5.1 SHA-256 `d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c`, static `javap -p -c` review:
- `com.viaversion.viaversion.protocols.v26_4to26_4_1.Protocol26_4To26_4_1`
- `com.viaversion.viabackwards.protocol.v26_4_1to26_4.Protocol26_4_1To26_4`

Both use `ClientboundPacket26_4`, `ServerboundPacket26_3`, `ClientboundConfigurationPackets26_4` and `ServerboundConfigurationPackets1_21_9` on both sides of the translation. The translator's explicit serverbound game-rule registration is outside this synthetic ordinary player test. Configuration ordinals reviewed: cookie 0, custom payload 1, disconnect 2, finish 3, keepalive 4, ping 5, reset chat 6, registry 7, resource pop 8, resource push 9, post effects 10, store cookie 11, transfer 12, features 13, tags 14, known packs 15, report details 16, server links 17, clear dialog 18, show dialog 19, code of conduct 20, commands 21. No claim of full packet semantics. Reuse the pinned, already tested 778 native client framing and selected gameplay packet dispatch, only with the reviewed 779 front-end protocol and explicit isolated ViaProxy transport. Native encrypted 778 behavior remains unchanged. Unknown, unsupported or malformed configuration/control packets fail the fixture, not accepted via blind acknowledgement. No external resources or cookies are used.

## Predeclared acceptance

- Exact published checkout verified before running; local and public suite including six 779 fixture-oracle tests. Two fresh sequential stacks, first 4.4.1 then 4.4.2, no debugger. 779 status through ViaProxy, original wire checks, no pre-auth backend admission; 778 upstream remains original.
- ALL original 17 native actual auth/gameplay checks per candidate, not only waiting-room login. Registration confirmation mismatch rejected, nonplaintext persistence, actual backend match, wrong password increments counter/no backend admission, correct password, actual chunks, Bukkit /help, distinct peer, 45 seconds shared living world with actual native keepalive, peer cleanup.
- Independently exact visible localized success messages (same pinned HZL keys and bounded NBT oracle as C6D). Four sessions: primary registration (exact registration x1, no login), wrong password (neither success), correct login (exact login x1 after configuration completes, no registration), peer registration (exact registration x1, no login). Each authorized connection one reconfiguration and two complete configuration cycles; wrong one configuration and no reconfiguration. No counting raw substring/hover/overlay as actual receipt. Record categories/counters only.
- Exact phase reconciliation: arms=4, starts=3, releases=3, total release count matches held, enabled=1, failed=0; no prearm. No legacy normalizer activity or rejection. Both runner and all three service exits recorded; preserve false/blocked or unreached results even after correcting later.
- Evidence remains selected protocol family test, not the full coverage, external provider, transport security, pre-Netty or production gate.

```sh
python3 -B work/source/integration/live_auth_779.py --version "$v" \
 --spigot work/inputs/spigot-26.4.jar --velocity "work/inputs/velocity-$v-1.jar" \
 --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar \
 --own-velocity work/source/artifacts/velocity/0012-C6B/hzlvps-admission.jar \
 --own-spigot work/inputs/hzlvps-spigot-admission.jar --viaproxy work/inputs/ViaProxy-3.5.1.jar \
 --bridge work/inputs/hzlvps-legacy-compatibility.jar --cache work/runtime-hzl-0007 \
 --java-home work/jdk --scratch "$fresh" --diagnostics --gameplay \
 --allow-isolated-cleartext-synthetic
```
