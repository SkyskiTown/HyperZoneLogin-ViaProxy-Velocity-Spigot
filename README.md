# HyperZoneLogin-ViaProxy-Velocity-Spigot

Independent compatibility bridge project for HyperZoneLogin, ViaProxy, Velocity and Spigot. Not affiliated with the upstream projects.

**Status: checkpoint 0012-C4 — exact own 0012-B 0.0.2-experimental ViaProxy artifact, 18/18 corrected/preserved wire observations, prior Java 32/32 and latest Python 99/99. Both Velocity 4.4.1/4.4.2 actual successful narrow authenticated/gameplay tests: C1 56/56 native+47/107, C2A 24/24 1.12.2 (340), C3 24/24 1.13 (393), C4 24/24 1.7.10 (5); C4 harness exits and all six component stops 0. Real synthetic registration, rejection, same-account correct password/reconnect, original Spigot joins/chunks, Bukkit help and backend disconnect. Six families have selected authenticated gameplay evidence; 759/766/779 remain pre-auth wire only. No complete family accepted; full mixed/cross-version, complete gameplay, original address, secure ingress, pre-Netty and lifecycle remain open. Not deployable.**

## Requirements baseline

| ID | Requirement |
|---|---|
| ARCH-01 | Spigot remains the actual game backend, initially the original user-built 26.4; do not replace it with another server core. |
| ARCH-02 | HyperZoneLogin remains the authentication authority on Velocity. Do not modify upstream binaries/source or bypass authentication. |
| ARCH-03 | ViaProxy is the sole protocol translator. No standalone ViaVersion, ViaBackwards or ViaRewind on Velocity or Spigot; ViaProxy embedded translators are allowed. |
| ARCH-04 | Design our own bridge and necessary compatibility components from scratch. No competing bridge variants; retain previous project history as read-only evidence. |
| ARCH-05 | Java 25 build and actual isolated integration tests; exact dependency versions, author sources and hashes. |
| F-01 | Unauthenticated clients stay in the login/waiting area and cannot enter the backend world. |
| F-02 | Register, reject incorrect passwords, accept correct passwords; confirm actual authenticated Spigot admission. |
| F-03 | Preserve authenticated UUID and legitimate original client address across proxy hops; reject unverified identity/address claims. |
| F-04 | Same account across client versions retains identity and data; incorrect passwords still fail across versions. |
| F-05 | Preserve ordinary Spigot gameplay and command interaction (including actual /help), reconnect, transfer, disconnect and cleanup. |
| F-06 | Simultaneous mixed-version logins without session or identity leakage; validate concurrency and lifecycle. |
| F-07 | Minimum supported client target: Minecraft Java Edition 1.0 (the first full release, not Alpha/Beta), through the selected 26.4/26.4.1 targets. Retain all earlier mandatory fixtures and add 1.0: 1.0, 1.6.4, 1.7.10, 1.8.9, 1.9, 1.12.2, 1.13, 1.19.0, 1.20.6, 26.4, 26.4.1. Test every distinct released client protocol family in the matrix (67 from current official registries), document patch aliases, exact actual releases tested and any unverified versions. The 13 pre-Netty families from 1.0 through 1.6.4 require a new integrated ViaProxy adapter; 1.0 and 1.6.4 are both mandatory, not optional fallbacks. No claim of complete coverage based only on eleven concrete fixtures. |
| S-01 | Reject direct untrusted backend connections, forged forwarding metadata, invalid signatures, replay and malformed traffic; never expose trusted forwarding listeners publicly. |
| S-02 | Fail closed on unsafe configuration, unsupported protocol, failed handshake, invalid keys, premature ACK and failed authentication. |
| S-03 | No silent plaintext downgrade or trust in anonymous encryption as server authentication. Investigate secure transport constraints for legacy clients; obtain a decision on a supported security model rather than weaken standards to pass tests. |
| S-04 | Never commit production credentials, internal server details, user data, third-party binaries, worlds, logs or databases. |
| S-05 | Validate actual external account flows only with authorized test accounts. Synthetic accounts do not prove external provider behavior. |
| DEP-01 | Latest compatible official formal plugin release; GitHub preferred unless a newer compatible official formal release exists elsewhere. Verify author, source, compatibility and SHA-256. |
| DEP-02 | Velocity core need not be latest; select compatible stable version through documented comparison. |
| DEP-03 | Official HZL weekly/RC only in authorized isolated tests if no formal release supports 26.4; never silently deploy prerelease. |
| DEV-01 | Original repositories and artifacts remain unchanged. Historical requirements and tests are reference evidence, not proof of the new build. No claim that missing original bytes were recovered. |
| DEV-02 | Only main branch. Owner expressly authorized standard GitHub-hosted Actions for this public repository; no paid runners, private-repository builds, new development branches, production changes or formal release without explicit approval. |
| DEV-03 | Every test-code submission and implementation checkpoint: commit complete reviewed own source, actual test source/fixtures, build scripts, dependency pins, safe configuration templates and a checkpoint identifier to GitHub before starting the corresponding test. After testing, persist the exact reviewed own JAR (if produced), SHA-256, commands, environment, sanitized actual results including failures, and link to the tested source commit. Verify the remote commit and bytes at both stages; do not rely solely on temporary storage or overwrite earlier checkpoints. |
| DEV-04 | Clean-checkout reproducible build; requirements-to-design/code/test traceability; correct root design/implementation/management defects, not merely add acceptance tests. |
| DEV-05 | Confirm compatible per-component licenses before publishing new code; prior approval for a separate component does not automatically apply to all new modules. |

