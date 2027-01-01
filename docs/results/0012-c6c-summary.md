# C6C — exact bilingual receipt verification: NOT ACCEPTED

[Predeclared source](../CHECKPOINT-0012-C6C-RECEIPT.md) `1f9f955620cdb81b21742d74b912cad79a2a0cab`; immutable archive verified 268/268 blobs; three staged source/doc changes byte-compared. Local and [public protocol Actions 53147363565](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53147363565), job 164578545270, actual 135/135. No new JAR; exact C6B published own artifact remains pinned, official components, HZL cache and 0012-B bridge unchanged. Four fresh sequential no-JDI tests with exact commands from checkpoint.

| Seq | Candidate / ACK latency | Original cases | Exact bilingual chat | Barrier markers | Run exit |
|---|---|---:|---|---|---:|
| 1 | 4.4.2 / 350 ms | 12/12 | false | true | 1 |
| 2 | 4.4.1 / 350 ms | 12/12 | false | true | 1 |
| 3 | 4.4.2 / 0 ms | 12/12 | false | true | 1 |
| 4 | 4.4.1 / 0 ms | 12/12 | false | true | 1 |

Every run: original C766-001..012 passed, zero failed/blocked, no config:125; enabled=1 armed=3 starts=2 held=1 released=[0,1] failed=0 exact=True, bridge enabled=1 normalizations=[] rejected=0 exact=True. Three independent sessions each: registration/reconfiguration=1, wrong password/reconfiguration=0, correct relogin/reconfiguration=1; hzl_visible=0 registration_en_us=0 registration_zh_cn=0 login_en_us=0 login_zh_cn=0; no exact receipt. Final auth=True receipt=False markers=True bridge=True; all 12 service exits 0. Preserve C6B and C6C failures, not 96-case acceptance, no promotion.

Static original jar findings after these receipt discrepancies: both pinned locales present; original HZL OfflineAuthMessages success methods call MessageService render and MiniMessage deserialize. Pinned official Velocity 4.4.2 ComponentHolder wraps heterogeneous non-compound elements as singleton compound with empty string key, and deserializes empty key as text; the strict fixture's prior visible traversal ignores that legal container. Next C6D [explicit predeclared decoder correction](../CHECKPOINT-0012-C6D-NBT-RECEIPT.md). This is a test decoder hypothesis, not evidence that the actual missed message was delivered. No production acceptance; initial configuration stall separate; prior C5 last stable narrow checkpoint.
