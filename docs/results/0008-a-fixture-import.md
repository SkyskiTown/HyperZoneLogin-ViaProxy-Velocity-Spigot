# 0008-A — fixture import failure

Source `b86b94351fb49e9c047e3a26b5ac74ca0ed5f3bc` verified remotely; invocation aborted before any Java process, input, or authentication test ran. The locally reconstructed test directory omitted the already committed `integration/prepare_hzl_runtime.py` module. The missing module is a harness preparation error, not evidence of plugin failure or a new source defect. No binary produced. All 11 auth cases NOT RUN. Exact invocation was:

```sh
python3 -B work/verified0008/integration/live_hzl_auth.py --version 4.4.2 --diagnostics --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0008-a
```

Actual outcome: Python exited 1 with `ModuleNotFoundError: No module named 'prepare_hzl_runtime'`. Correction: fetch that existing module from the same immutable checkpoint, compare its Git blob SHA, then run again in the unused scratch directory. No upstream or plugin code change is required.
