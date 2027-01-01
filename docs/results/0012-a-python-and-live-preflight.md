# 0012-A — actual local Python regression and live-input preflight

Tested immutable main commit `6b9946d22a3f70fc3eb02b66d2a95b1747bb86de`. GitHub main was verified at that revision, all 155 prior file blobs were unchanged, all three new committed blobs were read back and compared byte-for-byte, and the 15 unchanged Python integration source/fixture files and three new files were independently materialized with matching Git SHA-1 blob IDs before testing. No existing artifact overwritten. This is not any full gate acceptance.

## Local Python regression (actual)

Environment: Linux 6.18.64 x86_64, Python 3.12.16. The local JVM is OpenJDK 21.0.13.1 (not used in this test); javac unavailable. Immutable materialized source only, no application build.

```sh
python3 -B -m unittest discover -s integration -p 'test_*.py' -v
```

Exit `0`. **47/47 PASS: 34 historical Python assertions and 13 new synthetic byte/attribution test methods.** Exact sanitized unittest text file SHA-256 `34f107dde108022cba073a5bc9020c11afa4f568ddce73afb064599efca16f8b` (includes actual elapsed report). This proves the fixture encoding and observation control logic only. No real server or client protocol connection was made by these unit tests and no new own JAR was produced.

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
Ran 47 tests in 0.011s

OK
```

## Live preflight (prerequisites blocked; not run)

The new execution workspace initially contained no previous isolated runtime or private inputs. It has Java 21 but no pinned Temurin JDK 25.0.5.1+2/compiler. The pinned official ViaProxy, Velocity/HZL JARs, owner original Spigot 26.4 (SHA-256 `bb3e5642c9b4b4fcd06e6e4bdb921d7078dae7fe81e308ecb964cf2cfe856cd5`), and verified 47-library HZL cache are not available locally. The original Spigot copy was obtained from the owner's private Drive in the earlier isolated workspace; no matching input bundle was located in saved files. The current execution network does not permit the external official download hosts. No substitute runtime, upstream artifact, external account, or synthetic placeholder will be used as real integration evidence. Repository own JARs remain unchanged and recoverable from the original checkpoints.

| Protocol | Candidate 4.4.1 | Candidate 4.4.2 |
|---|---|---|
| 778 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 47 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 107 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 5 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 340 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 393 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 759 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 766 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |
| 779 | NOT RUN (input preflight blocked) | NOT RUN (input preflight blocked) |

No wire observation, password check, waiting/game state or gameplay run at this revision; covered families and all full acceptance gates stay as in 0011-B. Restore the exact private input bundle and official pinned inputs, verify hashes with existing scripts, then run the 0012-A live commands on both candidates from the immutable tested fixture revision. Preserve each actual result including failures before considering a scope expansion. No new branch, paid workflow, release, third-party artifact publication, or deployment.
