# 0008-F — initialize controlled fixture pose before first relative packet

Both 0008-E live runs blocked at first waiting-area relative teleport because test client's own initial state was unset. Set known synthetic initial zero pose before any teleport and retain the tracked pose across play login cycles; do not change native server coordinate checks or authentication. Add initial relative pose case; unknown pose remains an error. Repeat unit regression and same-source cross-test, in fresh directories, unchanged binaries. Preserve failures. No new plugin binary or production changes.
