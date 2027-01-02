# C6L — first-configuration cold-start diagnostic, independent of receipt timing

[Predeclared procedure](../CHECKPOINT-0012-C6L-COLDSTART.md), exact source `1cf9a4276710bebb97072a80fda5504f97639fc1` read back before test. Original historical first 4.4.2 failure retained; no original timeout change, no auth commands, no private raw logs. Exact C6J+C6I+0005 artifacts. Local and [public Python fixture tests](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53242581431) 159/159; job 164881075487 actual log confirmed both original and new tests.

**5/5 concluded; 5/5 strict observed completions; historical empty-config stall reproduced=0; other failed observations=0; probe not reached=0; not yet concluded=0.**

| Fresh first-connection scenario | Outcome | Runner exit | Three service exits |
|---|---|---|---|
| [4.4.2-immediate-1](0012-c6l-4.4.2-immediate-1.md) | waiting-config-complete; PASS observation | 0 | 0,0,0 |
| [4.4.2-immediate-2](0012-c6l-4.4.2-immediate-2.md) | waiting-config-complete; PASS observation | 0 | 0,0,0 |
| [4.4.2-immediate-3](0012-c6l-4.4.2-immediate-3.md) | waiting-config-complete; PASS observation | 0 | 0,0,0 |
| [4.4.2-settle](0012-c6l-4.4.2-settle.md) | waiting-config-complete; PASS observation | 0 | 0,0,0 |
| [4.4.1-control](0012-c6l-4.4.1-control.md) | waiting-config-complete; PASS observation | 0 | 0,0,0 |

A successful probe is only a first configuration observation, not additional C6K/C6J auth/gameplay coverage. Client socket successfully sending a packet does not prove upstream received/processed it. ViaProxy config and play marker observations are separate. No source fix, no demonstrated root-cause closure. A delay control is diagnostic only and not an accepted fix. Preserve any reproduced failure and investigate exact packet state boundary separately; if none reproduce, original separate stall remains unresolved.
