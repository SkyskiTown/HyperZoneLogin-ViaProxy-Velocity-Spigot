# Client protocol inventory and acceptance matrix

**Status: partial isolated protocol evidence (0011-B through 0012-C6O); nine modern families with selected auth/gameplay evidence historically on exact C6J+C6I, four of those individually reverified on C6J+C6N (5,47,107,779), two additional status-only families (4 and old 78), no full family acceptance.** Updated on 2027-01-01 after owner confirmed Minecraft 1.0 as the minimum full-release client. Derived from the official ViaVersion 5.13.2 registry included by ViaProxy 3.5.1, plus thirteen pre-Netty release protocol families (1.0–1.6.4) identified by ViaLegacy 3.1.0. This is 67 distinct protocol families (54 modern + 13 legacy), not 67 verified clients. A numeric ID can occur in different protocol families (e.g., legacy 1.4.2 and modern 1.8.x both use 47); distinguish framing and version type. All ten previous mandatory concrete installations remain mandatory, plus 1.0. Where a range covers multiple releases, initially run the specified mandatory version or a representative released client, then record actual patch verification separately, especially if packet behavior differs. No snapshots, Bedrock, April Fools or pre-1.0 versions are implied.

Sources:
- [ViaProxy 3.5.1 build manifest](https://github.com/ViaVersion/ViaProxy/blob/v3.5.1/build.gradle), blob d7e812747d5664e7fcf073a4c69b16638cf8cda1.
- [ViaVersion 5.13.2 protocol registry](https://github.com/ViaVersion/ViaVersion/blob/5.13.2/api/src/main/java/com/viaversion/viaversion/api/protocol/version/ProtocolVersion.java), blob fbfb39e9a7f447d15ae793de304ef4c9259731aa.
- [ViaLegacy 3.1.0 legacy registry](https://github.com/ViaVersion/ViaLegacy/blob/v3.1.0/src/main/java/net/raphimc/vialegacy/api/LegacyProtocolVersion.java), blob 7eb179cf081c329cb33542f47d9a49020091e6ad.
- [ViaProxy 3.5.1 supported clients](https://github.com/ViaVersion/ViaProxy/blob/v3.5.1/README.md): 1.0–1.6.4 are passthrough only; the additional integrated adapter is not implemented.

| Client release family | Wire protocol | Mandatory concrete client | Route | Status |
|---|---:|---|---|---|
| 1.0.0-1.0.1 | 22 (pre-Netty) | 1.0 (1.0.0) | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.1 | 23 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.2.1-1.2.3 | 28 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.2.4-1.2.5 | 29 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.3.1-1.3.2 | 39 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.4.2 | 47 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.4.4-1.4.5 | 49 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.4.6-1.4.7 | 51 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.5-1.5.1 | 60 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.5.2 | 61 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.6.1 | 73 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.6.2 | 74 (pre-Netty) | Representative released client; patch aliases tracked separately | New adapter inside ViaProxy; cannot use passthrough | BLOCKED: adapter required |
| 1.6.4 | 78 (pre-Netty) | 1.6.4 | New adapter inside ViaProxy; cannot use passthrough | PARTIAL STATUS ONLY: real C6N exact 17/17 status/security checks each candidate; login deliberately rejected, game/auth adapter BLOCKED |
| 1.7.2-1.7.5 | 4 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | PARTIAL: 1.7.2 status/pong only |
| 1.7.6-1.7.10 | 5 | 1.7.10 | ViaProxy to selected native Velocity protocol | PARTIAL: C6N 12/12 each candidate (1.7.10) repeated on exact C6J+C6N with real old STATUS enabled; historical C6K preserved; full suite open |
| 1.8.x | 47 | 1.8.9 | ViaProxy to selected native Velocity protocol | PARTIAL: C6N repeated mixed 47/107 11/11 each candidate on exact C6J+C6N artifacts with real old STATUS enabled; historical C6K preserved; 1.8.9 same-account UUID and actual 45s concurrent 1.9 peer; full suite open |
| 1.9 | 107 | 1.9 | ViaProxy to selected native Velocity protocol | PARTIAL: C6N repeated mixed 47/107 11/11 each candidate on exact C6J+C6N artifacts with real old STATUS enabled; historical C6K preserved; 1.9 distinct peer and actual 45s concurrent 1.8.9 client; full suite open |
| 1.9.1 | 108 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9.2 | 109 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.9.3-1.9.4 | 110 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.10.x | 210 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.11 | 315 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.11.1-1.11.2 | 316 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12 | 335 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12.1 | 338 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.12.2 | 340 | 1.12.2 | ViaProxy to selected native Velocity protocol | PARTIAL: C6K 12/12 each candidate (1.12.2) on exact C6J+C6I artifacts; full suite open |
| 1.13 | 393 | 1.13 | ViaProxy to selected native Velocity protocol | PARTIAL: C6K 12/12 each candidate (1.13) on exact C6J+C6I artifacts; full suite open |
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
| 1.19 | 759 | 1.19.0 (= 1.19) | ViaProxy to selected native Velocity protocol | PARTIAL: C6K 12/12 each candidate (1.19.0) on exact C6J+C6I artifacts; signed chat and full suite open |
| 1.19.1-1.19.2 | 760 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19.3 | 761 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.19.4 | 762 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20-1.20.1 | 763 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.2 | 764 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.3-1.20.4 | 765 | Representative released client; patch aliases tracked separately | ViaProxy to selected native Velocity protocol | NOT RUN |
| 1.20.5-1.20.6 | 766 | 1.20.6 only | ViaProxy to selected native Velocity protocol | PARTIAL: C6K 12/12 per run across both candidates, normal and 350 ms delay, 48/48 exact C6J+C6I artifacts; correct receipt after reconfiguration, historical first-start stall still open; full suite open |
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
| 26.4 | 778 | 26.4 | ViaProxy to selected native Velocity protocol | PARTIAL: C6K 17/17 each candidate (26.4 native) on exact C6J+C6I artifacts; status/wire and encrypted-only refusal, 45s shared world; full suite open |
| 26.4.1 | 779 | 26.4.1 | ViaProxy to selected native Velocity protocol | PARTIAL: C6N repeated actual 17/17 each candidate on exact C6J+C6N with real old STATUS enabled; exact receipt/phase/bridge/keys PASS, 8/8 encrypted hop confirmation. Historical C6J early-held evidence and C6G/C6I failures retained; full suite open |

## Required suite per family

C01: status/ping and login protocol negotiation; C02: unauthenticated waiting area, direct game admission rejection; C03: registration, bad password rejection and successful login; C04: actual backend world spawn and /help, chat/command handling, movement, block interaction, inventory/container interaction and disconnect; C05: authenticated UUID, original verified client address, valid profile properties and persistence; C06: reconnect and same-account data continuity, and verify no pending session leak; C07: malformed, truncated, oversized and wrong-state packets and timeouts; C08: approved secure ingress and no credential leakage; C09: mixed-version concurrency including 1.0 and 1.6.4 with 26.4/26.4.1, identity isolation; C10: case-specific native game semantics and documented unrepresentable modern features on legacy clients. A disconnect before the password check is not an incorrect-password test pass.

Compare real client-visible behavior with the real Spigot state, not just proxy log lines. For each 1.0–1.6.4 family additionally require packet framing (fragment/coalesce), ping, login, encryption boundary and actual chunk/world rendering, entity and metadata, inventories, chat, movement, dimensions, respawn, disconnect/reconnect, sound and block/item mappings where representable. Specifically test the pre-Netty framing classifier, overlapping numeric IDs, each era's authentication capability and the verified protected transport even where native encryption is absent. Prioritize 1.6.4 for the first adapter proof, then extend backward to 1.0 without dropping any previous case. Unsupported mappings must be explicit; never fake a successful world join. For newer clients, translation limitations remain upstream-dependent. Test the exact client version, dependency hashes, source commit, configuration and actual evidence. No complete family acceptance yet. Status-only and synthetic protocol authentication/gameplay are explicitly distinct from installed graphical client, complete C01–C10, secure transport, original-address proof and other required cases.


## 0011-B linked actual evidence

All selected status checks passed on both candidates: [4.4.1](results/0011-b-native-4.4.1.md), [4.4.2](results/0011-b-native-4.4.2.md). Actual synthetic legacy protocol auth/world/concurrency: [4.4.1](results/0011-b-legacy-4.4.1.md), [4.4.2](results/0011-b-legacy-4.4.2.md). The adapter only normalizes 47/107 -> 778 in explicit isolated loopback fixture scope; pre-Netty 47 (1.4.2) is not included. Do not mark any alias or family fully tested based on shared packet IDs, status or the synthetic client fixture. 13 pre-Netty families remain blocked on the integrated adapter. Of 67 families, 3 have narrow synthetic login/gameplay evidence, 7 additional families have status-only evidence, and 57 have no such 0011-B evidence (including 13 blocked pre-Netty). These categories do not imply any of the 67 complete C01–C10 suites has passed.


## 0012-A2 actual evidence (both candidates)

[Consolidated results](results/0012-a2-summary.md). Six new modern families have real pre-auth wire observations through official unmodified ViaProxy, 12/12 total across 4.4.1 and 4.4.2, after failed original surveys (retained). This advances six previously status-only families to pre-auth wire evidence, not C01–C10 acceptance. 3 families have narrow prior actual synthetic auth/gameplay evidence, 6 additional families have pre-auth wire only plus status, 1 further family has status-only evidence, and 57 have none of these prior narrow results (including 13 pre-Netty families blocked on adapter). No full family suite has passed. No change to 0011-B adapter; 5/340/393/759 need targeted compatibility review, 766/779 no UUID normalization indicated. All original client address, secure ingress, real client, external-provider and full suite requirements remain open.


## 0012-B actual post-fix evidence (both candidates)

[Consolidated source/artifact and results](results/0012-b-summary.md). Original 0.0.2-experimental component restricts modern release type, only explicit 5/47/107/340/393/759 -> 778 loopback scope. 18/18 corrected/preserved pre-auth wire observations, six exits 0, exact normalizations, no normalization of 766/778/779. For 47/107/778, 0011-B auth/gameplay results refer to the previous artifact; 0012-B reverified their wire behavior only. No new family obtained full authentication/gameplay evidence; previous 3 narrow auth/gameplay + 6 pre-auth + 1 status-only + 57 not covered categories remain unchanged. All 67 complete family suites remain open.


## 0012-C1 authenticated regression (both candidates)

[Actual consolidated C1 evidence](results/0012-c1-summary.md). The previously narrow authenticated 47/107 and 778 evidence was repeated using exact 0012-B own artifact with 56/56 actual authentication/gameplay assertions, 20 status and 6 wire prerequisites, four exit 0. No additional family obtained authentication evidence; categories unchanged. No full family suite passed. 340 next.


## 0012-C2A 1.12.2 actual authenticated results

[Consolidated evidence](results/0012-c2a-summary.md), 12/12 actual selected authentication/gameplay cases on each Velocity candidate using same 0012-B own artifact, both exit 0. Initial C2 errors on restricted signed teleport ID range archived; correct full signed VarInt fixture accepted actual negative IDs in both new runs. Current evidence categories: four narrow auth/gameplay (47,107,340,778), five other modern pre-auth+status (5,393,759,766,779), one status-only (4), 57 other uncovered/blocked families. No complete C01-C10 suite accepted. 340 mixed cross-version continuity and concurrency, graphical client/complete semantics, original address, secure ingress and lifecycle remain open. Next family 393.

## 0012-C3 1.13 actual authenticated results
[Consolidated evidence](results/0012-c3-summary.md), 12/12 actual selected authentication/gameplay cases on each Velocity candidate with exact unchanged own 0012-B artifact, both exit 0; two legitimate negative signed teleport IDs and exactly three 393 normalization markers each; optional login query refusal unit-tested but no actual query occurred. Current exact evidence categories: five narrow auth/gameplay (47,107,340,393,778), four other modern pre-auth+status (5,759,766,779), one status-only (4), 57 other uncovered/blocked families. No complete C01–C10 suite accepted. Cross-version same-account/mixed concurrency, graphical clients/full gameplay, original address, secure ingress, lifecycle and pre-Netty remain open. Next family 5 (1.7.10).

## 0012-C4 1.7.10 actual authenticated results
[Consolidated evidence](results/0012-c4-summary.md), 12/12 actual selected authentication/gameplay cases on each Velocity candidate with exact unchanged 0012-B own artifact, both exit 0. Exact three protocol-5 normalization markers each, zero rejections or additional protocol normalizations. Actual uncompressed protocol framing, signed 32-bit keepalive, position+stance replies, and nonempty chunk receipt. Six narrow auth/gameplay families (5,47,107,340,393,778), three other modern pre-auth+status (759,766,779), one status-only (4), 57 other uncovered/blocked families. Zero complete C01–C10 suites accepted. Next family 759 (1.19.0).

## 0012-C5 1.19.0 actual authenticated results
[Consolidated evidence](results/0012-c5-summary.md), 12/12 actual selected authentication/gameplay cases on each Velocity candidate with exact unchanged own 0012-B artifact, both exit 0. Exactly three 759 normalizations and two negative teleport IDs each; no optional query received. Actual binary profile, compression, synthetic unsigned command framing, system chat and chunk packet receipt. Seven narrow auth/gameplay families (5,47,107,340,393,759,778), two other modern pre-auth+status (766,779), one status-only (4), 57 other uncovered/blocked families. Zero complete C01–C10 suites accepted. Next family 766 (1.20.6).

## 0012-C6 1.20.6 attempted authenticated results (NOT ACCEPTED)
[First outcomes](results/0012-c6-first-summary.md); [4.4.1 repeat](results/0012-c6-repeat-4.4.1.md); [4.4.2 repeat](results/0012-c6-repeat-4.4.2.md). Exact unchanged adapter, no normalization or rejection. Seven previously dual-candidate narrow auth/gameplay families (5,47,107,340,393,759,778), one attempted partial auth/gameplay family (766), one pre-auth plus status (779), one status-only (4), 57 other uncovered/blocked families. Zero complete C01–C10 suites accepted. Repeat results do not overwrite the first failures. [Consolidated evidence](results/0012-c6-summary.md): native clientbound input 125 is already out of phase at CONFIGURATION; exact sender attribution and 4.4.2 first-start stall remain open.

## 0012-C6D/E new experimental phase artifact

[C6D exact actual success receipt](results/0012-c6d-summary.md); [C6E first batch](results/0012-c6e-first-summary.md) and [second batch](results/0012-c6e-second-summary.md). Original selected cases 144/144 across 12 fresh stacks on the exact C6B own phase artifact; protocol 766 four runs with both ACK delays (correct-login success received in resumed PLAY), 5/340/393/759 two each. Historical prior phase and receipt failures remain in repository, separate initial 4.4.2 config stall open.

## 0012-C6F prior native and mixed real regression

[C6F exact results](results/0012-c6f-summary.md): 56/56 original selected actual assertions (failed=0, blocked=0). C6D/E/F combined 200/200 original selected assertions on exact C6B own phase artifact, 16/16 runner and 48/48 service exits zero. Eight narrow auth/gameplay families (5,47,107,340,393,759,766,778), one pre-auth+status (779), one status-only (4), 57 other uncovered/blocked (including 13 pre-Netty). Zero complete C01–C10 suites accepted; general same-account cross-version/mixed concurrency, graphical/complete gameplay, secure ingress, original address, lifecycle and pre-Netty remain open; prior mixed and native narrow scenarios do not satisfy all requirements.

## 0012-C6G protocol 779 selected actual regression
[Exact C6G results](results/0012-c6g-summary.md): 0/34 original selected actual assertions, failed=2, blocked=32. Not accepted; nine-family target not achieved. Both candidate outcomes preserved. Zero complete C01–C10 suites; historical failures retained, initial configuration stall and generalized compatibility/security/lifecycle remain open.

## 0012-C6H 779 version-binding diagnosis (offline)
[Exact actual offline results](results/0012-c6h-version-binding.md): 24/24 expected library comparisons using exact official ViaProxy and both Velocity candidates, matching protocol pairs match; differing pairs correctly reject. Confirms C6G rejected exchange cause; no runtime fix or new actual 779 pass. C6D/E/F narrow actual 200/200 unchanged, 8 selected families on experimental artifact; 779 remains blocked, full suites zero.

## 0012-C6I 779 actual key-binding correction
[Exact C6I results](results/0012-c6i-779-summary.md): original actual 34/34 with both candidates completing actual authentication and 45s shared world. 8/8 encrypted hop confirmations; only 1/2 full selected scenarios accepted due to exact visible receipt timing on 4.4.2. Do not count as full family acceptance. Prior eight families tested on old bridge, C6I regression open. All complete suites open.

[C6I selected native/mixed regression](results/0012-c6i-regression-summary.md): 56/56 original, four full selected cases. 47/107/778 reverified on C6I bridge + C6B phase; 5/6 total C6I scenarios with 90/90 original assertions (one mandatory receipt gate failed). Other previous families remain tied to earlier artifacts. C6J new phase JAR not yet live accepted.

## 0012-C6J dual-candidate selected 779 actual receipt regression
[Exact C6J results and next handoff](results/0012-c6j-779-summary.md): 34/34 original, exact receipt timing and phase/bridge/keys all pass, 4.4.2 genuine early capture/release. Nine families now have narrow real evidence across distinct pinned artifacts; only protocol 779 on C6J+C6I exact pair at this checkpoint. Prior eight families must be retested on C6J. No complete family acceptance. Full 67-family evidence, earliest pre-Netty clients, original address, secure ingress, graphical/complete gameplay, mixed continuity, prior first-start stall, external auth and lifecycle remain open.

## 0012-C6K complete previous selected live regression on exact C6J+C6I pair
[C6K actual consolidated results](results/0012-c6k-summary.md): 200/200 original selected actual assertions (failed=0, blocked=0), 16/16 whole selected scenarios and 48/48 service exits zero. C6J+C6K combined 234/234 selected actual assertions on identical exact own phase/bridge and original core pair, 18/18 selected scenarios; nine modern families (5,47,107,340,393,759,766,778,779). One additional status-only (4), 57 other uncovered/blocked; zero complete C01–C10, no graphical clients or production. Preserve all original failed attempts. Independent first-start stall, complete families, original address, secure ingress, external auth and generalized lifecycle/mixed concurrency remain open.

## 0012-C6M 1.6.4 test-only boundary proof
[Actual offline proof](results/0012-c6m-prenetty164.md): 24/24 new groups; original 62/62 + peer 42/42 on exact unchanged C6I runtime JAR. No live network hook, old response mapping, or authenticated connection. All 13 pre-Netty families remain blocked, including mandatory 1.0 and 1.6.4.

## 0012-C6L separate first-start configuration observations
[Actual five-probe summary](results/0012-c6l-summary.md): 5/5 strict first-configuration observations on exact C6J+C6I pair, including three 4.4.2 immediate, one 3000 ms 4.4.2 control, one 4.4.1 immediate control. Historical empty-config stall not reproduced; no root cause or fix demonstrated. No passwords or admission, no addition to the 234 auth/gameplay count, no new family acceptance.

## 0012-C6N actual 1.6.4 STATUS-only evidence
[Exact actual dual-candidate results](results/0012-c6n-status-summary.md): 34/34 declared status/security checks; 2/2 whole scenarios, 8/8 total service exits zero, exact genuine original backend status observed before outgoing old UTF-16 response, native 778 reported, no old login/auth/world admission and no fake status on backend loss. First new genuine pre-Netty status-only family on experimental C6N own bridge; 9 previous narrow auth/gameplay families on prior exact C6J+C6I; 2 additional status-only (4, old 78), 56 other uncovered/blocked. All 13 pre-Netty game/auth families still blocked; full 67 suites zero. New artifact selected modern real regression recorded separately below.

## 0012-C6N selected modern revalidation on exact C6J+C6N pair
[Actual selected modern regression](results/0012-c6n-regression-summary.md): 80/80 repeated original assertions, 6/6 complete scenarios, 18/18 services exit zero, all six separate genuine old status preconditions and marker gates pass. Protocols 5, 47, 107, 779 reverified on exact new pair; other five families and remaining 154/234 selected assertions still tied to prior C6J+C6I. No double count, no old login or full family acceptance.

## 0012-C6O offline selected login/play frame boundaries
[Actual local and public CI results](results/0012-c6o-prenetty164-login-boundary.md): 34/34 new checks per build; 146/146 total twice locally and twice publicly, peer 42/42 public, exact C6N runtime JAR unchanged. Independently supplied synthetic old height, matching metadata, selected brand/join/keepalive exact boundaries, rejects unknown packet/state. No runtime old login, no authentication, no old client/world claim; all 13 pre-Netty auth/gameplay families blocked. No family count change.
