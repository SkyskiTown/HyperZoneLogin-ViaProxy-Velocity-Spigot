# 0012-B — actual corrected modern login wire results

Immutable tested source `38e3be5b38a7c091f3e03399c6599470ec7836d7`, exact own 0.0.2-experimental artifact [JAR](../../artifacts/viaproxy/0012-B/hzlvps-legacy-compatibility.jar) persisted and byte verified at `b0fef59c762a8873dd4b16b36e674a19367ac61c`, SHA-256 `4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa`, 21,320 bytes. [Actual reproducible build and unit results](0012-b-build.md): Java 32/32 on two fresh builds (byte-identical), Python 59/59, 32 reviewed immutable source/dependency/license/checkpoint blobs and nine input pins plus 47 cache jars verified. Original 0011-B artifact unchanged.

## Actual wire-level regression on both Velocity candidates

Six independently disposable loopback stacks, unchanged official HZL security settings and upstream components. No authentication response, password or command in any of these runs.

| Protocol | 0012-A/A2 prior unmodified result | 0012-B actual post-fix result | normalized per candidate |
|---|---|---|---:|
| 5 (1.7.10) | nil/online | canonical/offline | 1 |
| 47 (1.8.9) | nil/online | canonical/offline | 1 |
| 107 (1.9) | nil/online | canonical/offline | 1 |
| 340 (1.12.2) | nil/online | canonical/offline | 1 |
| 393 (1.13) | nil/online | canonical/offline | 1 |
| 759 (1.19.0) | nil/online | canonical/offline | 1 |
| 766 (1.20.6) | canonical/offline | canonical/offline | 0 |
| 778 (26.4) | canonical/offline | canonical/offline | 0 |
| 779 (26.4.1) | canonical/offline | canonical/offline | 0 |

| Velocity | Group | Actual observations | Exact markers | Exit |
|---|---|---:|---|---:|
| 4.4.1 | [controls](0012-b-live-4.4.1-controls.md) | 3/3 | 47, 107 | 0 |
| 4.4.1 | [early](0012-b-live-4.4.1-early.md) | 3/3 | 5, 340, 393 | 0 |
| 4.4.1 | [late](0012-b-live-4.4.1-late.md) | 3/3 | 759 | 0 |
| 4.4.2 | [controls](0012-b-live-4.4.2-controls.md) | 3/3 | 47, 107 | 0 |
| 4.4.2 | [early](0012-b-live-4.4.2-early.md) | 3/3 | 5, 340, 393 | 0 |
| 4.4.2 | [late](0012-b-live-4.4.2-late.md) | 3/3 | 759 | 0 |

**18/18 actual corrected or preserved pre-auth wire observations, 0 failed, 0 blocked; six harness exits and all eighteen component process stops 0.** Exactly twelve normalization markers across the two candidates (six per), zero unexpected ones, zero rejected hello markers. Independently counted private HZL logs: zero IP-cap refusals, zero request-rate refusals, zero prior nil-UUID NumberFormatException markers across all six groups. No raw logs published. Earlier failed A and passing A2 runs retained; isolation does not prove pre-auth session cleanup.

## Next steps — 0012-C (planned, not executed here)

1. Rerun the original authenticated 47/107 and native 778 regressions on the exact new artifact using the already reviewed fixture, with new immutable run definitions, fresh scratch and both Velocity candidates. The prior 0011-B full narrow gameplay/auth evidence was on the old artifact; 0012-B only reverified wire controls.
2. Implement version-specific synthetic authenticated clients against the pinned codecs before executing any new auth case. Prioritize 1.12.2 then 1.13, 1.7.10, 1.19, 1.20.6 and 26.4.1. Do not copy 1.9 packet IDs blindly. Static review of the pinned official JAR's `v1_12to1_12_1.packet.ClientboundPackets1_12_1`, `ServerboundPackets1_12_1` and `v1_12_1to1_12_2.Protocol1_12_1To1_12_2` began: 1.12.2 clientbound position 0x2f, health 0x41, combat 0x2d, serverbound position+rotation 0x0e, LONG keepalive transition differ from the previous older fixture. Review exact remaining fields and semantics before coding; static inspection is not runtime evidence.
3. Each new family: unauthenticated waiting / no Spigot admission, actual registration, bad password refusal, good password and UUID continuity, real backend join/chunks, commands, reconnect and cleanup, then mixed concurrency and remaining cases. Use only random synthetic credentials in the disposable loopback fixture; no external account, public endpoint or production relaxation. Test exact reviewed source on both candidates; preserve failures.
4. Lifecycle cleanup, verified secure transport, original address proof, pre-Netty adapter, full 67-family coverage, real graphical clients, external account providers and release gates remain open.

No family gained auth/gameplay acceptance from these wire runs. No deployment or release.
