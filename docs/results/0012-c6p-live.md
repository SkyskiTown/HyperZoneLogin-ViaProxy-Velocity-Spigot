# C6P actual isolated stack — preserved results (2027-01-02)

Test only, not released or production-deployable. Exact own builds and hashes in [build record](0012-c6p-build.md). Source 4ea64976329884d7022a8d807b7a1c38eebbbb61, initial fixture 58386a9a7bd25a0a0e3499aa1e7146a125bba583, corrected console oracle 636102aed8b4a2643f3f647a3c2ed3f8ccddf8a7; PAPI parser tests 422842110802d26b4751db9cf9f6cf724c6b6c9b, pins ba628631ea0cb4c5b38e41ff537b2e7f7a91b39c. Original Spigot 26.4, HZL, real ViaProxy/Velocity candidates with loopback synthetic wire clients and temporary synthetic accounts; not graphical game clients or real external authentication accounts.

Each case preserves the exact original auth/gameplay/phase/bridge/security oracle separately from the added version/PAPI oracle. First failed result retained without reclassification; fresh 4.4.1 PAPI run is separate. Different protocol aliases do not prove exact patch versions.

## 4.4.1 protocol 5 (initial oracle failure retained)

```text
AUTH_5_RESULT passed=12 failed=0 blocked=0
C6K_PRIOR_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early=True
C6P_VERSION_RESULT mode=good observed=[(5, 2)] expected=[(5, 2)] unknown=0 expected_unknown=0 front_observed=3 front_verified=0 backend_bound=0 exact=False
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=1
```

## 4.4.1 protocol 5 wrong key

```text
AUTH_5_RESULT passed=12 failed=0 blocked=0
C6K_PRIOR_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early=True
C6P_VERSION_RESULT mode=wrong observed=[] expected=[] unknown=2 expected_unknown=2 front_observed=3 front_verified=0 backend_bound=0 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.1 protocol 779

```text
AUTH_RESULT passed=17 failed=0 blocked=0
C6J_LIVE_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early_consistent=True
C6P_VERSION_RESULT mode=good observed=[(779, 3)] expected=[(779, 3)] unknown=0 expected_unknown=0 front_observed=4 front_verified=4 backend_bound=3 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.1 mixed protocols 47/107

```text
LEGACY_RESULT passed=11 failed=0 blocked=0
C6J_LIVE_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early_consistent=True
C6P_VERSION_RESULT mode=good observed=[(47, 1), (107, 1)] expected=[(47, 1), (107, 1)] unknown=1 expected_unknown=1 front_observed=3 front_verified=3 backend_bound=2 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.2 protocol 5

```text
AUTH_5_RESULT passed=12 failed=0 blocked=0
C6K_PRIOR_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early=True
C6P_VERSION_RESULT mode=good observed=[(5, 2)] expected=[(5, 2)] unknown=0 expected_unknown=0 front_observed=3 front_verified=3 backend_bound=2 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.2 mixed protocols 47/107

