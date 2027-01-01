# 0012-C6 controlled repetition (not acceptance)

Original test source: `4c6cc409458500b2ba0a1f6633c5ae0c12ec9015`. Original failures retained in `5945cba786a8f2589a9d5f6c29cdc57747630541`.

Repeat each candidate separately, with fresh independent loopback scratch directories, unchanged fixture, same verified original binaries and pinned runtime. No retry within a connection, timeout changes, ignored configuration packets, or passing a failing case. Retain both first and repeat outcomes even if a repeat passes. The configuration-boundary hypotheses are not proven root causes. Stop all processes, report actual blocked cases. No promotion or public live listener.
