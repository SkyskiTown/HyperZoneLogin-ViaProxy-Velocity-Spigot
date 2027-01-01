# 0012-C3 — Python regression actual result

- Tested immutable Git commit: `c372fb705d6c6858b8ad351f125030e62170ffae` (tree `bc158053fbc62e57e1cd8af41c8f18662f3cf687`), published on main and 40 relevant blobs verified before execution.
- New fixture blob `0f55c596e8d02465ce0bc530dee563b30dd7c470`, unit test blob `35f48988033303c0bea4e380c3a980d6a0927953`, pretest definition blob `df20648742182111f5457afae70bcd730b844384`.
- Exact 0012-B own JAR remote readback matched local bytes, SHA-256 `4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa`; 10 input hashes and 47 HZL cache JARs independently reverified. Temurin 25.0.5.1+2; Python 3.12.16.
- Command: `python3 -B -m unittest discover -s tested-0012-c3/integration -p 'test_*.py' -v`
- Actual: **84/84 passed**, including 12 new 393 methods; process exit 0. Unit tests do not establish runtime authentication, gameplay, or the complete compatibility matrix. Actual stack results archived separately.

```text
test_absolute_pose_and_correct_movement_bytes (test_auth_340.Auth340FixtureTest.test_absolute_pose_and_correct_movement_bytes) ... ok
test_bad_position_rejected (test_auth_340.Auth340FixtureTest.test_bad_position_rejected) ... ok
test_command_allowlist (test_auth_340.Auth340FixtureTest.test_command_allowlist) ... ok
test_compression_canonical_varint (test_auth_340.Auth340FixtureTest.test_compression_canonical_varint) ... ok
test_exact_bridge_markers (test_auth_340.Auth340FixtureTest.test_exact_bridge_markers) ... ok
test_keepalive_long_roundtrip_signed_extremes (test_auth_340.Auth340FixtureTest.test_keepalive_long_roundtrip_signed_extremes) ... ok
test_persisted_credential_not_plaintext_or_nil_profile (test_auth_340.Auth340FixtureTest.test_persisted_credential_not_plaintext_or_nil_profile) ... ok
test_profile_bad_identity_name_and_trailing (test_auth_340.Auth340FixtureTest.test_profile_bad_identity_name_and_trailing) ... ok
test_profile_string_uuid (test_auth_340.Auth340FixtureTest.test_profile_string_uuid) ... ok
test_relative_pose (test_auth_340.Auth340FixtureTest.test_relative_pose) ... ok
test_reviewed_packet_ids (test_auth_340.Auth340FixtureTest.test_reviewed_packet_ids) ... ok
test_short_and_long_keepalive_rejected (test_auth_340.Auth340FixtureTest.test_short_and_long_keepalive_rejected) ... ok
test_signed_teleport_id_boundaries_are_exactly_echoed (test_auth_340.Auth340FixtureTest.test_signed_teleport_id_boundaries_are_exactly_echoed) ... ok
test_393_login_profile_compression_and_no_ack (test_auth_393.Auth393FixtureTest.test_393_login_profile_compression_and_no_ack) ... ok
test_chat_393_has_component_and_position_only (test_auth_393.Auth393FixtureTest.test_chat_393_has_component_and_position_only) ... ok
test_client_uses_exact_393_handshake_and_hello (test_auth_393.Auth393FixtureTest.test_client_uses_exact_393_handshake_and_hello) ... ok
test_command_stays_synthetic_and_requires_play (test_auth_393.Auth393FixtureTest.test_command_stays_synthetic_and_requires_play) ... ok
test_exact_only_393_normalization (test_auth_393.Auth393FixtureTest.test_exact_only_393_normalization) ... ok
test_invalid_login_query_is_rejected (test_auth_393.Auth393FixtureTest.test_invalid_login_query_is_rejected) ... ok
test_login_query_dispatch_duplicate_and_limit (test_auth_393.Auth393FixtureTest.test_login_query_dispatch_duplicate_and_limit) ... ok
test_new_play_login_and_heartbeat_ids_not_340_ids (test_auth_393.Auth393FixtureTest.test_new_play_login_and_heartbeat_ids_not_340_ids) ... ok
test_play_chunk_health_and_disconnect_classification (test_auth_393.Auth393FixtureTest.test_play_chunk_health_and_disconnect_classification) ... ok
test_query_response_always_absent_and_exact_signed_id (test_auth_393.Auth393FixtureTest.test_query_response_always_absent_and_exact_signed_id) ... ok
test_reviewed_393_packet_ids (test_auth_393.Auth393FixtureTest.test_reviewed_393_packet_ids) ... ok
test_signed_position_dispatch_and_correct_move_id (test_auth_393.Auth393FixtureTest.test_signed_position_dispatch_and_correct_move_id) ... ok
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
test_exact_marker_counts (test_login_families_bridge.BridgeFamiliesTest.test_exact_marker_counts) ... ok
test_exact_markers_all_groups (test_login_families_bridge.BridgeFamiliesTest.test_exact_markers_all_groups) ... ok
test_incomplete_record_blocks_remaining (test_login_families_bridge.BridgeFamiliesTest.test_incomplete_record_blocks_remaining) ... ok
test_strict_canonical_offline (test_login_families_bridge.BridgeFamiliesTest.test_strict_canonical_offline) ... ok
test_unexpected_or_missing_marker_fails (test_login_families_bridge.BridgeFamiliesTest.test_unexpected_or_missing_marker_fails) ... ok
test_unknown_group_is_rejected (test_login_families_bridge.BridgeFamiliesTest.test_unknown_group_is_rejected) ... ok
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
Ran 84 tests in 0.028s

OK
PYTHON_EXIT=0
```
