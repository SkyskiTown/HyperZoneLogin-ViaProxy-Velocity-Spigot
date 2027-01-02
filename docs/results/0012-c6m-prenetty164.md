# C6M — 1.6.4 isolated prelude proof: PASS offline only

[Predeclared source/test scope](../CHECKPOINT-0012-C6M-PRENETTY164.md) committed and all six changed files read back byte-for-byte at `a7bca15a8e8825765b62ffd96e8269cc13c970f3` before local builds. Exact official ViaProxy 3.5.1, Java 25 and original candidate dependencies pinned as previously. The new classes are in the test tree only.

| Verification | Local build 1 | Local build 2 | Public CI build 1 | Public CI build 2 |
|---|---:|---:|---:|---:|
| Original legacy hello tests | 32/32 | 32/32 | 32/32 | 32/32 |
| Original hop key-binding tests | 30/30 | 30/30 | 30/30 | 30/30 |
| New 1.6.4 prelude proof | 24/24 | 24/24 | 24/24 | 24/24 |
| Same exact C6I own JAR | PASS | PASS | PASS | PASS |

Independent 4.4.1 and 4.4.2 receiving-library comparisons 21/21 each locally and in CI. Local builds/peer runs all exit zero. Local JARs compare byte-identical to each other **and the existing C6I artifact**; actual CI log both hashes match and byte comparison PASS. SHA-256 `f203b92fefe44a09a5db10e071bc0e101168795e47af016d32712a222490705a`. No new runtime JAR, no publication of third-party bytes or fixture private data. [Public workflow](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53242710317), job 164881496029 actual log retrieved and verified.

The 24 groups check exact login/extended ping, every incomplete prefix, coalesced boundaries, old protocol numeric confusion, modern length collision, invalid host/port/name/version/length, non-ASCII, exact official packet-boundary readers, conversion to exact modern frames, nonconsuming inspection and incomplete conversion refusal. **This is no frontend integration, no response conversion, no authentic 1.6.4 connection or signed/authenticated gameplay.** No 1.0–1.6.4 family changed from BLOCKED. The next adapter work needs a bounded, fail-closed fixture-only runtime hook, real response and state conversion and verified upstream path, then actual authentication/gameplay and security gates; no original core changes.
