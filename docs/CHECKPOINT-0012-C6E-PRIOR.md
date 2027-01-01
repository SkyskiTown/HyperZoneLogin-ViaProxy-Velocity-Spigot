# 0012-C6E — revalidate previously successful translated families against new own Velocity

Exact C6B experimental JAR SHA-256 `287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792` remains unchanged, archived verified at 8ed52ca0405ba0ac8f9127383df4cf67d0af7837. Original Spigot 26.4, both pinned official Velocity candidates, HZL weekly, ViaProxy 3.5.1 plus exact 0012-B adapter, all 47 HZL libs remain pinned. No original binary modifications, no new build, no changes to auth, admission, fixture packet dispatch or historical result. The experimental barrier is explicitly enabled only in these private loopback fixture stacks.

Reuse existing complete strict 12-case fixtures for 5, 340, 393, 759 and their exact normalization marker oracles, selecting module explicitly. Three actual login connections, two authorized transitions; require barrier enabled once, armed exactly 3, starts exactly 2, release counts reconcile, no phase failures. No new message claim for older clients. Keep wrong password denial, actual HZL account/profile, original backend join/chunks, Bukkit help, relogin and disconnect. New selection unit test prevents accidental fixture substitution; local/public offline Python regression on immutable source before live.

First batch: 759/4.4.1, 759/4.4.2, 5/4.4.1, 5/4.4.2; separate fresh no-JDI stacks, sequential. If budget allows, separately run 340 and 393 on both official candidates after first batch; otherwise explicitly NOT RUN and preserve scope. Existing old artifact C1–C5 evidence retained; native encrypted-only 778 and actual 47/107 mixed-concurrency regression on this new own artifact still required in independent next checkpoint. No full production/family promotion even if all selected cases pass. Earlier C6B/C6C failures retained, independent initial 4.4.2 configuration stall not declared fixed.

Exact command (workspace; variables family and v; unique new scratch for every run):
```sh
python3 -B work/source/integration/live_phase_regression.py --family "$family" --version "$v" \
  --spigot work/inputs/spigot-26.4.jar --velocity "work/inputs/velocity-$v-1.jar" \
  --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar \
  --own-velocity work/source/artifacts/velocity/0012-C6B/hzlvps-admission.jar \
  --own-spigot work/inputs/hzlvps-spigot-admission.jar --viaproxy work/inputs/ViaProxy-3.5.1.jar \
  --bridge work/inputs/hzlvps-legacy-compatibility.jar --cache work/runtime-hzl-0007 \
  --java-home work/jdk --scratch "$fresh" --diagnostics --gameplay \
  --allow-isolated-cleartext-synthetic
```
