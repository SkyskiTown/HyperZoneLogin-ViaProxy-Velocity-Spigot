# 0012-A — pinned isolated input recovery completed

Local dependency preflight, 2027-01-01. Supersedes only the historical *input availability* blocker documented in [the actual Python regression and prior preflight](0012-a-python-and-live-preflight.md). The 0012-A implementation and tests remain immutable at `6b9946d22a3f70fc3eb02b66d2a95b1747bb86de`.

Original owner's Spigot was recovered from the authorized private file source without extracting or publishing production packages; actual local bytes independently matched the pinned hash and 87,546,707-byte size. The three exact previously published own JARs were restored from [0011-B and earlier artifacts](../../artifacts/) and independently verified. Official assets were fetched directly from the author-controlled exact release URLs already pinned in [dependency review](../DEPENDENCY-REVIEW.md) and [the existing CI script](../../scripts/ci-public-regression.sh), never republished. Every input was rehashed from disk after recovery.

| Exact recovered input | SHA-256 |
|---|---|
| Original spigot-26.4.jar | bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5 |
| Own hzlvps-admission.jar | cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f |
| Own hzlvps-spigot-admission.jar | 5e4f1877b6a01b3e75405cc0d1d4c02bd25ea6a7ecc817cefedc2be16cfefca9 |
| Own hzlvps-legacy-compatibility.jar | 844876cb26b40a52feb6efccf3d7d8544b5b40241933cca340d9f8e0e49636d0 |
| Official ViaProxy-3.5.1.jar | d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c |
| Official Velocity 4.4.1 build 1 | b42e65870c967e066c4ec464fcebfa115658facb676e0cce6077116b094e0b78 |
| Official Velocity 4.4.2 build 1 | 14b79bd5d7fb75217d5933ba5582e41b4dcaf67a16e428c6969970430a214b7d |
| Official HZL 26.W52.2-WEEKLY 12d55c6a (isolated test only) | afea06c47e7c824a8c0323a7b479bc0b5f72c6f7e0de8ecba34fa51a13cbbee3 |
| Official Temurin OpenJDK 25.0.5.1+2 Linux x64 archive | 760f91b22c3efc9bd1b64ff950598231be82928cc807e30691a0e7a2995a62c0 |

JDK archive verified before extraction in isolated scratch, no system-wide changes. Actual commands returned:

```text
openjdk version "25.0.5.1" 2026-11-17 LTS
OpenJDK Runtime Environment Temurin-25.0.5.1+2 (build 25.0.5.1+2-LTS)
OpenJDK 64-Bit Server VM Temurin-25.0.5.1+2 (build 25.0.5.1+2-LTS, mixed mode, sharing)
javac 25.0.5.1
```

HZL runtime cache was rebuilt by the immutable original [prepare_hzl_runtime.py](../../integration/prepare_hzl_runtime.py) (Git blob `0c2f83b81f2d3cf736449bd8d696448929acd73c`) against its hash-verified official JAR's embedded pinned manifest. Actual `HZL_DEPENDENCIES passed=47 failed=0`, exit 0. A subsequent independent `verify_cache` confirmed 47/47 exact hashes and 47 local cache files.

Inputs available in the current isolated scratch; they are **not** persistent GitHub artifacts except our preexisting own JARs. No private file link, runtime input binaries, production credentials, data, logs, or worlds uploaded. No new application source or application binary, real protocol execution or release/deployment claim in this preflight record; the next action is the already committed 0012-A live diagnostic for both stable Velocity candidates.
