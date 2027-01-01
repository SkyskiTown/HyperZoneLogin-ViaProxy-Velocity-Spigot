# C6I actual isolated live pre-test checkpoint

Use exact C6I own plugin and read-back SHA-256 f203b92fefe44a09a5db10e071bc0e101168795e47af016d32712a222490705a; same original pinned components as C6G and original C6B/0005 own plugins. No production, no external credentials, no new trust mode. Only the explicitly enabled backend-version binding is changed. The C6G original 17 assertions and receipt oracle are reused without edits.

For 779 run two fresh candidate stacks, 4.4.1 then 4.4.2. Both must pass original wire/status, no prior admission, original actual auth/gameplay cases, four exact receipt sequences, phase and legacy bridge reconciliation. Additionally exact key-binding markers enabled=1, sent=4, confirmed=4, rejected=0. For selected legacy mixed and native regression, same unchanged C1 actual assertions including native refusal and status checks; exact key binding enabled=1, sent=0, confirmed=0, rejected=0. Prior failures not erased. Each actual result/exit preserved; unrun scenarios not accepted. All raw logs and live state stay private.

Use the same command arguments as C6G, with integration/live_hop_779.py, --scenario 779/native/legacy, the C6I artifact, original pinned Spigot own binary under artifacts/spigot/0005, fresh absolute scratch, explicit --diagnostics --gameplay --allow-isolated-cleartext-synthetic. No debugger.
