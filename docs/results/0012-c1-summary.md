# 0012-C1 — actual authenticated regression of new 0012-B artifact

Immutable pre-test run definition `47e93be5f275df93f8a9348d27229be9311ec07b`; all 33 integration/viaproxy/dependency/license/checkpoint blobs, ten input hashes including exact 0012-B artifact and 47 HZL runtime cache jars verified before execution. Own 0.0.2-experimental JAR SHA-256 `4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa` read back byte-for-byte from immutable GitHub, no new application build or change; existing official upstream and original Spigot untouched. Java Temurin 25.0.5.1+2 and Python 3.12.16.

| Candidate | Existing auth/game fixture | Passed | Failed | Blocked | Exit |
|---|---|---:|---:|---:|---:|
| 4.4.1 | [47/107 legacy](0012-c1-live-4.4.1-legacy.md) | 11 | 0 | 0 | 0 |
| 4.4.2 | [47/107 legacy](0012-c1-live-4.4.2-legacy.md) | 11 | 0 | 0 | 0 |
| 4.4.1 | [778 native](0012-c1-live-4.4.1-native.md) | 17 | 0 | 0 | 0 |
| 4.4.2 | [778 native](0012-c1-live-4.4.2-native.md) | 17 | 0 | 0 | 0 |

**56/56 actual authenticated and gameplay assertions passed; 20/20 native scenario status/pong probes, 6/6 native wire prerequisites, both encrypted-only negative cleartext controls passed.** Four harness exits and all twelve component stops exit 0. Prior narrow historical 0011-B actual auth/gameplay now revalidated on the newly expanded own artifact. Actual HZL password rejection, real backend identity/joins/chunks, help responses, 45-second concurrent mixed legacy and native sessions, and peer cleanup all observed. No unexpected normalization: each legacy run markers 47 x2 and 107 x1 only, native runs none; no rejected hello markers, cap/rate refusals or prior nil-UUID exception markers. Private logs not published. The actual commands in each result use ordinary single shell line continuations; the doubled continuation glyphs in the preserved pre-test Markdown are a display formatting typo, not a different run definition.

No new family auth tested in C1; 340 next (0012-C2). Pre-Netty design, all 67 complete family suites, real graphical clients, external providers, long-duration cleanup and verified secure ingress/original client address remain open. No production deployment or changes.
