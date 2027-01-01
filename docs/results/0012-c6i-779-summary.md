# C6I — key binding corrected in actual 779 live tests; independent receipt gate open

Exact new own ViaProxy component SHA256 `f203b92fefe44a09a5db10e071bc0e101168795e47af016d32712a222490705a`. [Build/peer verification](0012-c6i-build.md), [predeclared live test](../CHECKPOINT-0012-C6I-LIVE.md), local/public Python 153/153. C6G 0/34 initial actual negative history retained. Fresh sequential 4.4.1 and 4.4.2 with exact official original jars and unmodified other own components.

| Candidate | Original actual assertions | Exact receipt | Phase / bridge / keys | Runner / service exits | Overall |
|---|---:|---|---|---|---|
| [4.4.1](0012-c6i-4.4.1-779.md) | 17/17 | True | True / True / True | 0 / 0,0,0 | PASS selected scenario |
| [4.4.2](0012-c6i-4.4.2-779.md) | 17/17 | False | True / True / True | 1 / 0,0,0 | NOT PASS |
 
34/34 original actual cases; 8/8 exact key exchange and encryption confirmation, 0 rejected; 1/2 full selected live scenarios accepted, 6/6 service exits zero. The previously failed handshake is no longer the blocking point on either candidate. Independent correct-login receipt timing on 4.4.2 remains open; observed login_resumed=0, phase held=0. Do not infer cause yet: receipt could be emitted before reconfiguration begins. Historical C6D/E/F 200/200 on earlier bridge retained separately, not a combined regression on C6I. C6I selected native/mixed regression still open. Full C01–C10, broad same-account/mixed concurrency, first-start stall, secure ingress, address proof, pre-Netty and external-account gates remain open; not deployable.