## Verification gates

Every gate starts OPEN. Historical tests are not counted as passes for this new implementation.

| Gate | Required evidence | Status |
|---|---|---|
| G0 | Historical requirements and coverage inventory, open questions, requirement IDs mapped to design, code and tests | OPEN |
| G1 | Architecture, threat model, protocol constraints, trust boundaries and failure behavior | OPEN |
| G2 | Complete reviewed code, dependency integrity, clean checkout build and exact artifact hashes | OPEN |
| G3 | Unit tests, negative tests and abnormal inputs | OPEN |
| G4 | Real isolated Java 25 Spigot + Velocity + HZL + ViaProxy authentication/world admission and game interaction | OPEN |
| G5 | 1.0 minimum; all eleven mandatory concrete client versions, all 67 protocol families in the current inventory including 13 pre-Netty families; same-account cross-version and mixed-version parallel regression, all historical applicable behaviors | OPEN |
| G6 | Invalid keys, replay, forged address/identity/metadata, bypass, unsafe startup, downgrade, credential exposure and authenticated secure transport | OPEN |
| G7 | Reconnect, disconnect, cleanup, stable long-running and concurrent operation; real client and authorized account checks suited to claims | OPEN |
| G8 | Verified remote source/build artifact/test evidence and reproducible build, with all failures and limits reported | OPEN |
| G9 | All mandatory requirements pass, security and licensing reviewed, explicit release approval | NOT AUTHORIZED |

## Open decisions

- Cross-check all historical requirements and test evidence, including blocked/failed cases, before design or code. The baseline is not yet proof of complete coverage.
- Determine supported secure legacy ingress and identity model. An offline legacy vanilla client may not support modern encryption-only negotiation; modern anonymous encryption does not provide trusted server identity or resistance to active MITM. No insecure public fallback.
- Reverify official release candidates and API compatibility before selecting dependencies; document exact inputs.
- Owner approved per-component licenses on 2027-01-01; see [LICENSE.md](LICENSE.md). Verify direct external dependencies before adding API integrations.
- Define actual graphical-client, external authorized test-account, load and duration acceptance thresholds before making corresponding claims.

## Persistence and development rules

1. Requirements and architecture first; do not write code against an unverified/incomplete requirement list. Checkpoint 0001 is a narrowly scoped independent wire-format parser and connection-local state machine; full architecture and admission gates remain open.
2. **Mandatory per-test checkpoint:** before running a new or revised test, commit all corresponding reviewed source, test code, safe fixtures/configuration, dependency lock and build/run definitions to this repository on `main`, using `[skip ci]` for result-only commits; authorized public CI must verify the immutable checked-out commit before tests. Confirm the remote commit and read back the committed files. Test against that exact revision; never silently edit the tested source. For every test run, preserve a unique run record with the tested commit SHA, exact commands/environment, case-level actual results (PASS, FAIL, BLOCKED, NOT RUN), reviewed own JAR if built and SHA-256, or explicit reason for absent build. Commit/read back results and artifacts promptly, before proceeding to another revision. A later bug fix creates a new checkpoint; keep failed tests and historical versions traceable. Never commit secrets, raw logs, personal data or third-party binaries. If safe publication is blocked by license, credentials or access, stop and resolve the blocker instead of testing an unpersisted revision or publishing restricted content. Existing historical artifacts must not be overwritten or deleted.
3. Disposable Java 25 local integration tests, subject to the owner's isolated EULA approval; standard public GitHub Actions may run core/API regression without private original Spigot or production data. Never use production secrets or data; exclude dependencies, raw logs, worlds and databases.
4. Record actual results, failures, exact inputs, reproducible commands and untested scope. A test count is not complete project acceptance.
5. Use authorized standard public GitHub Actions where suitable, never rely on expiring artifacts as the sole record. No paid runner, private-repository builds, extra branch, formal release or production change without explicit approval. Stop if safe persistence or essential requirements cannot be verified.

