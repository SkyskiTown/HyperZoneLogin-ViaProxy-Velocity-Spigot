# 0011-A — real parser/regression run

Source `160d0ad5441c5f6032e8c88493c848b7665a18dd`, verified remote files before executing. Python 3.12; command `cd work/verified0011/integration && python3 -B -m unittest -v test_legacy_wire_observer test_legacy_pose test_gameplay_liveness test_teleport_778`. Exit 0, 34/34 actual tests (11 observer + 23 previous). No executable JAR built; complete live wire test separate.

~~~text
test_auth_flag (test_legacy_wire_observer.ObserverTest.test_auth_flag) ... ok
test_bad_flag (test_legacy_wire_observer.ObserverTest.test_bad_flag) ... ok
test_canonical (test_legacy_wire_observer.ObserverTest.test_canonical) ... ok
test_excessive (test_legacy_wire_observer.ObserverTest.test_excessive) ... ok
test_malformed (test_legacy_wire_observer.ObserverTest.test_malformed) ... ok
test_nil (test_legacy_wire_observer.ObserverTest.test_nil) ... ok
test_no_later_data (test_legacy_wire_observer.ObserverTest.test_no_later_data) ... ok
test_noncanonical (test_legacy_wire_observer.ObserverTest.test_noncanonical) ... ok
test_other (test_legacy_wire_observer.ObserverTest.test_other) ... ok
test_split (test_legacy_wire_observer.ObserverTest.test_split) ... ok
test_status_not_logged (test_legacy_wire_observer.ObserverTest.test_status_not_logged) ... ok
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
Ran 34 tests in 0.002s

OK
~~~
