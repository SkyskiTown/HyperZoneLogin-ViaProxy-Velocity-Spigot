# C6H — exact library version binding diagnosis PASS; 779 runtime remains blocked

[Predeclared C6H scope](../CHECKPOINT-0012-C6H-VERSION-BINDING.md), exact source commit `0398b381f641144ff7c4ce57c50870f578700a4e`; all 305 immutable source blobs verified, both staged files read back verbatim, exact three official dependency hashes reverified. Standalone Java 25 source-file invocation on local exact authoritative official artifacts, no network, real account, private Spigot, or produced own JAR. Public [protocol run 53152726613](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53152726613) 147/147 independently, separate from these offline library checks.

| Sender protocol | Receiver protocol | Actual outcome, both candidates |
|---:|---:|---|
| 778 | 778 | Match, 6/6 |
| 778 | 779 | Mismatch, 6/6 |
| 779 | 778 | Mismatch, 6/6 |
| 779 | 779 | Match, 6/6 |

All 24/24 predeclared **offline diagnostic** comparisons match expectation; both commands exit 0. The six mismatched comparisons in each direction are expected negative controls (not successful authentication). No keys, digests, salts, raw logs or real credential data published. These checks are not game connections, not counted in the 200/200 prior actual assertions, and hypothetical equal 779 does not prove native 779 support.

## Interpretation

Original exact C6G actual outcomes (both 779->778 candidates) 0/34, 2 failed and 32 blocked, no admission. Static inspected ViaProxy 3.5.1 upstream exchange binds the frontend protocol, while HZL native verification binds the actual receiving protocol (server-side 778); the tested original library implementations reject differences in both directions. With the C6G observed rejection and C6H positive/negative controls, the protocol-version binding mismatch is confirmed as the cause of the specific 779 key exchange rejection. A runtime correction is **not yet implemented/tested**; the independent historic 4.4.2 first config stall is separate.

Next C6I: examine the legitimate public packet-handler creation/session API and/or a compatible officially corrected upstream release. The public handler creation events and `ProxyConnection.getPacketHandlers()` appear in pinned 3.5.1 class API; availability alone does not establish a safe supported intervention. No mutation of global protocol identity, disabled verification, patched upstream artifact, or new trust model. Any actual fix must prove correct per-hop protocol binding through the legitimate encryption state transition, maintain all HZL checks and both negative controls, and repeat C6G 34 selected cases plus C6F native/mixed and C6D/E prior artifact regression as necessary. No production deployment.

## Actual outcomes

### Velocity 4.4.1

Runner exit=0. Actual output:

```text
VERSION_BINDING round=1 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=1 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=1 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=1 sender=779 receiver=779 match=true expected=true
VERSION_BINDING round=2 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=2 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=2 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=2 sender=779 receiver=779 match=true expected=true
VERSION_BINDING round=3 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=3 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=3 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=3 sender=779 receiver=779 match=true expected=true
VERSION_BINDING_RESULT checked=12 failed=0
```

### Velocity 4.4.2

Runner exit=0. Actual output:

```text
VERSION_BINDING round=1 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=1 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=1 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=1 sender=779 receiver=779 match=true expected=true
VERSION_BINDING round=2 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=2 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=2 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=2 sender=779 receiver=779 match=true expected=true
VERSION_BINDING round=3 sender=778 receiver=778 match=true expected=true
VERSION_BINDING round=3 sender=778 receiver=779 match=false expected=false
VERSION_BINDING round=3 sender=779 receiver=778 match=false expected=false
VERSION_BINDING round=3 sender=779 receiver=779 match=true expected=true
VERSION_BINDING_RESULT checked=12 failed=0
```