## Implementation checkpoints

- [0001 — independent forwarding core, pre-test scope and evidence](docs/CHECKPOINT-0001.md); [failed compilation record](docs/results/0001-run-a.md).
- [0002 — test compilation correction, pre-test checkpoint](docs/CHECKPOINT-0002.md). The library is not a game plugin; it must not be deployed as one.

- [0003 — one-use admission challenge/response, pre-test checkpoint](docs/CHECKPOINT-0003.md). No actual game integration yet.

- [0004 — actual Velocity HZL companion source, pre-test checkpoint](docs/CHECKPOINT-0004.md). Not deployable; backend and client adapters remain open.

- [0005 — actual Spigot backend guard, pre-test checkpoint](docs/CHECKPOINT-0005.md). [0003 core actual results](docs/results/0003-run-a.md), [0004 Velocity 4.4.1](docs/results/0004-velocity-4.4.1-run-a.md), [0004 Velocity 4.4.2](docs/results/0004-velocity-4.4.2-run-b.md). No real HZL chain or legacy adapters completed.

- [0006 — authorize only the fictional isolated fixture in native whitelist](docs/CHECKPOINT-0006.md); [0005 real wire results](docs/results/0005-spigot-wire-run-a.md), [0005 first real socket run — native whitelist refusal](docs/results/0005-spigot-live-run-b.md).

- [0007 — public CI and real stack plan](docs/0007-live-stack-plan.md); [CI 103/103, all 47 runtime dependencies verified](docs/results/0007-a-ci-dependencies.md); [permanent CI archive](artifacts/ci/0007/public-regression-0007.zip); [first launch failure](docs/results/0007-b-failed-start.md); [real startup / status failure](docs/results/0007-c-startup-status.md); [4.4.1 native attempt](docs/results/0007-d-auth-4.4.1.md), [4.4.2 native attempt](docs/results/0007-e-auth-4.4.2.md), [26.4 encryption request diagnosis](docs/results/0007-f-encryption-probe.md). Not ready for deployment.

  - Actual encrypted client results: [4.4.1: 7/9](docs/results/0007-g-encrypted-auth-4.4.1.md) and [4.4.2: 7/9](docs/results/0007-h-encrypted-auth-4.4.2.md). Both cases of sustained world entry failed even though native login/join occurred; do not treat backend admission as complete world/game compatibility.

  - [First native diagnostic fixture failure](docs/results/0007-i-world-diagnostic.md); [corrected diagnostic on 4.4.2: 9/11](docs/results/0007-j-native-world-diagnostic-4.4.2.md). Both new checks confirm native backend UUID matching and reset of failed-login count on correct authentication. Both world cases still fail due to an immediate disconnect; precise root cause remains open. No ViaProxy/legacy/production compatibility claim.

- [0008 — native play-state diagnosis](docs/CHECKPOINT-0008.md); [initial fixture import failure](docs/results/0008-a-fixture-import.md), [upstream decoder diagnostic and prematurely reported world pass](docs/results/0008-b-upstream-decode-diagnostic.md), [proxy exception trace](docs/results/0008-c-connection-trace.md), [confirmed native teleport decode failure / guard rejection](docs/results/0008-d-backend-trace.md).
  - [First teleport fixture correction: 9/9 unit cases](docs/results/0008-e-teleport-unit.md); initial relative-pose failures [4.4.1](docs/results/0008-e-live-4.4.1-first.md), [4.4.2](docs/results/0008-e-live-4.4.2-first.md). Corrected synthetic initial pose [10/10 unit cases](docs/results/0008-f-teleport-unit.md).
  - **Real native auth and world entry: [4.4.1 — 11/11](docs/results/0008-f-live-4.4.1.md), [4.4.2 — 11/11](docs/results/0008-f-live-4.4.2.md)**. Full native teleport replies, identity, registered and reconnect world entry, wrong-password denial and failure-counter reset; sustained four seconds with real backend chunks. Both overall harness exits remain 1 due to first direct Spigot status EOF and delayed status success. No changes to own or official plugin binaries; no claim of ViaProxy, external provider, full gameplay, security or production acceptance.


