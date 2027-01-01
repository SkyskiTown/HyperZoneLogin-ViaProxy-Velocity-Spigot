# 0012-C6B — preregistered no-JDI real 766 phase experiment

Continue [C6A attribution](results/0012-c6a-native-summary.md) and [C6B exact Java build](results/0012-c6b-build.md). Artifact commit `8ed52ca0405ba0ac8f9127383df4cf67d0af7837`: immutable GitHub archive download, own JAR exact 60,689 bytes, SHA-256 `287d9f22f1ffc481e099d6d42cb4fed9e14ee95d33b846d6d0497843a8d3c792`, local cmp verified; existing own 0004 artifact remains control. All original component pins and 47 locked HZL runtime entries unchanged. ViaProxy 0012-B sole protocol translator. No original binary modifications, no external account or public listener, synthetic isolation only. No JDI or bytecode agent for any live case. Existing defaults in Stack and Client766 remain unchanged.

Run local/public offline regression after source publication/readback. Five fresh **sequential** 766 suites: original own Velocity companion 4.4.2 (350 ms actual client reconfiguration acknowledgment latency), then experimental 4.4.1 normal, 4.4.1 350ms, 4.4.2 normal, 4.4.2 350ms. The delay is only at strict frontend's legitimate reconfiguration receipt, never at initial login, no fabricated ACK, no dropped messages, no unknown config packet tolerance; not assume native ACK latency matches frontend if ViaProxy changes timing. A baseline failure is recorded as failure, not counted as a passed case. Control may also pass, since the native race is not inherently deterministic.

Preserve all 12 original C766 real security/gameplay assertions. Additional proof: decode the bounded anonymous-NBT visible chat, exact HZL English registration/success text from original pinned locale (no raw content recorded). Exactly one registration success for registration, none for incorrect password, exactly one login success in real resumed PLAY after correct backend reconfiguration. Require exactly three connections, two reconfigurations, no illegal config dispatch. Experiment marker reconciliation: enabled once, three armed, two starts, two release counts, receipt sum equals held, no fail; delayed ACK needs at least one held message. Markers alone are not proof of delivery. Original bridge markers exactly one enabled and no false normalizations for protocol 766. Public fixture tests cover receipt/marker false positives. Preserve failure/blocked/exit evidence and service shutdown. No family expansion based on single pass; independent 4.4.2 initial login stall remains separately unresolved, and non-766 real regressions remain required before any promotion.

Commands (from workspace, paths pinned as in previous checkpoints):
```sh
python3 -B -m unittest discover -s work/source/integration -p 'test_*.py' -v
# Per selected v, mode, delay, new fresh scratch root; for control use old 0004 own jar.
python3 -B work/source/integration/live_phase_766.py \
  --version "$v" --mode "$mode" --ack-delay-ms "$delay" \
  --spigot work/inputs/spigot-26.4.jar --velocity "work/inputs/velocity-$v-1.jar" \
  --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar \
  --own-velocity "$own" --own-spigot work/inputs/hzlvps-spigot-admission.jar \
  --viaproxy work/inputs/ViaProxy-3.5.1.jar --bridge work/inputs/hzlvps-legacy-compatibility.jar \
  --cache work/runtime-hzl-0007 --java-home work/jdk --scratch "$fresh" \
  --diagnostics --gameplay --allow-isolated-cleartext-synthetic
```
