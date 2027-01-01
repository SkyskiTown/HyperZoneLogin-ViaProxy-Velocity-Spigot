# Checkpoint 0007: real HZL stack and public regression CI

This source is committed before execution. The public CI uses standard GitHub-hosted
Ubuntu runners, pinned official action commits, exact upstream binary hashes,
Java 25, read-only repository permissions, no production secrets, no private
Spigot, and only original build artifacts and test summaries. Local testing
uses the original authorized Spigot on loopback with an isolated temporary
world and an unrelated synthetic identity. No upstream executable, runtime
dependencies, raw logs, credentials, worlds, or private data are uploaded.

The 47 runtime dependencies are resolved only from Maven Central and checked
against the pinned upstream HZL JAR's embedded SHA-256 list. Actual startup
and real status exchanges are separate from registration, login, authentication
negative cases, world entry and the ViaProxy client path. A successful boot
does not establish these latter properties. The official HZL weekly is a
test-only version unless otherwise approved. No installation in production.
