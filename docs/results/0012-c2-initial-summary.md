# 0012-C2 — initial authenticated 340 fixture failure and diagnosis

Immutable source `70f42ffd567a7d0c387ded1ab7812157de39a29e`, [71/71 offline regression](0012-c2-python.md), exact 0012-B artifact unchanged. Actual initial live result on both candidates:

| Velocity | Passed planned cases | Blocked planned cases | Additional fixture exceptions | Exit |
|---|---:|---:|---:|---:|
| [4.4.1](0012-c2-live-4.4.1.md) | 1 | 11 | 1 | 1 |
| [4.4.2](0012-c2-live-4.4.2.md) | 8 | 4 | 1 | 1 |

4.4.2 genuine earlier steps: actual 340 registration (nonplaintext persisted credential), matching HZL identity and backend UUID, actual world chunks, Bukkit help and authenticated disconnect, reconnect waiting, actual wrong-password refusal. 4.4.1 waiting play observed. Both stop with `FixtureError 340 invalid teleport ID`; correct-password second login not established. No IP cap/rate, nil UUID exception or rejected own normalization markers. Both harness exit 1; all six processes exited 0. All failures retained, not complete family acceptance.

Static review of exact pinned ViaVersion [VarIntType](https://github.com/ViaVersion/ViaVersion/blob/66d297686744a8ea195b136c948237bc608299e4/api/src/main/java/com/viaversion/viaversion/api/type/types/VarIntType.java), blob `067883fa0b3602019c578c9c3faab32f211d80cc`: codec reads Java signed 32-bit int, encodes via unsigned right shift, up to five bytes, hence negative values are valid five-byte canonical encodings. Initial fixture uses unsigned bit pattern parser plus positive max 0x7fffffff check. It thus wrongly rejects the signed negative half of valid domain; previous actual failure did not distinguish this from noncanonical bytes. Proposed next C2A: retain exact bounded canonical 32-bit width check, accept (and echo unchanged) canonical signed-negative VarInts, unit test negative and positive boundaries and invalid >32-bit/overlong forms, log only counts of negative teleport IDs; preserve all other case expectations, official safety policy and own application JAR. Confirm cause with actual new runs; no claims before execution.
