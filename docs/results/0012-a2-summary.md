# 0012-A2 — consolidated actual evidence and next decision

Immutable fixture revision `c415babe4bf0c648cb9cc4d51279bab30e4cbb90`. Unit regression [53/53](0012-a2-python.md); all 23 relevant source/checkpoint/dependency blobs read back and hash-verified before execution. Exact input pins 8/8 and official HZL libraries 47/47 reverified, Temurin 25.0.5.1+2, Python 3.12.16. No own artifact built or changed.

## Preserve the original unsuccessful baseline

[4.4.1](0012-a-live-4.4.1.md) and [4.4.2](0012-a-live-4.4.2.md): 3 PASS, 6 FAIL each, exit 1. Each original control reproduced. Five simultaneous-IP cap refusals and one rate refusal per run interfered with the six new observations. These results remain failures; the intervention is independent disposable fixture isolation (no change to official security configuration). See [0012-A2 scope](../CHECKPOINT-0012-A2.md).

## Independent real observation results

| Protocol | Concrete client format | Downstream UUID | First server authentication request | 4.4.1 | 4.4.2 |
|---|---|---|---|---|---|
| 5 | 1.7.10 | nil | online | observed | observed |
| 340 | 1.12.2 | nil | online | observed | observed |
| 393 | 1.13 | nil | online | observed | observed |
| 759 | 1.19.0 | nil | online | observed | observed |
| 766 | 1.20.6 | canonical | offline | observed | observed |
| 779 | 26.4.1 | canonical | offline | observed | observed |

| Velocity | Group | Actual wire observation | Process exit | IP cap / rate refusal | UUID exception markers |
|---|---|---:|---:|---|---:|
| 4.4.1 | [early](0012-a2-live-4.4.1-early.md) | 3/3 | 0 | 0 / 0 | 3 |
| 4.4.1 | [late](0012-a2-live-4.4.1-late.md) | 3/3 | 0 | 0 / 0 | 1 |
| 4.4.2 | [early](0012-a2-live-4.4.2-early.md) | 3/3 | 0 | 0 / 0 | 3 |
| 4.4.2 | [late](0012-a2-live-4.4.2-late.md) | 3/3 | 0 | 0 / 0 | 1 |

**12/12 complete pre-auth wire observations; 0 failed, 0 blocked.** All twelve server process stops across four isolated stacks exit 0. This means the observed UUID/request pair was classified, not that the authentication succeeded. The three controls 778/47/107 passed in the original failed runs on both candidates, and were intentionally not repeated in A2. This is not a release or full protocol-family pass.

## Next checkpoint 0012-B (planned only)

- Review expanding only the numeric allowlist of the existing original, isolated 0011-B ViaProxy component to the independently evidenced 5/340/393/759 alongside 47/107. No need to modify 766/779 or native 778 based on this observation. Review *framing/version type* as well as numeric ID; pre-Netty 47 must remain excluded. Preserve existing explicit loopback scope, first login-state packet, verified existing canonical provisional identity, name validation and preservation of nonnil UUIDs. No change to HZL authority, forwarding, credentials, authentication decision, external accounts or production.
- Prior to testing, publish reviewed source, negative unit tests, exact dependency pins, run fixtures and safe configurations to main. Compile/build Java 25, archive and read back exact own artifact before running it. Compare actual read-only wire observations with A2, then observe real authenticated login, bad password rejection, waiting/Spigot admission, correct UUID, world/chunks, /help and reconnect on each new protocol. Extend synthetic packets only after reviewing pinned codecs; do not treat an observed offline request as login success. Preserve 47/107 and native controls; repeat both Velocity candidates. Keep 766/779 unmodified but test their actual authentication/game behavior separately.
- Investigate pre-auth slot cleanup separately under the untouched guard policy, including genuine session closure and bounded reconnect/concurrency. Isolation shows policy interference can be avoided in independent test cases; does not prove a leak or correct lifecycle. No reduction of guard settings.
- All graphical-client, external-account, secure ingress, original client address, full 67-family and pre-Netty acceptance remain open. Pre-Netty framing and extension design remain separate. No deployment or formal release authorized.

No code changes or 0012-B test performed in this checkpoint.
