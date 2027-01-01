# 0009-A — backend status packet timing reproduction

Source `9d057fbc72869247e1e207451d53a23f12dd96ce` read back before run; same pinned original Spigot, HZL weekly, Velocity 4.4.2, own archived admission plugins and Java 25. Command: `python3 -B work/verified0009/integration/live_status_probe.py --version 4.4.2 --diagnostics --backend-debug --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-a`.

Exit 0; 12/12 real status JSON and pong cases passed (4 combined, 4 immediate consecutive writes, 4 delayed). Observer attached and armed, no guard reject/exception breakpoint hit. No binary produced; both JVMs and observer exited cleanly. Prior first-probe EOF did not reproduce here. This establishes that coalescing or omitting a delay is not inherently broken in the tested post-startup condition. Read-only pinned native handshake inspection shows status request can be intentionally ignored if the native server's status object has not yet been initialized, or status disabled. The previous startup anomaly remains unproven; observe native handshake readiness with startup probing before deciding if harness readiness or actual plugin defect. Do not change guard or hide failure.

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
DIAGNOSTIC native network DEBUG enabled in private fixture only
DIAGNOSTIC private JDI observer started
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
PASS STATUS backend combined 1/4 exact status and pong
PASS STATUS backend combined 2/4 exact status and pong
PASS STATUS backend combined 3/4 exact status and pong
PASS STATUS backend combined 4/4 exact status and pong
PASS STATUS backend immediate 1/4 exact status and pong
PASS STATUS backend immediate 2/4 exact status and pong
PASS STATUS backend immediate 3/4 exact status and pong
PASS STATUS backend immediate 4/4 exact status and pong
PASS STATUS backend delayed 1/4 exact status and pong
PASS STATUS backend delayed 2/4 exact status and pong
PASS STATUS backend delayed 3/4 exact status and pong
PASS STATUS backend delayed 4/4 exact status and pong
STATUS_RESULT passed=12 failed=0
STOP isolated process exit=0
STOP isolated process exit=0
STOP private JDI observer exit=0
```
