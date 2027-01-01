# Run 0007-B: failed first real stack launch (Velocity 4.4.1)

Source cd64b8fe350258b156002d4e483112f999a1501c. Six input/dependency checks passed. Velocity exited code 1 because the minimal fixture inherited three default forced-host mappings referencing nonexistent lobby, factions and minigames targets. The harness stopped the still-initializing original Spigot before its readiness could be observed, resulting in a misleading first failure message. This is a fixture configuration failure, not evidence that the unchanged Spigot guard or HZL itself failed. Authentication, world entry and ViaProxy are NOT RUN. The isolated Spigot JVM was terminated (143) during startup; the original jar was not changed. Raw logs remain private.

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
BOOT_RESULT FAIL RuntimeError: BOOT original Spigot guard ready
STOP isolated process exit=1
STOP isolated process exit=143
```

Next source correction explicitly configures only localhost as the test-backend forced host and reports early subprocess failure separately. No security checks are bypassed.