- **0009 — native startup readiness + real concurrent gameplay:** [status timing diagnosis](docs/results/0009-a-status-timing.md), [native startup diagnosis](docs/results/0009-b-native-startup.md), [teleport regression](docs/results/0009-c-teleport-regression.md), [normal-difficulty failure 15/17 — Slime deaths](docs/results/0009-c-concurrent-gameplay.md), [15/15 unit regressions](docs/results/0009-d-liveness-regression.md), [exact run commands](docs/results/0009-execution-manifest.md). Controlled peaceful isolated rerun: [Velocity 4.4.1 — 17/17, exit 0](docs/results/0009-d-live-4.4.1.md), [Velocity 4.4.2 — 17/17, exit 0](docs/results/0009-d-live-4.4.2.md), each also 12/12 status and 3/3 wire. No changes to application JARs; both exact remote original own admission JARs byte-reverified. Next: integrate the one permitted translator ViaProxy and authenticate translated clients using the same guard/identity invariants, then pre-Netty adapter, mixed-version and survival/respawn tests. No gate closed by these narrow results.


- **0010 — first actual ViaProxy integration:** [checkpoint](docs/CHECKPOINT-0010.md), [15/15 unit regression](docs/results/0010-a-unit.md), [CLI compression threshold failure](docs/results/0010-a-live-4.4.2-first.md), CLI numeric version parsing failures [4.4.1](docs/results/0010-b-live-4.4.1.md) / [4.4.2](docs/results/0010-b-live-4.4.2.md); [successful YAML listener-only preflight](docs/results/0010-c-preflight.md). Full actual native route [4.4.1 — 17/17 + 10/10 status](docs/results/0010-c-live-4.4.1.md), [4.4.2 — 17/17 + 10/10 status](docs/results/0010-c-live-4.4.2.md), both exit 0. Explicit limited synthetic cleartext mode, no production relaxation. [0010-D legacy fixture source scope](docs/CHECKPOINT-0010-D.md), [23/23 unit regression](docs/results/0010-d-unit.md). Actual 1.8.9 login failures: [4.4.1](docs/results/0010-d-legacy-4.4.1.md), [4.4.2](docs/results/0010-d-legacy-4.4.2.md); each 1 passed (native prerequisite), 2 failed, 8 blocked, exit 1. Protocol 1.9 not reached. [0010-E — actual HZL UUID exception and candidate missing-UUID translation root diagnosis](docs/results/0010-e-legacy-root-diagnosis.md). Next: verify the translated UUID and authentication request on a real connection, implement our own narrowly scoped ViaProxy compatibility component if confirmed, then re-test both candidates. All full gates remain open.


- **0011-A/B — real missing-UUID diagnosis and first isolated adapter:** [0011-A plan](docs/CHECKPOINT-0011-A.md), [34/34 original Python regressions](docs/results/0011-a-unit.md), actual pre-fix wire results [4.4.1](docs/results/0011-a-wire-4.4.1.md) / [4.4.2](docs/results/0011-a-wire-4.4.2.md); [0011-B pre-test source scope](docs/CHECKPOINT-0011-B.md). [Recovered actual Java build 22/22](docs/results/0011-b-build-recovered.md), [34/34 resumed Python](docs/results/0011-b-python-resume.md), [exact JAR artifact](artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar), [independent byte-identical rebuild 22/22](docs/results/0011-b-reproducible-build.md). Actual wire correction [4.4.1](docs/results/0011-b-probe-4.4.1.md) / [4.4.2](docs/results/0011-b-probe-4.4.2.md), real translated mixed legacy auth and gameplay [4.4.1 — 11/11](docs/results/0011-b-legacy-4.4.1.md) / [4.4.2 — 11/11](docs/results/0011-b-legacy-4.4.2.md), native regression [4.4.1 — 17/17 + 10/10 status + 3/3 wire](docs/results/0011-b-native-4.4.1.md) / [4.4.2 — 17/17 + 10/10 status + 3/3 wire](docs/results/0011-b-native-4.4.2.md). All six runs exit 0, all staged outputs read back; no production acceptance. [Next checkpoint scope and stop conditions](docs/0012-next-scope.md).


- **0012-A — additional modern family wire diagnostic fixture:** [scope](docs/CHECKPOINT-0012-A.md), [47/47 unit regression and original input blocker](docs/results/0012-a-python-and-live-preflight.md), [input recovery](docs/results/0012-a-input-recovery.md). Actual unmodified wire surveys [4.4.1 — 3/9](docs/results/0012-a-live-4.4.1.md) / [4.4.2 — 3/9](docs/results/0012-a-live-4.4.2.md) both exit 1; original three controls reproduced, all six new probes disconnected under HZL policy interference. Preserved as failed runs.

