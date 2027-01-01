# Client protocol inventory and acceptance matrix

**Status: planned, not tested.** Derived on 2027-01-01 from the official ViaVersion 5.13.2 registry included by ViaProxy 3.5.1, plus the requested legacy 1.6.4 protocol as identified by ViaLegacy 3.1.0. This is 55 distinct protocol families, not 55 verified clients. Patch aliases are not independent evidence of client behavior. The original ten mandatory concrete installations remain mandatory (including 1.6.4). Where a range covers multiple releases, initially run the specified mandatory version or a representative released client, then record actual patch verification separately, especially if packet behavior differs. No snapshots, Bedrock, April Fools or pre-1.6.4 versions are implied.

Sources:
- [ViaProxy 3.5.1 build manifest](https://github.com/ViaVersion/ViaProxy/blob/v3.5.1/build.gradle), blob d7e812747d5664e7fcf073a4c69b16638cf8cda1.
- [ViaVersion 5.13.2 protocol registry](https://github.com/ViaVersion/ViaVersion/blob/5.13.2/api/src/main/java/com/viaversion/viaversion/api/protocol/version/ProtocolVersion.java), blob fbfb39e9a7f447d15ae793de304ef4c9259731aa.
- [ViaLegacy 3.1.0 legacy registry](https://github.com/ViaVersion/ViaLegacy/blob/v3.1.0/src/main/java/net/raphimc/vialegacy/api/LegacyProtocolVersion.java), blob 7eb179cf081c329cb33542f47d9a49020091e6ad.
- [ViaProxy 3.5.1 supported clients](https://github.com/ViaVersion/ViaProxy/blob/v3.5.1/README.md): 1.6.4 is passthrough only; the additional adapter is not implemented.

| Client release family | Wire protocol | Mandatory concrete client | Route | Status |
|---|---:|---|---|---|
| 1.6.4 | 78 (pre-Netty, distinct protocol family) | 1.6.4 | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.7.2-1.7.5 | 4 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.7.6-1.7.10 | 5 | 1.7.10 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.8.x | 47 | 1.8.9 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9 | 107 | 1.9 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9.1 | 108 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9.2 | 109 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9.3-1.9.4 | 110 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.10.x | 210 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.11 | 315 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.11.1-1.11.2 | 316 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12 | 335 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12.1 | 338 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12.2 | 340 | 1.12.2 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.13 | 393 | 1.13 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.13.1 | 401 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.13.2 | 404 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.14 | 477 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.14.1 | 480 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.14.2 | 485 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.14.3 | 490 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.14.4 | 498 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.15 | 573 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.15.1 | 575 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.15.2 | 578 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.16 | 735 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.16.1 | 736 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.16.2 | 751 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.16.3 | 753 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.16.4-1.16.5 | 754 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.17 | 755 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.17.1 | 756 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.18-1.18.1 | 757 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.18.2 | 758 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19 | 759 | 1.19.0 (= 1.19) | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19.1-1.19.2 | 760 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19.3 | 761 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19.4 | 762 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20-1.20.1 | 763 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.2 | 764 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.3-1.20.4 | 765 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.5-1.20.6 | 766 | 1.20.6 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21-1.21.1 | 767 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.2-1.21.3 | 768 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.4 | 769 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.5 | 770 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.6 | 771 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.7-1.21.8 | 772 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.9-1.21.10 | 773 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.21.11 | 774 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 26.1-26.1.2 | 775 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 26.2 | 776 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 26.3 | 777 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 26.4 | 778 | 26.4 | ViaProxy to selected native Velocity protocol | NOT RUN |
| 26.4.1 | 779 | 26.4.1 | ViaProxy to selected native Velocity protocol | NOT RUN |

## Required suite per family

C01: status/ping and login protocol negotiation; C02: unauthenticated waiting area, direct game admission rejection; C03: registration, bad password rejection and successful login; C04: actual backend world spawn and /help, chat/command handling, movement, block interaction, inventory/container interaction and disconnect; C05: authenticated UUID, original verified client address, valid profile properties and persistence; C06: reconnect and same-account data continuity, and verify no pending session leak; C07: malformed, truncated, oversized and wrong-state packets and timeouts; C08: approved secure ingress and no credential leakage; C09: mixed-version concurrency including 1.6.4 with 26.4/26.4.1, identity isolation; C10: case-specific native game semantics and documented unrepresentable modern features on legacy clients. A disconnect before the password check is not an incorrect-password test pass.

Compare real client-visible behavior with the real Spigot state, not just proxy log lines. For 1.6.4 additionally require packet framing (fragment/coalesce), ping, login, encryption boundary and actual chunk/world rendering, entity and metadata, inventories, chat, movement, dimensions, respawn, disconnect/reconnect, sound and block/item mappings where representable. Unsupported mappings must be explicit; never fake a successful world join. For newer clients, translation limitations remain upstream-dependent. Test the exact client version, dependency hashes, source commit, configuration and actual evidence. All cases remain unexecuted for the new implementation.
