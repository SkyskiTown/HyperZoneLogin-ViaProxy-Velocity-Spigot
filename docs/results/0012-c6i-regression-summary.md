# C6I additional selected native and mixed legacy actual regression — PASS

Exact immutable live source and C6I ViaProxy JAR commit `10a2112fc3b92c5b45dada5a0cb8ebd6b0538887`; exact original inputs, unchanged C6B Velocity and 0005 Spigot own binaries. Fresh sequential private loopback, no debugger.

| Candidate | Mixed 1.8.9 / 1.9 with native | Native 26.4 | All gates | Runner / service exits |
|---|---:|---:|---|---|
| 4.4.1 | [11/11](0012-c6i-4.4.1-legacy.md) | [17/17](0012-c6i-4.4.1-native.md) | PASS | 0 / 0,0,0 each |
| 4.4.2 | [11/11](0012-c6i-4.4.2-legacy.md) | [17/17](0012-c6i-4.4.2-native.md) | PASS | 0 / 0,0,0 each |

56/56 original actual assertions, zero failed/blocked, 4/4 full selected cases and 12/12 service exits zero. All four runs confirmed exact phase and legacy bridge and 0 sent/confirmed/rejected for the newly scoped 779 key-binding path; native tests include 10/10 status and encrypted-only cleartext refusal per candidate. With earlier [C6I 779 results](0012-c6i-779-summary.md), 90/90 original selected actual assertions on C6I bridge + C6B phase, but only 5/6 whole selected scenarios passed because 4.4.2 779 receipt timing failed. Do not count receipt failure as accepted. C6J phase artifact is separate and needs its own actual regression; earlier C6D/E/F 200/200 is historical. Full family and other project gates remain open.
