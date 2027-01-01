# 0009-D fixture unit regression

Exact verified source commit: `0167aac70c57c3406eecee4daadd52bdf1f08aa0`. New liveness assertions distinguish living backend sessions from dead open sockets, limbo, disconnected sockets and configuration transition; existing teleport tests unchanged. Exit 0.

~~~text
test_closed_socket (test_gameplay_liveness.PlayableStateTests.test_closed_socket) ... ok
test_configuration_transition (test_gameplay_liveness.PlayableStateTests.test_configuration_transition) ... ok
test_dead_socket_still_open (test_gameplay_liveness.PlayableStateTests.test_dead_socket_still_open) ... ok
test_living_backend_session (test_gameplay_liveness.PlayableStateTests.test_living_backend_session) ... ok
test_waiting_limbo_is_not_backend (test_gameplay_liveness.PlayableStateTests.test_waiting_limbo_is_not_backend) ... ok
test_absolute (test_teleport_778.TeleportTest.test_absolute) ... ok
test_initial_relative_pose (test_teleport_778.TeleportTest.test_initial_relative_pose) ... ok
test_invalid_flag (test_teleport_778.TeleportTest.test_invalid_flag) ... ok
test_motion_flags_not_pose_flags (test_teleport_778.TeleportTest.test_motion_flags_not_pose_flags) ... ok
test_multibyte_identifier_and_velocity (test_teleport_778.TeleportTest.test_multibyte_identifier_and_velocity) ... ok
test_nonfinite (test_teleport_778.TeleportTest.test_nonfinite) ... ok
test_nonfinite_relative (test_teleport_778.TeleportTest.test_nonfinite_relative) ... ok
test_relative (test_teleport_778.TeleportTest.test_relative) ... ok
test_relative_without_previous (test_teleport_778.TeleportTest.test_relative_without_previous) ... ok
test_truncated_and_trailing (test_teleport_778.TeleportTest.test_truncated_and_trailing) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.001s

OK
~~~
