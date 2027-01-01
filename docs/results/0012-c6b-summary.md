# C6B consolidated — real 766 phase improvement, delivery verification still unresolved

Source build `739f987af7b203fff04eaf6ce46650f229bd835e`, [exact own JAR build](0012-c6b-build.md) (Java public CI 127/127, byte-identical JAR) and live source `115fa56296a4b8a6045cf665469c17482e8905a2`, [predeclared live checkpoint](../CHECKPOINT-0012-C6B-LIVE.md), exact remote readback 261/261 blobs, local and public protocol 134/134. Five fresh sequential real stacks, no JDI. Every isolated process exited 0.

| Run | Original 12 checks | Exact receipt | Phase/bridge | Runner exit |
|---|---:|---|---|---:|
| [Old 4.4.2 delayed 350](0012-c6b-control-4.4.2-350.md) | 9/12, config:125, 3 blocked | False | expected control/true | 1 |
| [New 4.4.1 normal](0012-c6b-barrier-4.4.1-0.md) | 12/12 | False | true/true | 1 |
| [New 4.4.1 delayed 350](0012-c6b-barrier-4.4.1-350.md) | 12/12 | False | true/true | 1 |
| [New 4.4.2 normal](0012-c6b-barrier-4.4.2-0.md) | 12/12 | False | true/true | 1 |
| [New 4.4.2 delayed 350](0012-c6b-barrier-4.4.2-350.md) | 12/12 | False | true/true | 1 |

New own companion achieves original strict authentication/gameplay 48/48 versus control's reproduced failure; all four actual barrier runs held one typed chat, observed both actual state transitions, released [0,1], no fail; no phase-125 exception. **Not full acceptance**: English-only fixture visible receipt checks zero in all four, therefore ALL runner exits 1. The barrier does not prove client received the specific message. Pinned HZL has both en_us and zh_cn exact success text; next C6C independently tests both exact message variants (not generic chat) with no auth/packet/JAR changes. Independent first-login stall not proven fixed. Earlier C5 remains last stable narrow dual-candidate checkpoint; all C01–C10 gates remain open, no production or full family acceptance.