- **0012-A2 — independent synthetic pre-auth observation:** [scope](docs/CHECKPOINT-0012-A2.md), [53/53 regression](docs/results/0012-a2-python.md), [4.4.1 early](docs/results/0012-a2-live-4.4.1-early.md) / [late](docs/results/0012-a2-live-4.4.1-late.md), [4.4.2 early](docs/results/0012-a2-live-4.4.2-early.md) / [late](docs/results/0012-a2-live-4.4.2-late.md); 12/12 wire observations, four exits 0, unchanged security policy. [Consolidated results and planned 0012-B](docs/results/0012-a2-summary.md). No adapter expansion or new family authentication/gameplay claimed; lifecycle defect remains suspected, not established.

- **0012-B — narrowly scoped modern UUID correction:** [pre-test source](docs/CHECKPOINT-0012-B.md), [actual Java 32/32 + Python 59/59 and reproducible build](docs/results/0012-b-build.md), [exact new JAR](artifacts/viaproxy/0012-B/hzlvps-legacy-compatibility.jar), [actual consolidated wire evidence 18/18 and next 0012-C](docs/results/0012-b-summary.md). Six corrected/preserved live wire groups on both Velocity candidates, all exit 0; 5/340/393/759 now canonical/offline, 47/107 wire regression retained, 766/778/779 untouched. No authentication or gameplay rerun of new artifact in this checkpoint.

- **0012-C1 — authenticated regression of new component:** [pre-test scope](docs/CHECKPOINT-0012-C1.md), [actual 56/56 auth/gameplay summary](docs/results/0012-c1-summary.md), [4.4.1 legacy](docs/results/0012-c1-live-4.4.1-legacy.md) / [native](docs/results/0012-c1-live-4.4.1-native.md), [4.4.2 legacy](docs/results/0012-c1-live-4.4.2-legacy.md) / [native](docs/results/0012-c1-live-4.4.2-native.md). Exact new artifact reverified, all four exits 0, 20 status and 6 wire prerequisites also pass. Next: actual new 340 fixture. All complete family suites and release gates remain open.

- **0012-C2/C2A — actual first new 340 authentication:** [new fixture scope](docs/CHECKPOINT-0012-C2.md), [71/71 initial Python](docs/results/0012-c2-python.md), [preserved initial live failures](docs/results/0012-c2-initial-summary.md), [signed teleport fixture correction](docs/CHECKPOINT-0012-C2A.md), [72/72 regression](docs/results/0012-c2a-python.md), [4.4.1 actual 12/12](docs/results/0012-c2a-live-4.4.1.md) / [4.4.2 actual 12/12](docs/results/0012-c2a-live-4.4.2.md); [consolidated evidence and next 393](docs/results/0012-c2a-summary.md). No application binary change; both fresh stacks exit 0. No full family suite or secure ingress accepted.
- **0012-C3 — actual new 393 authentication:** [pre-test source](docs/CHECKPOINT-0012-C3.md), [84/84 Python regression](docs/results/0012-c3-python.md), [4.4.1 actual 12/12](docs/results/0012-c3-live-4.4.1.md) / [4.4.2 actual 12/12](docs/results/0012-c3-live-4.4.2.md), [consolidated 24/24 evidence and next 5](docs/results/0012-c3-summary.md). Exact unchanged own 0012-B JAR, three 393 normalizations and two signed negative teleport IDs per candidate, no optional query received, both exits 0. No full family suite or secure ingress accepted.
- **0012-C4 — actual new protocol 5 authentication:** [pre-test source](docs/CHECKPOINT-0012-C4.md), [99/99 Python regression and recovered pinned inputs](docs/results/0012-c4-python.txt), [4.4.1 actual 12/12](docs/results/0012-c4-live-4.4.1.md) / [4.4.2 actual 12/12](docs/results/0012-c4-live-4.4.2.md), [consolidated 24/24 evidence and next 759](docs/results/0012-c4-summary.md). Same exact original components and unchanged own 0012-B JAR; exact three protocol-5 normalizations per candidate, no rejected hello, both exits 0. Protocol 5 uses uncompressed Netty outer framing, signed 32-bit keepalive and eye/feet position receipts; bounded compressed chunk parsing. No complete family suite or secure ingress accepted.
