# 0012-A2 — isolate the new modern wire observations

**Pre-test checkpoint only.** Both immutable 0012-A live runs failed 6/9; [4.4.1](results/0012-a-live-4.4.1.md) and [4.4.2](results/0012-a-live-4.4.2.md) have archived stdout and independent sanitized log counts. All three controls reproduced on both candidates. Six new protocols reached downstream login hello but all received disconnect; five simultaneous-IP-cap refusals and one rate refusal each run. These are genuine failures, not proof of family-specific incompatibility.

The locked official HZL source revision `12d55c6adaa7bffdcf3c79d377dd427b7e56a7e1` contains:
- `subplugin/safe/src/main/kotlin/icu/h2l/login/safe/listener/PreLoginGuardListener.kt`, blob `c210d27f2862f22cb1b10199d8af8700a848075b`: reserves at OpenPreLoginEvent and releases on DisconnectEvent by channel ID.
- `subplugin/safe/src/main/kotlin/icu/h2l/login/safe/service/IpConcurrentOnlineGuard.kt`, blob `1b18627130eec7bca67989d434b4bb00eaae5928`: per-channel slot accounting with explicit release.
- `subplugin/safe/src/main/kotlin/icu/h2l/login/safe/service/ConnectionRateLimiter.kt`, blob `6aff9698df148f2aa0e123a0e8c419b3bc58a249`: sliding time window.
- `subplugin/safe/src/main/kotlin/icu/h2l/login/safe/config/SafeConfig.kt`, blob `a576e9f05d20935e2e274225061ba60fc9a2e2f5`: defaults 3 concurrent, 8 attempts in 10 seconds.

A pre-auth slot release/lifecycle defect is suspected, not proven; production security policy and upstream binaries must remain unchanged. Isolate fixture observations from state accumulated across nine rapid synthetic prospects. Each invocation starts a fresh, disposable, loopback-only stack with new scratch and unchanged input pins/configuration; at most three probes per group. No new client logic, identity rewriting, extra packet emission, adapter installation, security overrides, credentials, public connections or deployment. The original probe, relay, source and acceptance criteria remain unchanged. Separate lifecycle investigation must remain open even if independent groups pass.

| Group | Protocols | Evidence |
|---|---|---|
| controls | 778, 47, 107 | already reproduced exactly on both candidates by immutable 0012-A, optional repeat |
| early | 5, 340, 393 | real separate live stack per candidate |
| late | 759, 766, 779 | real separate live stack per candidate |

Commit all fixture and tests to main and read back the entire relevant immutable tree before *any* test. Run full Python regression (47 previous + 6 new tests). For the four required live groups, reuse the exact command from CHECKPOINT-0012-A with script replaced by `integration/probe_login_families_isolated.py`, append `--group early` or `--group late`, select the candidate-specific pinned JAR and a new scratch directory for each. Reverify all pinned inputs (including JDK and the 47 cache entries); no dependency changes. Archive each actual run and its exit status even on failure. A valid observation is only the downstream UUID type and first authentication request, never a login, gameplay or release pass. No widening of 0011-B; later authenticated checks and pre-Netty design remain open.
