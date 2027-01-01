# 0011-B — recovered actual Java build and unit results

The interrupted predecessor session had already compiled the original GPL ViaProxy component against pinned official ViaProxy 3.5.1 and executed its Java tests after the source checkpoint. Recovered the actual build output and exact finished JAR without modifying the predecessor workspace. Verified 25 source, test, fixture, license and plan files against Git blob IDs in immutable source commit `b470d4cc8dbe085dc65a18455373936efa591dd0`. The original input JARs were re-hashed and matched the previously documented SHA-256 pins. Java Temurin 25.0.5.1+2; Python 3.12.16 in the resumed workspace.

Build entry point (reconstructed from the preserved source and recovered output paths; original shell transcript not recovered):
```sh
bash work/verified0011/viaproxy/build-local.sh work/jdk work/inputs/ViaProxy-3.5.1.jar work/bridge0011-b
```

The preserved output contains all 22 passing assertions followed by the SHA-256 printed by the final build-script command. No prior shell exit status was recovered. It includes Log4j `ip_redactor` format-specifier warnings during classpath initialization; no test failed. The recovered JAR is 21,088 bytes, valid ZIP, contains only four original component classes, the plugin descriptor, manifest and GPL text. Exact SHA-256 `844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0`. The artifact is archived under [artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar](../../artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar). This record is not live integration evidence. Python 34-case regression and live probe/legacy/native tests of this checkpoint remain pending.

```text
PASS scope-47
PASS scope-107
PASS scope-other-versions-denied
PASS scope-exact-target
PASS scope-wrong-port
PASS scope-nonloopback
PASS scope-unresolved
PASS configured-numeric-only
PASS nil-detected
PASS canonical-preserved
PASS nonnil-preserved
PASS name-mismatch
PASS existing-profile-mismatch
PASS invalid-name
PASS trailing
PASS truncated
PASS noncanonical-length
PASS not-hello
PASS source-unchanged
PASS exact-canonical-uuid
PASS idempotence
PASS no-rewrite-nonnil
LEGACY_HELLO_TESTS 22/22
844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0  hzlvps-legacy-compatibility.jar
```
