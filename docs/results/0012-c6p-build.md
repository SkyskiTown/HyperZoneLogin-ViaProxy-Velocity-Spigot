# C6P experimental build record (2027-01-02)

Scope: source 4ea64976329884d7022a8d807b7a1c38eebbbb61; actual fixture additions 58386a9a7bd25a0a0e3499aa1e7146a125bba583; console oracle correction 636102aed8b4a2643f3f647a3c2ed3f8ccddf8a7; PAPI parser/observer 422842110802d26b4751db9cf9f6cf724c6b6c9b; explicit PAPI fixture pins ba628631ea0cb4c5b38e41ff537b2e7f7a91b39c. All are own experimental artifacts, not a release or deployment approval. See the separate live result record before relying on them.

## Build and tests

- Verified Java 25, original Spigot 26.4, ViaProxy 3.5.1, two official Velocity candidates 4.4.1/4.4.2, official HZL weekly pinned by existing scripts. Exact PAPI 2.12.3 official release SHA-256 fde03259f5af6938f3c33eeb4d814000a1adabf1d2304ce14970be81f609a437 (size 1,160,690; user supplied copy, checked against official published digest). No third-party JARs committed.
- Core: 38 + 35 + 28 = 101/101 (new signed metadata 28/28), two independent byte-identical local builds. Core public hosted CI confirmed same 101/101 and SHA.
- Velocity: 15 + 19 = 34/34 against each candidate, local and hosted CI, identical same artifact hash across both candidates.
- ViaProxy: 32 + 30 + 24 + 26 + 34 = 146/146. Public hosted CI built twice, byte-identical and identical to local. Both peer suites 21/21 each (42/42).
- Spigot: wire 12/12 on two fresh independent local builds, exact Spigot jar and observer reproduction. PAPI expansion compiled twice against the exact original API + official PAPI; outputs byte-identical. PAPI passive observer is test-only.
- Python original 164/164 local; source fixtures remain present. The initial live oracle failed because wrong Velocity log source, see 0012-c6p-first-oracle.md; not silently reclassified.
- CI runs (same initial source): https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53274913943 (ViaProxy successful), https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53274913903 (Core/Velocity successful). No private Spigot, private runtime inputs, config, credentials, worlds, or test logs uploaded.

## Reproduce locally
Use absolute paths, fresh output directories and exact dependencies specified by scripts. Run scripts/test-forwarding-core.sh with JAVA_HOME, CORE_BUILD_DIR; scripts/test-velocity-admission.sh with JAVA_HOME, VELOCITY_JAR, HZL_JAR, VELOCITY_BUILD_DIR (one for each candidate); viaproxy/build-local.sh JAVA_HOME OFFICIAL_VIAPROXY_JAR FRESH_DIR; scripts/test-spigot-admission.sh with JAVA_HOME, SPIGOT_JAR and SPIGOT_BUILD_DIR; placeholderapi/build-local.sh with JAVA_HOME, PAPI_JAR, SPIGOT_BUILD_DIR, PAPI_BUILD_DIR; placeholderapi/build-probe-local.sh with JAVA_HOME, PAPI_JAR, SPIGOT_BUILD_DIR, PAPI_PROBE_DIR. Compare artifact file bytes and recorded SHA256SUMS in artifacts/*/0012-C6P. Do not install either test observer in production.
