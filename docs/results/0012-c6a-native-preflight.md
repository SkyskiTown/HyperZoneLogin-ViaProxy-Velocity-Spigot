# 0012-C6A native diagnostic preflight and real offline regression

Exact tested source `387d511cbccd493531ce3a171f521355eea01611`, tree `33017460089c6c9b6c29bb7d6834855ba56fb13c`, all 247 Git blobs verified including source, artifacts, fixture, existing reports and license. Previous workspace cleared by environment maintenance; restored exact 87,546,707-byte original Spigot from owner's authorized private Drive file and pinned official artifacts, all nine input SHA-256 values match previous C6 verified inputs; own three pinned JARs match exact artifact bytes and no application binaries changed. All 47 official HZL libraries rebuilt from the immutable embedded hash manifest, verified again. Java Temurin 25.0.5.1+2, CPython 3.12.16. No private binary, links or raw logs published.
- `work/jdk/bin/javac --add-modules jdk.jdi -d work/c6a-trace-classes work/source/integration/NativePhaseTrace.java` actual exit 0, no compiler output.
- `python3 -B -m unittest discover -s work/source/integration -p 'test_*.py' -v` actual 129/129, exit 0 (no new application or fixture assertion).
- Public GitHub Actions [actual run 53144759433](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53144759433), job 164570304574, exact push of immutable tested source, completed success; all seven steps succeeded. Actual log records Python 3.12.3, Ran 129 tests in 0.028s, OK. No private jars/data available or uploaded to CI. Offline only.
- Native debugger runs separately, diagnostic only, not acceptance.

