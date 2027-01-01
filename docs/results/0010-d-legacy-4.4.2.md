# 0010-D — translated 1.8.9 fails before waiting play, Velocity 4.4.2

Verified source `615856a4ed130a1d3ea13b7b45fc0089cc836057`; Java 25.0.5.1+2, Python 3.12.16, official ViaProxy 3.5.1 and same pinned runtime/own JARs. Actual command:

~~~sh
python3 -B work/verified0010/integration/live_viaproxy_legacy.py --version 4.4.2 --diagnostics --gameplay --java-home work/jdk --spigot work/inputs/spigot-26.4.jar --velocity work/inputs/velocity-4.4.2-1.jar --hzl work/inputs/HyperZoneLogin-26.W52.2-WEEKLY-12d55c6a-all.jar --own-velocity work/velocity4-src.Wp3BbdVR/work/run-0004-a/hzlvps-admission.jar --own-spigot work/spigot5-src.HfKdpqht/work/run-0005-a/hzlvps-spigot-admission.jar --cache work/runtime-hzl-0007 --viaproxy work/inputs/ViaProxy-3.5.1.jar --allow-isolated-cleartext-synthetic --scratch work/live0010-d42 2>&1 | tee work/results0010/live-d42.txt; exit ${PIPESTATUS[0]}
~~~

Actual exit 1; all three JVMs exit 0. Native encrypted registration and original-Spigot world entry succeeded. Both translated protocol-47 login attempts received login disconnect (id 0), zero play logins/chunks; no old credential sent. 1/11 planned assertion passed, 2 failed, 8 blocked. In both attempts the actual ViaProxy logs show `[1.8.x <-> 26.4]`, `Trying to join online mode server`, `The configured target server is in online mode and requires a valid authentication mode.`, `ERROR IN Protocol26_4To26_3 IN REMAP OF LOGIN 0x01->0x01`, and `Caused by: net.raphimc.viaproxy.proxy.util.CloseAndReturn`. The pinned Velocity fixture is explicitly offline, but its modern key exchange is required. The native protocol-778 route through ViaProxy remained successful in 0010-C. Root upstream translation/provider investigation pending; do not set auth mode to an actual external account to force a pass; no authentication or encryption downgrade. 1.9 login and mixed-version results BLOCKED, not tested. No new own JAR or production changes.

~~~text
PASS INPUT original-spigot SHA256=bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5
PASS INPUT official-velocity SHA256=14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d
PASS INPUT official-hzl SHA256=afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3
PASS INPUT own-velocity SHA256=cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f
PASS INPUT own-spigot SHA256=5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9
PASS INPUT locked HZL runtime dependencies
PASS BOOT original Spigot guard ready
PASS BOOT Velocity listener ready
PASS BOOT own Velocity responder enabled
PASS BOOT real HZL offline module and outpre limbo ready
BOOT_STATUS_PENDING attempt=1 EOFError
BOOT_STATUS_PENDING attempt=2 EOFError
BOOT_STATUS_PENDING attempt=3 EOFError
PASS BOOT native status ready attempt=4
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS VIA_BOOT actual loopback status/pong reported_protocol=778
PASS LEG-001 native encrypted account registration establishes identity
FAIL LEG-002 1.8.9 real translated waiting play and no backend admission
LEGACY_END protocol=47 name=FixtureUser state=login closed=True logins=0 chunks=0 respawns=0 keepalives=0 deaths=0
LEGACY_RX_IDS login:0
FAIL LEG-004 1.8.9 reconnect waits for authorization
LEGACY_END protocol=47 name=FixtureUser state=login closed=True logins=0 chunks=0 respawns=0 keepalives=0 deaths=0
LEGACY_RX_IDS login:0
BLOCKED LEG-003 prerequisite not reached
BLOCKED LEG-005 prerequisite not reached
BLOCKED LEG-006 prerequisite not reached
BLOCKED LEG-007 prerequisite not reached
BLOCKED LEG-008 prerequisite not reached
BLOCKED LEG-009 prerequisite not reached
BLOCKED LEG-010 prerequisite not reached
BLOCKED LEG-011 prerequisite not reached
LEGACY_RESULT passed=1 failed=2 blocked=8
STOP ViaProxy isolated process exit=0
STOP isolated process exit=0
STOP isolated process exit=0
~~~
