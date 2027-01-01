# 0007-I — native world diagnostics, first attempt

- Source: `83343acf2a2e84344218bbee760ab3690b65d56e`; Velocity 4.4.2, Spigot 26.4, official HyperZoneLogin weekly, Java 25.
- All six input integrity checks passed. Both isolated processes were shut down with exit 0.
- The diagnostic fixture replaced the backend log configuration with a console-only appender. The captured console stopped reporting around world initialization; readiness was not established by the test harness. The test aborted before the authentication scenarios.
- This is a failed diagnostic attempt, not evidence identifying the cause of the prior post-join disconnect. No AUTH-001–011 result was obtained in this run.
- Correction: use the isolated local file appender and Spigot-compatible console appender name; do not alter the production code or authentication guarantees. Raw native logs are not published.

## Actual sanitized test output

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
DIAGNOSTIC native network DEBUG enabled in private fixture only
STACK_AUTH_RESULT FAIL RuntimeError
STOP isolated process exit=0
STOP isolated process exit=0
```
