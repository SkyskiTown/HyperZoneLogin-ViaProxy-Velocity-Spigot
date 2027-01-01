# 0012-C6I — actual build and independent receiving-library result

Source committed and all 11 changed files read back byte-for-byte: `9d4782ca5ffdfb35c2214a76cc78072d989e5285`. Both local builds exited 0; original legacy hello 32/32 and new key-binding 30/30 each time. The two JARs compared byte-identical. Exact official 4.4.1 and 4.4.2 native receiving-library tests both exited 0, 21/21 each (three independent exchanges, including matching proof, wrong-version/name/salt, tampered proof and two cipher directions). This is offline evidence, not live authentication.

Published only own experimental GPL component: [JAR and checksum](../../artifacts/viaproxy/0012-C6I/). SHA-256 `f203b92fefe44a09a5db10e071bc0e101168795e47af016d32712a222490705a`. No upstream JARs or transient credentials published.

[Public hosted CI](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53174815188) completed successfully (job 164664892583). Independently retrieved job log shows both original 32/32 and new 30/30 builds, both identical to the local hash, byte-comparison PASS, both candidates 21/21. Local test classpath emitted Log4j ip_redactor formatter warnings, no assertion failure. Prior C6G actual failure remains recorded; full real 779 flow and wider regression are not yet validated.
