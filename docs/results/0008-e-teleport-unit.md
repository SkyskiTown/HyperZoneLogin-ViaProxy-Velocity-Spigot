# 0008-E native teleport unit regression

Exact verified source `183fb61779b2d61d74adbb7746d1597417b1d036`; command `python3 -B work/verified0008/integration/test_teleport_778.py`. No binary produced. Exit 0, 9/9. This establishes fixture layout/validation cases, not the live bridge.

```text
test_absolute (__main__.TeleportTest.test_absolute) ... ok
test_invalid_flag (__main__.TeleportTest.test_invalid_flag) ... ok
test_motion_flags_not_pose_flags (__main__.TeleportTest.test_motion_flags_not_pose_flags) ... ok
test_multibyte_identifier_and_velocity (__main__.TeleportTest.test_multibyte_identifier_and_velocity) ... ok
test_nonfinite (__main__.TeleportTest.test_nonfinite) ... ok
test_nonfinite_relative (__main__.TeleportTest.test_nonfinite_relative) ... ok
test_relative (__main__.TeleportTest.test_relative) ... ok
test_relative_without_previous (__main__.TeleportTest.test_relative_without_previous) ... ok
test_truncated_and_trailing (__main__.TeleportTest.test_truncated_and_trailing) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.001s

OK
```
