# C6O — offline 1.6.4 selected login/play framing evidence

[Predeclared procedure](../CHECKPOINT-0012-C6O-PRENETTY164-LOGIN-BOUNDARY.md) exact source commit `3890318e38107a65db969de40e9575209f064b1b`, tree `375e3a46b86054046cab11d2d3b03f35d1a59b9f`. Original exact official ViaProxy dependency unchanged. New test code only, no main-source change. Both local clean Java 25 builds exited 0, each **146/146** (112 prior + 34 new). Public GitHub Actions [run 53248476913](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53248476913) job 164899997327 completed success; actual logs independently checked: **146/146 twice**, two independent receiver-cross-check suites **21/21 each**. C6O 34/34 in each build. Local binaries were checked byte-identical to each other AND to previously saved C6N 0.0.4 JAR, exact SHA-256 `d25d83993ccfcb68636f0c611d731735751678c8949da09ad7c5196fbc0c338e`; both public builds show that same digest. The newly tested class is absent from the runtime jar. No additional runtime artifact or release.

Local first build selected case observations (second local and both public builds repeat all 34):

```text
PASS L164-001 exact brand wire before join
PASS L164-002 official old reader agrees brand boundary
PASS L164-003 exact join wire with independently supplied height byte
PASS L164-004 official old reader agrees join boundary
PASS L164-005 signed keepalive clientbound exact
PASS L164-006 official old reader agrees clientbound keepalive
PASS L164-007 signed keepalive serverbound exact
PASS L164-008 official old reader agrees serverbound keepalive
PASS L164-009 explicit distinct height byte preserved, not inferred
PASS L164-010 absent height fails closed
PASS L164-011 invalid height rejected
PASS L164-012 zero expected UUID rejected
PASS L164-013 zero observed UUID rejected
PASS L164-014 mismatched UUID rejected
PASS L164-015 mismatched name rejected
PASS L164-016 no old output before profile observation
PASS L164-017 duplicate profile rejected
PASS L164-018 keepalive before join rejected
PASS L164-019 duplicate join rejected
PASS L164-020 unknown packet rejected not swallowed
PASS L164-021 failed state cannot resume
PASS L164-022 noncanonical frame length rejected
PASS L164-023 coalesced suffix rejected
PASS L164-024 truncated frame rejected
PASS L164-025 unstudied plugin channel rejected
PASS L164-026 malformed UTF-8 rejected
PASS L164-027 plugin payload length mismatch rejected
PASS L164-028 unstudied serverbound packet rejected
PASS L164-029 serverbound extra bytes rejected
PASS L164-030 serverbound keepalive before join rejected
PASS L164-031 oversized or signed frame rejected
PASS L164-032 login success trailing bytes rejected
PASS L164-033 unsupported dimension rejected
PASS L164-034 unsupported game mode rejected
PRENETTY164_LOGIN_BOUNDARY_RESULT passed=34 failed=0 runtime=false
```

Actual old STATUS support remains C6N only; C6O does not implement real old login/gameplay or assert old client accepts brand-before-join, storage/game-state correctness or authentication. The profile observation only compares exact explicit synthetic metadata; the old height byte must be externally provided, never derived from missing wire data. Only the measured packet boundaries and independent synthetic vectors were checked. Unknown packet/state causes terminal rejection, not silent swallow. The complete initial play mapping, old secure ingress and encryption transition, real auth/gameplay and full family gates are still open. Published only code, sanitized observations and test results, no raw logs/authentication data or upstream JARs.
