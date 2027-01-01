# 0012-B — scoped modern nil-UUID compatibility expansion

**Pre-test source checkpoint.** The [0012-A2 actual observations](results/0012-a2-summary.md) on both Velocity candidates show 5/340/393/759 have the same nil UUID / online request as 47/107, while 766/779 and native 778 already send canonical/offline. No new authenticated family or production claim. Preserve the immutable 0011-B own JAR and all historical results including both failed 0012-A surveys.

Review of the exact official ViaProxy 3.5.1 JAR (`d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c`) via static API inspection and the pinned ViaVersion and ViaLegacy registries from CHECKPOINT-0012-A and CLIENT-PROTOCOL-MATRIX: `ProtocolVersion.getVersionType()`, `isKnown()`, `isSnapshot()`, `getOriginalVersion()` distinguish modern `VersionType.RELEASE` from pre-Netty `RELEASE_INITIAL` and other eras; actual legacy 1.4.2 and modern 1.8 have overlapping numeric 47. Require known, nonsnapshot modern RELEASE on both client and server, exact native server 778, allow only 5/47/107/340/393/759. Check at channel initialization and packet write. Do not change any existing loopback/configuration/login state, canonical provisional profile, name, buffer, duplicate or nonnil preservation rules. Explicitly exclude native 778, 766/779, unsupported versions, pre-Netty, snapshots, all untrusted endpoints and external accounts. Official HZL remains authoritative. Version own GPL component 0.0.2-experimental, no upstream source copied or embedded dependency classes. License and build script unchanged.

## Pre-test integrity

Commit reviewed own source, exact test source, fixture and run definitions on main; compare all Git blob IDs before any test. Java 25 and exact official ViaProxy artifact; same original Spigot, two Velocity candidates, official HZL, own admission JARs and 47 pinned HZL cache libraries reverified. Build using immutable original build script into new empty directory:

```sh
bash viaproxy/build-local.sh "$JDK25" "$VIAPROXY" "$EMPTY_BUILD"
python3 -B -m unittest discover -s integration -p 'test_*.py' -v
```

Require exact final own JAR, build log/assertions, SHA-256 and immutable source reference persisted and read back byte-for-byte from main before a live run. Build a second time into a different directory and compare exact bytes. Do not overwrite the 0011-B artifact.

## Actual corrected wire stage (six independent stacks)

Reuse unchanged 0012-A2 credential-free login frames, group maximum three, no auth responses or credentials. Each group on both candidates is a fresh disposable isolated stack; exact official ViaProxy plus own published artifact. Use the same command in CHECKPOINT-0012-A2, replace script with `integration/probe_login_families_bridge.py`, append `--bridge "$PUBLISHED_OWN_JAR" --bridge-sha "$PUBLISHED_SHA256"`, and select `--group controls|early|late` and a new scratch per execution. Diagnostics only, no gameplay or extra raw trace. Require canonical/offline for every observed record, and exact one plugin marker per targeted protocol only: controls (47,107), early (5,340,393), late (759). No marker for 778/766/779. A missing/ambiguous session blocks later attempts in that group. Any mismatched wire result, missing marker, unexpected normalization or startup failure is FAIL; retain actual output. No security relaxation or HZL guard changes. A valid wire observation alone does not prove waiting play, registration, incorrect/correct password, UUID continuity, world/chunks, help or reconnect.

Separate subsequent checkpoints need the version-specific authenticated client fixture reviewed against pinned codecs, actual each new family auth/gameplay, preserved 47/107 and native regression, bounded lifecycle/cleanup, secure transport/address proof, all other families and pre-Netty design. No deployment.
