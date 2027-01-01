# 0012-A2 — actual Python regression

Tested immutable source `c415babe4bf0c648cb9cc4d51279bab30e4cbb90`. All 23 integration/checkpoint/dependency review Git blobs matched; new files independently read back. Python 3.12.16, Temurin 25.0.5.1+2 LTS and javac 25.0.5.1 reverified; eight required input file SHA-256 pins and 47/47 HZL runtime libraries reverified. No own binary built or modified.

Command: `python3 -B -m unittest discover -s tested-0012-a2/integration -p 'test_*.py' -v` (exit 0). **53/53 actual tests passed**; previous 47 and six new group-selection/attribution tests. These unit assertions do not establish authentication or gameplay.

```text
test_closed_socket (test_gameplay_liveness.PlayableStateTests.test_closed_socket) ... ok
test_configuration_transition (test_gameplay_liveness.PlayableStateTests.test_configuration_transition) ... ok
test_dead_socket_still_open (test_gameplay_liveness.PlayableStateTests.test_dead_socket_still_open) ... ok
test_living_backend_session (test_gameplay_liveness.PlayableStateTests.test_living_backend_session) ... ok
test_waiting_limbo_is_not_backend (test_gameplay_liveness.PlayableStateTests.test_waiting_limbo_is_not_backend) ... ok
test_18_absolute (test_legacy_pose.LegacyPose.test_18_absolute) ... ok
test_19_teleport_varint (test_legacy_pose.LegacyPose.test_19_teleport_varint) ... ok
test_bad_flag (test_legacy_pose.LegacyPose.test_bad_flag) ... ok
test_nan (test_legacy_pose.LegacyPose.test_nan) ... ok
test_protocol_map (test_legacy_pose.LegacyPose.test_protocol_map) ... ok
test_relative (test_legacy_pose.LegacyPose.test_relative) ... ok
test_short (test_legacy_pose.LegacyPose.test_short) ... ok
test_trailing (test_legacy_pose.LegacyPose.test_trailing) ... ok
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
test_1_19_absent_key_no_uuid (test_login_families.LoginFamiliesTest.test_1_19_absent_key_no_uuid) ... ok
test_ambiguous_or_partial_session (test_login_families.LoginFamiliesTest.test_ambiguous_or_partial_session) ... ok
test_completed_negative_control_keeps_running (test_login_families.LoginFamiliesTest.test_completed_negative_control_keeps_running) ... ok
test_exact_handshake_frames (test_login_families.LoginFamiliesTest.test_exact_handshake_frames) ... ok
test_family_inventory (test_login_families.LoginFamiliesTest.test_family_inventory) ... ok
test_fixed_uuid_frames (test_login_families.LoginFamiliesTest.test_fixed_uuid_frames) ... ok
test_invalid_port_rejected (test_login_families.LoginFamiliesTest.test_invalid_port_rejected) ... ok
test_name_only_frames (test_login_families.LoginFamiliesTest.test_name_only_frames) ... ok
test_new_families_are_observation_not_preselected_repair (test_login_families.LoginFamiliesTest.test_new_families_are_observation_not_preselected_repair) ... ok
test_one_complete_record (test_login_families.LoginFamiliesTest.test_one_complete_record) ... ok
test_original_controls_strict (test_login_families.LoginFamiliesTest.test_original_controls_strict) ... ok
test_unresolved_session_blocks_remaining_families (test_login_families.LoginFamiliesTest.test_unresolved_session_blocks_remaining_families) ... ok
test_unreviewed_protocol_rejected (test_login_families.LoginFamiliesTest.test_unreviewed_protocol_rejected) ... ok
test_complete_disconnect_fails_but_next_family_runs (test_login_families_isolated.IsolatedGroupsTest.test_complete_disconnect_fails_but_next_family_runs) ... ok
test_control_expectations_are_unchanged (test_login_families_isolated.IsolatedGroupsTest.test_control_expectations_are_unchanged) ... ok
test_disjoint_complete_inventory (test_login_families_isolated.IsolatedGroupsTest.test_disjoint_complete_inventory) ... ok
test_incomplete_session_blocks_next_two (test_login_families_isolated.IsolatedGroupsTest.test_incomplete_session_blocks_next_two) ... ok
test_only_selected_group_is_attempted (test_login_families_isolated.IsolatedGroupsTest.test_only_selected_group_is_attempted) ... ok
test_unknown_group_does_not_probe (test_login_families_isolated.IsolatedGroupsTest.test_unknown_group_does_not_probe) ... ok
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
Ran 53 tests in 0.011s

OK
```
