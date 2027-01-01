# 0010-C — official ViaProxy YAML preflight

Immutable source `76e74f347c35724ced59fd761c060c2bde84d1ae`; remote read/byte verified before execution. Java 25.0.5.1+2, Python 3.12.16. Exact command:

~~~sh
python3 -B work/verified0010/integration/preflight_viaproxy.py --java-home work/jdk --viaproxy work/inputs/ViaProxy-3.5.1.jar --scratch work/live0010-c-preflight 2>&1 | tee work/results0010/preflight-c.txt; exit ${PIPESTATUS[0]}
~~~

Exit 0. Actual official ViaProxy 3.5.1 loaded quoted YAML configuration, bound exactly the allocated loopback address, accepted a TCP connection, exited cleanly. The deliberately unlistened backend means **status, translation, login and gameplay NOT RUN**. No account data or new JAR. Effective fixture config excerpt (ephemeral ports redacted):

~~~text
PASS INPUT official ViaProxy 3.5.1 SHA256=d2e5a69bea90e3b5d9e1c8be182070f9af22b008d1ba2ddae998bd3961be660c
PASS VIA_PREFLIGHT exact configured loopback listener
VIA_PREFLIGHT_RESULT PASS listener ONLY, status and auth NOT RUN
STOP ViaProxy isolated process exit=0
frontend:
  bind-address: 127.0.0.1:<ephemeral>
  online-mode: false
  haproxy: false
  compression-threshold: 256
  allow-legacy-client-passthrough: false
backend:
  address: 127.0.0.1:<ephemeral>
  version: '26.4'
  auth-method: NONE
  haproxy: false
  ignore-protocol-translation-errors: false
~~~
