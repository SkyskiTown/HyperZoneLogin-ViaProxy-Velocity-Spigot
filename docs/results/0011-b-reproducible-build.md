# 0011-B — resumed independent build and byte reproduction

Source `b470d4cc8dbe085dc65a18455373936efa591dd0`, verified immutable source, test and GPL notice blobs; same pinned official ViaProxy SHA-256 and Java Temurin 25.0.5.1+2. Rebuilt in a fresh empty output directory (no classes reused) using the committed build script:

```sh
bash work/source/viaproxy/build-local.sh work/jdk work/inputs/ViaProxy-3.5.1.jar work/rebuild-0011-b
cmp work/rebuild-0011-b/hzlvps-legacy-compatibility.jar work/recovered/hzlvps-legacy-compatibility.jar
```

Java **22/22 pass**; build exit 0; byte comparison exit 0. Reproduced exact remote [artifact](../../artifacts/viaproxy/0011-B/hzlvps-legacy-compatibility.jar) SHA-256 `844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0`, so no duplicate binary is needed. The Log4j format warnings from the standalone test invocation are reproduced; the build and tests still exit successfully. This is reproducibility of this component only, not closure of G2 or full project acceptance.

```text
PASS scope-47
PASS scope-107
PASS scope-other-versions-denied
PASS scope-exact-target
PASS scope-wrong-port
PASS scope-nonloopback
PASS scope-unresolved
PASS configured-numeric-only
2027-01-01T06:49:56.556158971Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T06:49:56.557537162Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 27 in conversion pattern.
2027-01-01T06:49:56.575302978Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T06:49:56.575492960Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 67 in conversion pattern.
2027-01-01T06:49:56.641112181Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T06:49:56.641393619Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 64 in conversion pattern.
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
BUILD_EXIT=0
BYTE_COMPARE_EXIT=0
```
