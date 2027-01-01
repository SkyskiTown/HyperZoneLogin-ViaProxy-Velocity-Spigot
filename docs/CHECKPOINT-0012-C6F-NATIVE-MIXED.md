# 0012-C6F — preregistered C1 native/mixed prior regression on new exact phase artifact

After C6E previous-family regression, independently rerun historical C1 native and 47/107 actual tests with the **same** published C6B own Velocity experimental artifact (SHA-256 `287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792`, original build `739f987af7b203fff04eaf6ce46650f229bd835e`, archived byte-identically in `8ed52ca0405ba0ac8f9127383df4cf67d0af7837`) and original 0012-B bridge pin. Fixed official input pins, original private Spigot 26.4, Java 25 and 47 verified runtime libraries unchanged. New source contains only isolated regression orchestration and marker-oracle unit tests; no application binary or prior fixture modifications. Experimental phase companion default off, explicitly enabled for these disposable loopback stacks. No production, external accounts, real credentials, upstream edits, or authentication policy changes.

Reuse the actual original `live_viaproxy_legacy.run` (11 assertions) and `live_hzl_auth.run_auth` (17 assertions) without change. Require actual same-account native-to-47 continuity, rejection, mixed 47/107 distinct identities/world/help, 45 seconds of concurrent keepalive and peer exit; for native, same original 3 wire prerequisites, 10 status/pong checks, encrypted-only negative refusal control on isolated frontend, two native players and 45 seconds of concurrent keepalive and peer exit. No raw traces or secret material published.

Before original auth paths, verify phase is enabled once but no auth reconfiguration/held/released/failure. The native frontend negative control may or may not reach native prelogin (0 or 1 arm), but may not become authenticated, acquire a credential/profile, cause backend join, or start a phase transition. Measure that arm count separately, with a bounded 1s settle after closing. Then each original scenario must establish **four** subsequent actual connections, exactly **three** authorized native reconfiguration starts/releases, held/released counts reconcile, zero failures. Original mixed bridge exactly 47 x2 / 107 x1 and no other normalization; native no normalization. Exact single enabled guard and no rejected marker. New offline oracle tests cover unexpected protocol, missing/extra phase activity and negative-control handling.

Publish source and exact pre-run scope, immutable readback, local/public protocol CI; then four fresh sequential isolated stacks, no debugger. Order legacy/4.4.1, legacy/4.4.2, native/4.4.1, native/4.4.2. Capture original case counts, phase and bridge, prerequisites, shutdown and actual elapsed concurrent durations even if failures or blocked. Do not retroactively change expected values, do not claim full compatibility. Historic old-artifact C1 results kept separate.

```sh
python3 -B work/source/integration/live_phase_native_mixed.py --scenario "$scenario" --version "$v" \
 --spigot work/inputs/spigot-26.4.jar --velocity "work/inputs/velocity-$v-1.jar" \
 --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar \
 --own-velocity work/source/artifacts/velocity/0012-C6B/hzlvps-admission.jar \
 --own-spigot work/inputs/hzlvps-spigot-admission.jar --viaproxy work/inputs/ViaProxy-3.5.1.jar \
 --bridge work/inputs/hzlvps-legacy-compatibility.jar --cache work/runtime-hzl-0007 \
 --java-home work/jdk --scratch "$fresh" --diagnostics --gameplay \
 --allow-isolated-cleartext-synthetic
```

After both scenarios on both candidates, continue 779 actual isolated auth/gameplay only after a separate fixture/codec source review and pre-test commit. Earlier initial 4.4.2 configuration stall remains separately unresolved; broad same-account and mixed-version scenarios, complete family gates, secure ingress, original client address, pre-Netty and lifecycle remain open.
