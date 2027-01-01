# 0012-C6B — exact experimental build and public CI

Source: `739f987af7b203fff04eaf6ce46650f229bd835e`, source tree `dc1d99b81267acaf54b8d769a74b813bb9cce0aa`; extracted immutable GitHub archive, 255/255 blobs verified, seven changed files compared byte-for-byte to staged source before any compile or test. Java 25 and two exact official Velocity candidates, original HZL weekly pin, as in [prebuild checkpoint](../CHECKPOINT-0012-C6B-BUILD.md). Separate commands and directories as specified; both exit 0. No original JAR modified.

| Evidence | 4.4.1 | 4.4.2 |
|---|---:|---:|
| Local admission | 15/15 | 15/15 |
| Local new phase tests | 12/12 | 12/12 |
| Public admission | 15/15 | 15/15 |
| Public new phase tests | 12/12 | 12/12 |

Public [Java Actions run 53146193369](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53146193369), job 164574828619, completed success. Raw job summary observed: core 38/38 and admission 35/35, plus 27/27 per candidate = 127/127. All four build results reported the same SHA-256; local cmp exact. No private runtime, credentials, third-party binaries or raw local logs uploaded.

Own JAR: [artifacts/velocity/0012-C6B/hzlvps-admission.jar](../../artifacts/velocity/0012-C6B/hzlvps-admission.jar), 60,689 bytes, SHA-256 `287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792`, Git blob `28ebf34438e50e86e221c2d63fc2299ae359885c`. This is **not** a live compatibility result. Default off and only isolated loopback opt-in, protocol 778 native; older exact test results remain tied to their earlier pins. Live testing must prove actual 766 client receipt and control behavior, with normal and delayed ACK and no debugger. No production promotion, no change to family ledger yet.
