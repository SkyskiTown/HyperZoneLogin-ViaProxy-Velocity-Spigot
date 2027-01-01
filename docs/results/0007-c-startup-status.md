# Run 0007-C: real Velocity 4.4.1 + official HZL + original Spigot startup

Source 0b934be4a07c6961dbac75352d063c6a53fc274b. Preliminary actual server startup: four distinct readiness checks passed, six input checks passed. HZL SQLite initialized, official offline module and outpre listener loaded, safe module enabled, external Yggdrasil/skin/Floodgate disabled. Spigot installed the guard before accept and completed startup. The original backend status request unexpectedly got EOF; proxy status and waiting listener wire test were not reached in this attempt, and real auth was not run. Both JVMs shut down cleanly. This status issue is open, not counted as a pass. The next test separates status probes from authentication; the isolated whitelist is restricted to the fixture's deterministic original and HZL-generated UUIDs, not disabled. No original/upstream jars altered or published. Partial HZL config generated schema warnings and original Spigot produced upstream version/discovery/world-generator warnings, all private.

```text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
BOOT_RESULT FAIL EOFError: 
STOP isolated process exit=0
STOP isolated process exit=0
```
