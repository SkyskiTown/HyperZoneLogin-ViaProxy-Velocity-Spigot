# C6Q — offline 1.6.4 encryption framing evidence

Predeclared scope: [C6Q checkpoint](../CHECKPOINT-0012-C6Q-PRENETTY164-ENCRYPTION-FRAMING.md), commit `978e18d20eabd4988313cd25403e9d17784d3b60`. Tested source commit `54059806fcb3021b584e994ba9389fce9e4f322f`, all three changed/new paths remote blob readback verified. No runtime classes, upstream binaries, credentials, configuration or listeners changed. The separate Suite Next client-version integration finished first ([acceptance record](https://github.com/SkyskiTown/Skyski-Suite-Next/blob/15170c7dcf613ed8a6144d2f8c923ea6532855a0/docs/TGBRIDGE-CLIENT-VERSION-ACCEPTANCE-2027-01-02.md)).

Actual Java 25 builds used the exact official ViaProxy 3.5.1 SHA-256 `d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c`. Initial local experiment passed 30/30; strengthened four negative cases by constructing malformed/alternate-version fixture inputs **outside** the rejection assertion, ensuring fixture-generation errors cannot falsely satisfy the oracle. Rebuilt twice in fresh independent directories; both passed all 176 assertions with no altered original tests:

| Test | First final build | Second final build |
|---|---:|---:|
| LegacyHelloTest | 32/32 | 32/32 |
| HopKeyBindingTest | 30/30 | 30/30 |
| PreNetty164PreludeTest | 24/24 | 24/24 |
| PreNetty164StatusTest | 26/26 | 26/26 |
| PreNetty164LoginBoundaryTest | 34/34 | 34/34 |
| PreNetty164EncryptionBoundaryTest | 30/30 | 30/30 |
| Total | 176/176 | 176/176 |

Independent existing receiver peer tests on exact official Velocity 4.4.1 and 4.4.2: 21/21 each, 42/42 total. Both new build outputs are byte-for-byte identical to each other **and the existing C6P runtime artifact**, SHA-256 `cbdf0b252eb3dd83c045981fe91a5ecea961bbaf56f9b341ffd2cfbf42e47d4e`; ZIP checks confirm no EncryptionBoundary/LoginBoundary/test classes are packaged. The existing upstream shaded Log4j standalone-test ip_redactor pattern warnings were observed (no test failure, no log configuration modified).

E164-001–030 all passed: exact independent old request and modern response vectors; official legacy boundary readers; exact official protocol-5 writer and reader; local disposable RSA ciphertext survives conversion unchanged and decrypts independently to the original synthetic values; strict ordering and terminal state; bad framing, size, invalid IDs, truncation and malformed fields; mismatched fixture cipher sizes, empty old acknowledgement, coalesced old client command and exact official 778+ request shape rejected. No generated cryptographic key or ciphertext persisted or published. Conversion handles only this studied offline subset, not actual encryption/session establishment.

## Independent public CI

[Existing Public ViaProxy Java 25 regression run 53291586950](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53291586950) on source commit `54059806fcb3021b584e994ba9389fce9e4f322f`, job 165037026689, status completed/success. Independently retrieved the actual public job logs: both builds 176/176 (including new 30/30), both exact runtime hashes match C6P, direct byte comparison PASS, actual receiver peer checks 21/21 on each of the two official Velocity candidates. All job steps successful. This unchanged existing public workflow downloads only public pinned dependencies, not original private Spigot, synthetic account materials or runtime caches.

## Next unresolved boundary

The old `0xfc` shared-key acknowledgement / encrypted transition and `0xcd` old client command semantics are separate from protocol-5 request/response framing. Modern native 778 encryption has a different exchange; a byte-for-byte old-to-778 mapping is not supported. The tested converter is expressly not wired to the production pipeline. Need to prove a scoped, actual old-side cryptographic/session transition with exact old protocol semantics and the existing authentication gate before any real pre-Netty login/world probe, followed by complete initial game packet mappings and secure regression. Thirteen pre-Netty families remain blocked for login and gameplay; this checkpoint advances only offline framing. No production deployment or release.
