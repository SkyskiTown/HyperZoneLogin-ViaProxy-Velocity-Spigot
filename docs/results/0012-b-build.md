# 0012-B — actual Java 25 build, regression and byte-identical reproduction

Tested immutable source `38e3be5b38a7c091f3e03399c6599470ec7836d7`, 32/32 source/test/config/checkpoint/license blobs verified before execution. Reverified 9 exact input file pins (including historical 0011-B artifact), 47/47 HZL runtime jars, original Spigot and both Velocity candidates. Python 3.12.16; Temurin 25.0.5.1+2 and javac 25.0.5.1. No third-party component changed. JAR contains own classes, GPL license and plugin descriptor only.

Actual commands in clean output dirs, workspace-relative paths:

```sh
bash tested-0012-b/viaproxy/build-local.sh work/jdk work/inputs/ViaProxy-3.5.1.jar work/build-0012-b
python3 -B -m unittest discover -s tested-0012-b/integration -p 'test_*.py' -v
bash tested-0012-b/viaproxy/build-local.sh work/jdk work/inputs/ViaProxy-3.5.1.jar work/rebuild-0012-b
cmp work/build-0012-b/hzlvps-legacy-compatibility.jar work/rebuild-0012-b/hzlvps-legacy-compatibility.jar
```

**Actual results:** Java 32/32 both builds, Python 59/59, build and comparison exit 0. Exact artifact [0.0.2-experimental](../../artifacts/viaproxy/0012-B/hzlvps-legacy-compatibility.jar), 21,320 bytes, SHA-256 `4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa`, Git blob `f3ca3f0eeefbe0de72222d542152f078767aee77`. The prior 0011-B artifact remains unchanged. Standalone Log4j formatting warnings are preserved; tests and builds exited 0. No live wire, authentication or gameplay results yet. Read back the stored artifact before running the live test.

Actual sanitized build stdout:

```text
PASS scope-47
PASS scope-107
PASS scope-5
PASS scope-340
PASS scope-393
PASS scope-759
PASS scope-other-versions-denied
PASS scope-wrong-target-version
PASS scope-real-pre-netty-47-collision-denied
PASS scope-all-legacy-registered-families-denied
PASS scope-pre-netty-target-denied
PASS scope-snapshot-denied
PASS scope-null-and-unknown-denied
PASS scope-exact-target
PASS scope-wrong-port
PASS scope-nonloopback
PASS scope-unresolved
PASS configured-numeric-only
2027-01-01T09:01:21.149214946Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:21.152096254Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 27 in conversion pattern.
2027-01-01T09:01:21.184399733Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:21.184619828Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 67 in conversion pattern.
2027-01-01T09:01:21.292854720Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:21.293096498Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 64 in conversion pattern.
PASS nil-detected
PASS canonical-preserved
PASS nonnil-preserved
PASS name-mismatch
PASS existing-profile-mismatch
PASS invalid-name
PASS trailing
PASS truncated
PASS noncanonical-length
PASS not-hello
PASS source-unchanged
PASS exact-canonical-uuid
PASS idempotence
PASS no-rewrite-nonnil
LEGACY_HELLO_TESTS 32/32
4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa  work/build-0012-b/hzlvps-legacy-compatibility.jar
BUILD_EXIT=0
```

Actual independent rebuild stdout:

```text
PASS scope-47
PASS scope-107
PASS scope-5
PASS scope-340
PASS scope-393
PASS scope-759
PASS scope-other-versions-denied
PASS scope-wrong-target-version
PASS scope-real-pre-netty-47-collision-denied
PASS scope-all-legacy-registered-families-denied
PASS scope-pre-netty-target-denied
PASS scope-snapshot-denied
PASS scope-null-and-unknown-denied
PASS scope-exact-target
PASS scope-wrong-port
PASS scope-nonloopback
PASS scope-unresolved
PASS configured-numeric-only
2027-01-01T09:01:28.000905767Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:28.006861994Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 27 in conversion pattern.
2027-01-01T09:01:28.063539390Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:28.063762548Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 67 in conversion pattern.
2027-01-01T09:01:28.191582311Z main ERROR Unrecognized format specifier [ip_redactor]
2027-01-01T09:01:28.194344692Z main ERROR Unrecognized conversion specifier [ip_redactor] starting at position 64 in conversion pattern.
PASS nil-detected
PASS canonical-preserved
PASS nonnil-preserved
PASS name-mismatch
PASS existing-profile-mismatch
PASS invalid-name
PASS trailing
PASS truncated
PASS noncanonical-length
PASS not-hello
PASS source-unchanged
PASS exact-canonical-uuid
PASS idempotence
PASS no-rewrite-nonnil
LEGACY_HELLO_TESTS 32/32
4f6802e7efffa7490c7a88497444b777565aeba7587b922a9f226cbef7ba7eaa  work/rebuild-0012-b/hzlvps-legacy-compatibility.jar
BUILD_EXIT=0
BYTE_COMPARE_EXIT=0
```

Actual Python stdout:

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
Ran 59 tests in 0.008s

OK
PYTHON_EXIT=0
```
