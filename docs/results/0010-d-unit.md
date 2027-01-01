# 0010-D — legacy pose and existing fixture regressions

Source `615856a4ed130a1d3ea13b7b45fc0089cc836057` remotely read and blob verified before execution. Python 3.12.16. Actual command `cd integration && python3 -B -m unittest -v test_legacy_pose test_gameplay_liveness test_teleport_778`, exit 0. No binary built. These are packet/state unit checks, not old-client compatibility.

~~~text
test_18_absolute (test_legacy_pose.LegacyPose.test_18_absolute) ... ok
test_19_teleport_varint (test_legacy_pose.LegacyPose.test_19_teleport_varint) ... ok
test_bad_flag (test_legacy_pose.LegacyPose.test_bad_flag) ... ok
test_nan (test_legacy_pose.LegacyPose.test_nan) ... ok
test_protocol_map (test_legacy_pose.LegacyPose.test_protocol_map) ... ok
test_relative (test_legacy_pose.LegacyPose.test_relative) ... ok
test_short (test_legacy_pose.LegacyPose.test_short) ... ok
test_trailing (test_legacy_pose.LegacyPose.test_trailing) ... ok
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
Ran 23 tests in 0.001s

OK
~~~
