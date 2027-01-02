# C6P initial observed run — retained failure and oracle correction

Source 4ea64976329884d7022a8d807b7a1c38eebbbb61; predeclared fixture 58386a9a7bd25a0a0e3499aa1e7146a125bba583. Isolated actual stack with Velocity 4.4.1 and Minecraft protocol 5 (1.7.6–1.7.10), official pinned HZL, ViaProxy, and original Spigot 26.4.

- Original auth/gameplay: 12/12 passed; phase, hop bridge, key, early, old-status oracles all exact.
- Actual Spigot version marker: protocol 5 twice, label 1.7.6-1.7.10, zero unknown. ViaProxy observed three front queries.
- Original fixture exit 1, version exact=False: front verified=0, backend bound=0 in selected diagnostic network appender. Inspection of the distinct Velocity console source independently showed three verified and two backend-bound markers. The network appender omits VelocityConsole messages. No change to acceptance counts or source plugin jars.
- Correction: count only the Velocity original console stream for these new markers, not both streams. This is an oracle correction, not a claim that the original failed fixture passed. Fresh independently executed cases are required.

No raw logs or private inputs uploaded.