```text
LEGACY_RESULT passed=11 failed=0 blocked=0
C6J_LIVE_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early_consistent=True
C6P_VERSION_RESULT mode=good observed=[(47, 1), (107, 1)] expected=[(47, 1), (107, 1)] unknown=1 expected_unknown=1 front_observed=3 front_verified=3 backend_bound=2 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.2 protocol 779

```text
AUTH_RESULT passed=17 failed=0 blocked=0
C6J_LIVE_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early_consistent=True
C6P_VERSION_RESULT mode=good observed=[(779, 3)] expected=[(779, 3)] unknown=0 expected_unknown=0 front_observed=4 front_verified=4 backend_bound=3 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_RUN_EXIT=0
```

## 4.4.1 PAPI protocol 5

```text
AUTH_5_RESULT passed=12 failed=0 blocked=0
C6K_PRIOR_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early=True
C6P_VERSION_RESULT mode=good observed=[(5, 2)] expected=[(5, 2)] unknown=0 expected_unknown=0 front_observed=3 front_verified=3 backend_bound=2 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_PAPI_RESULT observed=[('1.7.6-1.7.10|5|26.4', 2)] expected=[('1.7.6-1.7.10|5|26.4', 2)] startup=1 stale_good=2 stale_bad=0 exact=True
C6P_PAPI_RUN_EXIT=0
```

## 4.4.2 PAPI mixed protocols 47/107

```text
LEGACY_RESULT passed=11 failed=0 blocked=0
C6J_LIVE_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early_consistent=True
C6P_VERSION_RESULT mode=good observed=[(47, 1), (107, 1)] expected=[(47, 1), (107, 1)] unknown=1 expected_unknown=1 front_observed=3 front_verified=3 backend_bound=2 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_PAPI_RESULT observed=[('1.8.x|47|26.4', 1), ('1.9|107|26.4', 1), ('unknown|unknown|unknown', 1)] expected=[('1.8.x|47|26.4', 1), ('1.9|107|26.4', 1), ('unknown|unknown|unknown', 1)] startup=1 stale_good=3 stale_bad=0 exact=True
C6P_PAPI_RUN_EXIT=0
```

## 4.4.1 PAPI protocol 5 wrong key

```text
AUTH_5_RESULT passed=12 failed=0 blocked=0
C6K_PRIOR_RESULT prerequisites=True original=True receipt=True phase=True bridge=True keys=True early=True
C6P_VERSION_RESULT mode=wrong observed=[] expected=[] unknown=2 expected_unknown=2 front_observed=3 front_verified=0 backend_bound=0 exact=True
C6P_OLD_STATUS_RESULT exact=True
C6P_PAPI_RESULT observed=[('unknown|unknown|unknown', 2)] expected=[('unknown|unknown|unknown', 2)] startup=1 stale_good=2 stale_bad=0 exact=True
C6P_PAPI_RUN_EXIT=0
```

## Scope and unresolved gates

- Completed cases: 10; exit 0: 9; preserved exit nonzero: 1. Six independent good-key selected scenarios (one each of 5, mixed 47/107 and 779 on both Velocity candidates, counting 4.4.1 PAPI protocol 5 as that candidate’s selected case): original 80/80 auth/gameplay assertions, exact added metadata and old STATUS controls 6/6. Three PAPI scenarios: 7/7 exact genuine joined-player substitutions, 7/7 stale-object unknown after quit, 3/3 startup null/unsupported checks, all expected exact; four known values and three unknown values (one direct native control and two wrong-key admissions). Direct backend metadata observed 26.4.1 for 779 on both candidates (three real joins each). Additional two wrong-key cases each original 12/12 unchanged, supplemental metadata unknown. Extra mixed PAPI scenario original 11/11. Repeated assertions not new protocol-family coverage.
- PAPI observer joins are independent real string substitutions on the actual Spigot Player, and stale values are queried after actual quit. Wrong key yields unknown, not synthetic version values, while original admission still follows authentication. Direct native connection without verified ViaProxy metadata yields unknown.
- Existing original 1.6.4 STATUS control was checked in each completed experiment. Original 13 pre-Netty auth/game families remain blocked; 67-family full acceptance remains zero. Actual PAPI modern 779 parse not tested in this selection; native 779 metadata tested separately. Full session/load/security and external account gates open; no deploy authorization.
- MC–TG–MSN downstream source read only; no Suite Next edits, no official releases, no production actions.
- Raw logs, worlds, private files, credentials and external original dependency binaries are excluded. Only summarized fixture assertions and own artifacts are archived.

## Commands

Use integration/live_c6p_version.py or integration/live_c6p_papi.py with --key-mode good/wrong, --driver prior --family 5 --ack-delay-ms 0 or --driver hop --scenario legacy/779, --version 4.4.1/4.4.2, --spigot, --velocity, --hzl, --own-velocity, --own-spigot, --viaproxy, --bridge, --cache, --java-home, --scratch (fresh private directory), --diagnostics --gameplay --allow-isolated-cleartext-synthetic. PAPI additionally requires --papi-jar (official pinned dependency), --papi-expansion and --papi-observer (exact own JARs), --observer-sha 6410f918be53c4d59c08bbb5dab03217099f937edc8bee318305d02076614e3d. All exact hashes checked by the fixture and original scripts. See separate build record.
