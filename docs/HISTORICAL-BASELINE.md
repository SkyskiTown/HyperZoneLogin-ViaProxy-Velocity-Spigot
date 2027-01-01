# Historical evidence inventory and regression obligations

**Status:** evidence review only. All implementation and test gates in this new repository remain OPEN. Historical results must never be counted as new passes. The original code is not merged or copied into this new implementation.

## Sources checked

- Historical public project, commit [a9aa1e2](https://github.com/SkyskiTown/Skyski-Velocity-Bridge/tree/a9aa1e2fab6f9d6f1926633b202c939d98cef287): comparison report, original Velocity companion report, upstream Weekly retest, and Velocity 4.4.1/4.4.2 comparison were read.
- Two previously saved owner-private checkpoints were restored from persistent storage and checked as ZIPs. The 0.1.5-dev archive matched its previously recorded SHA-256 `1c691c448c244472e1bf82db76460ee3cfae58d88168d22b8321511aa766c42a`. The 0.1.3-recovery archive restored with SHA-256 `6d4783be11cec7287d5e96c38460346b3e6d6a1b9e23be155fba0e94cd63dbf3`. Do not republish those private archives; retain them as comparison evidence.
- The exact original 0.1.2 ViaProxy compatibility source/artifact was not recovered. 0.1.3 was a reconstructed implementation, not the same bytes. Do not treat a reconstruction as recovered historical source.

## Regression mapping

The following supplements the README requirement IDs. Every row must receive a new design/implementation/test reference or an explicit documented scope decision. Test counts below are historical and may overlap.

| Detailed ID | Historical case / requirement | Evidence and obligation in new project | Parent |
|---|---|---|---|
| R-001 | Start actual original Spigot, status ping, initialize Netty login gate, correct API metadata | Earlier two bridge candidates started; one lacked api-version. Verify clean startup and native Spigot behavior, no unsupported legacy material fallback. | ARCH-01, G2/G4 |
| R-002 | Forwarding payload integrity; valid HMAC, name, UUID, signed texture/properties and original address | Both previously tested candidates passed synthetic valid cases; use exact protocol/version and preserve valid signed properties. | F-03, S-01 |
| R-003 | Invalid HMAC, modified payload, wrong transaction, declined response, invalid IP, mismatched name, unsupported version, nil/mismatched UUID, timeout | Earlier negative tests passed; reimplement strict parser, source/provenance and fail-closed state handling. | S-01/S-02 |
| R-004 | Reject an unconfigured peer before issuing forwarding query | Selected old approach passed, alternate failed to reject one unconfigured loopback peer before query; no proof this led to authenticated admission. Test explicit allowlist and deny before query. | S-01 |
| R-005 | Compression enabled (256) and disabled (-1), correct readiness and actual joins | Historical backend and native authentication comparisons passed; regress both configurations and packet/ACK ordering, not merely process startup. | F-05, S-02 |
| R-006 | Modern Forwarding protocol capability boundary | Historical selected candidate implemented v1; alternate supported v1/v4 and denied v2/v3. Determine actual required protocol support from selected official Velocity/Spigot dependencies; do not automatically copy alternate bridge or claim unsupported modes. Explicitly record the decision. | ARCH-04, S-02 |
| R-007 | HZL waiting area, register, wrong password, correct password and actual main-world admission | RC path was blocked at NanoLimbo configuration; Weekly path passed native 26.4, 26.4.1 and 1.20.6 isolated credential flows. Retest selected official baseline, including direct admission denial before authentication. | F-01/F-02 |
| R-008 | Velocity stable core comparison, native 26.4 and HZL initialization | 4.4.1 and 4.4.2 historical comparisons both passed native 12/12 and former standalone Via stack 23/23. The standalone Via stack is now retired as a deployment candidate, not copied. Compare relevant candidates under current ViaProxy-only architecture; current release versions are not yet pinned. | DEP-02, ARCH-03 |
| R-009 | Legacy waiting-area incompatibility | Former standalone Via combination rejected 1.7.10 and 1.8.9 before authentication with upstream HZLimbo 1.20.2+ requirement. ViaProxy recovery later passed isolated credential flows; use actual upstream authentication rather than bypassing the waiting area or calling a pre-auth disconnect a password-denial pass. | F-01/F-02/F-07 |
| R-010 | Nine-version ordinary mode and /help | 0.1.5-dev 50/50 historical normal-mode checks on 1.7.10, 1.8.9, 1.9, 1.12.2, 1.13, 1.19.0, 1.20.6, 26.4, 26.4.1. Retest actual world join and command dispatcher on each selected client, source addresses and identity. | F-02/F-03/F-05/F-07 |
| R-011 | Ordinary same-account transition across protocols with wrong password case | 0.1.3 passed 1.9 -> 26.4.1 -> 1.7.10 -> 1.20.6, four admissions, identical authenticated UUID and correct IPs. Complete ordinary same-account sequence was not rerun against 0.1.5. New regression must explicitly cover it. | F-04 |
| R-012 | Mixed concurrent registrations in ordinary and encrypted modes | Historical runs used two synthetic clients at once; not a real load or long-running test. Test mixed versions and session isolation, then separately test sustainable concurrent operation. | F-06/G7 |
| R-013 | Frontend encryption challenge and invalid state transitions | 0.1.5 historical encrypted mode (1.20.6, 26.4, 26.4.1) passed 27/27. Reject bad RSA challenge, wrong X25519 integrity value, early options ACK, no key, wrong profile UUID, replay old handshake, legacy downgrade. Validate cryptographic trust and preservation of upstream auth separately. | S-02/S-03 |
| R-014 | Encrypted cross-version same account | 0.1.5 historical 23/23: same account 1.20.6 -> 26.4.1 -> 26.4 -> 1.20.6 plus incorrect password; four successful UUID/IP checks. Reproduce only with confirmed secure ingress design; do not claim anonymous encryption solves active MITM. | F-04/S-03 |
| R-015 | Unsafe frontend startup and direct backend denial | 0.1.4 startup event exception was swallowed and listener bound; 0.1.5 tested exit 78 before bind, one negative startup case. New design must reject invalid configuration before opening the listener, cover other invalid configurations and isolate backend from untrusted networks. | S-01/S-02 |
| R-016 | Forged HAProxy header; source trust; no separate translators | Actual historical forged prefix/direct untrusted backend cases denied; no standalone Via plugins on Velocity or Spigot; original input hashes unchanged. Recheck trusted boundary, physical versus logical addresses, dependency composition and input hashes. | ARCH-02/03, S-01, G2 |
| R-017 | Upstream RC-specific X25519 negotiation and compression options | Older separate experimental companion passed invalid signature, replay, early options ACK and encrypted LOGIN paths, but the RC waiting area was blocked. If the chosen official Weekly/formal version already resolves upstream defects, do not copy unnecessary companion code. Retain tests for the actual supported path. | ARCH-02, DEP-03, S-02 |
| R-018 | Runtime controls: disconnect, reconnect, transfer, plugin disable/removal, pending ticket cleanup and failure behavior | Historical long-running/lifecycle and full gameplay coverage incomplete. Implement and test lifecycle, state cleanup and failure behavior without weakening backend trust. | F-05/F-06, S-02, G7 |

## Historical checkpoint counts (not new test results)

| Revision / run | Passed / cases | Coverage note |
|---|---:|---|
| 0.1.3 initial | 17/17 | Three protocols |
| 0.1.3 expanded legacy | 20/20 | Three additional protocols |
| 0.1.3 expanded modern and ordinary cross-version | 26/26 | Three more plus cross-version account |
| 0.1.4 encrypted | 27/27 | Separate later startup guard failure; not overall approved |
| 0.1.4 ordinary | 15/15 | Two protocols only |
| 0.1.5 unit | 26/26 | Recorded in archival report; historical binary only |
| 0.1.5 normal | 50/50 | Nine concrete protocols |
| 0.1.5 encrypted | 27/27 | Three modern protocols |
| 0.1.5 encrypted cross-version | 23/23 | Same account and negative cases |
| 0.1.5 startup guard | 1/1 | Unsafe HAProxy frontend configuration |

The 0.1.5 reports recorded 127 total passed checks (26 unit plus 101 integration/startup checks), not proof of complete project behavior or production security.

## Known unresolved scope / design constraints

- Real official graphical clients, native full gameplay/bug parity, secure chat, external skin services, Yggdrasil or other real external identity providers, Floodgate, TOTP, account recovery, multi-server switching, runtime removal, long-duration operation and realistic load were unverified or incomplete in historical findings. They require a scope decision and actual evidence if claimed. Do not invent that the user requested additional third-party extensions or install them silently.
- Legacy vanilla offline authentication may lack encryption-only negotiation. Modern anonymous RSA/X25519 encryption is not proof of server identity and does not protect against an active MITM. Secure legacy ingress is an unresolved design requirement, not merely a test issue. No silent plaintext production fallback. Compare genuine account authentication, secure transport with independently authenticated peer, and limitations of unmodified legacy clients before choosing.
- Preserve original client UUID/address without accepting forged user-supplied values. Forwarding metadata by itself is not authentication. Keep production configuration and secrets outside the public repo.
- Existing test jars, version pins and original code are comparison evidence only. Check current formal official releases and author-controlled sources, compatibility, exact artifacts and API licensing before implementation/publication.
- The user previously approved isolated Minecraft test launches under EULA and official prerelease use when no suitable formal HyperZoneLogin exists. No real account credentials, public deployment, new licensing decision, new CI workflow or additional branch is implied.
- G0 is not closed solely by this inventory: complete requirement coverage and unresolved design choices must be reviewed before source implementation.
