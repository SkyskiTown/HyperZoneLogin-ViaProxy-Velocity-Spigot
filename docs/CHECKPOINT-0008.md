# Checkpoint 0008 — native play-state disconnect isolation

The 0007-J test established real HZL identity matching and native backend login, yet no backend world chunks. It did not establish a root cause. Keep all previous artifacts and evidence.

Read-only examination of both pinned official Velocity jars confirms the upstream MinecraftDecoder has an opt-in `velocity.packet-decode-logging` JVM property that replaces silent malformed-packet errors with detailed diagnostics. Enable it for the disposable proxy JVM only; unchanged authentication, forwarding, backend guard, third-party binaries and test client. Run the same real 11-case authentication fixture (`integration/live_hzl_auth.py`) with Velocity 4.4.2, Java 25, previous pinned inputs, `--diagnostics` and a fresh loopback scratch directory. Do not publish underlying logs, credentials, worlds, DBs or dependencies. Report exact sanitized failure and independent evidence, not inferred cause. If a problem in a fixture rather than our plugin is identified, fix only that verified problem, persist before testing, then rerun both stable candidates.

No ViaProxy or external account test in this stage. No release or production changes.
