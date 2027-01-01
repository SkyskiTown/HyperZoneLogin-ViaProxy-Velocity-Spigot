# 0009-B — reproduced native status-readiness transition

Exact source `19729f7fb7b3bd5cef2a5f8b92968fd212159552`, read back before run, unchanged pinned artifacts, Velocity 4.4.2, Java 25. Command: `python3 -B work/verified0009/integration/live_status_probe.py --version 4.4.2 --diagnostics --backend-debug --observe-startup --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --scratch work/live0009-b`.

Exit 0, 12/12 post-startup status/pong probes passed; startup probes recorded 425 refused TCP connects and one timeout before readiness. JDI confirmed status absent at the first two native status handshake entries and execution of the exact native status-ignore branch at bytecode 158. The live status reference had become present when inspected at the ignore branch: readiness changed concurrently during the early handshake. Pinned native bytecode loads a status snapshot before evaluating repliesToStatus and null snapshot. Test fixture has enable-status=true. Later twelve status entries showed status present and all passed. No guard reject or exception hit. This is positive evidence of a native readiness transition and intentional early rejection, not a requirement to alter the official core or guard. The previous harness's log-based Done barrier can precede the actual native status barrier. Fix the *test startup readiness* by requiring an actual protocol-778 status response on loopback before declaring readiness; record pre-ready EOF/refusal explicitly, bounded timeout, and keep independent post-ready probes strict. Do not silently override post-ready failures. No new JAR produced.

## Sanitized read-only diagnostic observations
```text
ARM native status-ignore bci=158
NATIVE_STATUS_ENTRY status=absent
NATIVE_STATUS_ENTRY status=absent
NATIVE_STATUS_IGNORED status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
NATIVE_STATUS_ENTRY status=present
```

## Actual test result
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
STARTUP probe not ready TimeoutError
STARTUP_RESULT pre-ready refused=425 observations=TimeoutError elapsed=37.85s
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