Actual local output:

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
test_chat_no_position_suffix (test_auth_5.Auth5FixtureTest.test_chat_no_position_suffix) ... ok
test_chunk_valid_streams_and_unload_not_terrain (test_auth_5.Auth5FixtureTest.test_chunk_valid_streams_and_unload_not_terrain) ... ok
test_exact_ids_and_settings (test_auth_5.Auth5FixtureTest.test_exact_ids_and_settings) ... ok
test_exact_only_three_protocol5_markers (test_auth_5.Auth5FixtureTest.test_exact_only_three_protocol5_markers) ... ok
test_fixed_handshake_and_hello (test_auth_5.Auth5FixtureTest.test_fixed_handshake_and_hello) ... ok
test_invalid_chunk_size_mask_stream_and_bulk (test_auth_5.Auth5FixtureTest.test_invalid_chunk_size_mask_stream_and_bulk) ... ok
test_login_profile_no_compression_or_query (test_auth_5.Auth5FixtureTest.test_login_profile_no_compression_or_query) ... ok
test_login_rejects_nil_wrong_name_and_undashed_uuid (test_auth_5.Auth5FixtureTest.test_login_rejects_nil_wrong_name_and_undashed_uuid) ... ok
test_only_fixed_command_policy_after_join (test_auth_5.Auth5FixtureTest.test_only_fixed_command_policy_after_join) ... ok
test_play_chunks_health_respawn_disconnect (test_auth_5.Auth5FixtureTest.test_play_chunks_health_respawn_disconnect) ... ok
test_play_keepalive_settings_position_and_chat_dispatch (test_auth_5.Auth5FixtureTest.test_play_keepalive_settings_position_and_chat_dispatch) ... ok
test_pose_exact_feet_and_stance_order (test_auth_5.Auth5FixtureTest.test_pose_exact_feet_and_stance_order) ... ok
test_pose_refuses_bad_length_boolean_and_nonfinite (test_auth_5.Auth5FixtureTest.test_pose_refuses_bad_length_boolean_and_nonfinite) ... ok
test_signed_32_bit_keepalive (test_auth_5.Auth5FixtureTest.test_signed_32_bit_keepalive) ... ok
test_uncompressed_wire (test_auth_5.Auth5FixtureTest.test_uncompressed_wire) ... ok
test_binary_profile_zero_or_framed_properties (test_auth_759.Auth759FixtureTest.test_binary_profile_zero_or_framed_properties) ... ok
test_command_dispatch_requires_play_and_no_signature (test_auth_759.Auth759FixtureTest.test_command_dispatch_requires_play_and_no_signature) ... ok
test_exact_handshake_and_absent_key_hello (test_auth_759.Auth759FixtureTest.test_exact_handshake_and_absent_key_hello) ... ok
test_exact_only_759_normalization (test_auth_759.Auth759FixtureTest.test_exact_only_759_normalization) ... ok
test_health_exact_fields (test_auth_759.Auth759FixtureTest.test_health_exact_fields) ... ok
test_login_dispatch_and_refusal (test_auth_759.Auth759FixtureTest.test_login_dispatch_and_refusal) ... ok
test_play_exact_dispatch (test_auth_759.Auth759FixtureTest.test_play_exact_dispatch) ... ok
test_play_other_state_and_death (test_auth_759.Auth759FixtureTest.test_play_other_state_and_death) ... ok
test_profile_rejects_nil_name_bad_flags_and_lengths (test_auth_759.Auth759FixtureTest.test_profile_rejects_nil_name_bad_flags_and_lengths) ... ok
test_reviewed_ids_and_settings (test_auth_759.Auth759FixtureTest.test_reviewed_ids_and_settings) ... ok
test_signed_teleport_and_dismount_suffix (test_auth_759.Auth759FixtureTest.test_signed_teleport_and_dismount_suffix) ... ok
test_system_chat_varint_position (test_auth_759.Auth759FixtureTest.test_system_chat_varint_position) ... ok
test_unsigned_command_exact_shape_and_policy (test_auth_759.Auth759FixtureTest.test_unsigned_command_exact_shape_and_policy) ... ok
test_chunk_batch_ack_and_invalid_lengths (test_auth_766.Auth766FixtureTest.test_chunk_batch_ack_and_invalid_lengths) ... ok
test_config_packs_keepalive_ping_and_cookie (test_auth_766.Auth766FixtureTest.test_config_packs_keepalive_ping_and_cookie) ... ok
test_cookie_validation_and_no_external_targets (test_auth_766.Auth766FixtureTest.test_cookie_validation_and_no_external_targets) ... ok
test_exact_handshake_and_uuid_login (test_auth_766.Auth766FixtureTest.test_exact_handshake_and_uuid_login) ... ok
test_invalid_profile_and_strict_flag (test_auth_766.Auth766FixtureTest.test_invalid_profile_and_strict_flag) ... ok
test_known_packs_empty_and_triples (test_auth_766.Auth766FixtureTest.test_known_packs_empty_and_triples) ... ok
test_login_ack_configuration_order_and_compression (test_auth_766.Auth766FixtureTest.test_login_ack_configuration_order_and_compression) ... PASS CLIENT_766 login profile and strict handling decoded; configuration entered
ok
test_login_rejects_encryption_unknown_and_duplicate (test_auth_766.Auth766FixtureTest.test_login_rejects_encryption_unknown_and_duplicate) ... ok
test_nbt_bounds_trailing_and_death (test_auth_766.Auth766FixtureTest.test_nbt_bounds_trailing_and_death) ... ok
test_nbt_visible_text_and_overlay (test_auth_766.Auth766FixtureTest.test_nbt_visible_text_and_overlay) ... ok
test_normalization_none_not_protocol_766 (test_auth_766.Auth766FixtureTest.test_normalization_none_not_protocol_766) ... CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[] rejected=0 exact=True
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[(766, 1)] rejected=0 exact=False
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[(759, 1)] rejected=0 exact=False
CLIENT_766_BRIDGE_EVIDENCE enabled=1 normalizations=[] rejected=1 exact=False
CLIENT_766_BRIDGE_EVIDENCE enabled=2 normalizations=[] rejected=0 exact=False
CLIENT_766_BRIDGE_EVIDENCE enabled=0 normalizations=[] rejected=0 exact=False
ok
test_optional_query_refusal_and_cookie_no_value (test_auth_766.Auth766FixtureTest.test_optional_query_refusal_and_cookie_no_value) ... ok
test_play_reconfiguration_ack_before_config_settings (test_auth_766.Auth766FixtureTest.test_play_reconfiguration_ack_before_config_settings) ... ok
test_profile_binary_identity_and_strict_flag (test_auth_766.Auth766FixtureTest.test_profile_binary_identity_and_strict_flag) ... ok
test_reviewed_ids_and_settings (test_auth_766.Auth766FixtureTest.test_reviewed_ids_and_settings) ... ok
test_signed_teleport_id_movement_and_keepalive (test_auth_766.Auth766FixtureTest.test_signed_teleport_id_movement_and_keepalive) ... ok
test_unsigned_command_id_and_policy (test_auth_766.Auth766FixtureTest.test_unsigned_command_id_and_policy) ... ok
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
Ran 129 tests in 0.020s

OK
PYTHON_EXIT=0
```
