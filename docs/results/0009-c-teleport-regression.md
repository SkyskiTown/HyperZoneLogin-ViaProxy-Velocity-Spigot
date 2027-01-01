# 0009-C teleport regression before live gameplay

Exact source `3a1a162fdbccac03b84fe07e768e976df0f891dd`. Command `python3 -B work/verified0009/integration/test_teleport_778.py`. Exit 0, all 10 cases passed; no JAR produced. Real integration still pending.

```text
test_absolute (__main__.TeleportTest.test_absolute) ... ok
test_initial_relative_pose (__main__.TeleportTest.test_initial_relative_pose) ... ok
test_invalid_flag (__main__.TeleportTest.test_invalid_flag) ... ok
test_motion_flags_not_pose_flags (__main__.TeleportTest.test_motion_flags_not_pose_flags) ... ok
test_multibyte_identifier_and_velocity (__main__.TeleportTest.test_multibyte_identifier_and_velocity) ... ok
test_nonfinite (__main__.TeleportTest.test_nonfinite) ... ok
test_nonfinite_relative (__main__.TeleportTest.test_nonfinite_relative) ... ok
test_relative (__main__.TeleportTest.test_relative) ... ok
test_relative_without_previous (__main__.TeleportTest.test_relative_without_previous) ... ok
test_truncated_and_trailing (__main__.TeleportTest.test_truncated_and_trailing) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.000s

OK
```
