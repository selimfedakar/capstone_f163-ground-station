---
title: "Requirements Traceability and Verification Matrix: F163 Ground Station"
version: "1.0"
date: "2026-11-27"
---

# Requirements Traceability and Verification Matrix

| | |
|---|---|
| Document ID | F163-SEN-RTM |
| Version | 1.0 (requirements baseline) |
| Baseline | SRS v2.0; feasibility prototype at commit `85afc88` (branch `ui-redesign`, PR #1) |
| Related | `SRS.md`, `USE-CASES.md`, `../02-design/DESIGN.md` |

## 1. How to read this matrix

Each row follows one requirement from its reason to its proof:

**Stakeholder need (SN) → requirement → use case (UC) → design element → code unit → test → status**

- *Design* refers to the diagrams D-01…D-12 in `../diagrams/` and the components of D-05.
- *Code* is the feasibility prototype. Capstone I does not deliver code; the prototype exists to check that the requirements are feasible and testable. Capstone II will implement against this baseline and must keep every row green.
- *Test* names are `file::function` in `tests/`. Run all with `make test` (79 tests, all passing at the baseline commit).
- *Status*: **PV** prototype-verified by an automated test; **DM** demonstrated by hand on the prototype (2026-11-20 to 11-26) but no automated test yet; **OPEN** not yet verified; **DV** verified with a recorded deviation (section 4).

Backward trace (every need has requirements) and forward trace (every M requirement has a verification) are checked in section 3.

## 2. Matrix

### 2.1 Vehicle link and sessions

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-VL-01 | 02, 08 | 01 | D-07, D-11 | `ws_car.handle_car` | `test_ws_integration::test_full_flow_manual`, `::test_malformed_json_ignored` | DV (DV-01) |
| FR-VL-02 | 02 | 01 | D-07 | `ws_car.handle_car`, `db.create_session` | `test_ws_integration::test_full_flow_manual`, `test_db::test_session_lifecycle` | PV |
| FR-VL-03 | 03 | 01 | D-03, D-04 | `db.create_session` | `test_api_v11::test_car_connected_carries_mode_and_firmware` | PV |
| FR-VL-04 | 02, 05 | 01 | D-07, D-11 | `ws_car.handle_car` (finally), `db.flush` | `test_ws_integration::test_full_flow_manual` | PV |
| FR-VL-05 | 05 | 01 | D-11 | `state.unregister_car` | `test_api_v11::test_reconnecting_under_the_same_id_keeps_the_new_connection` | PV |
| FR-VL-06 | 03 | 01 | D-11 | `db.close_orphans` | `test_kpis_extended::test_sessions_left_open_by_a_crash_are_closed_at_startup` | PV |
| FR-VL-07 | 04 | 01, 07 | D-05 | `state.AppState` | `test_race::test_race_between_two_cars` | PV |

### 2.2 Telemetry ingestion and storage

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-TEL-01 | 02 | 02 | D-07 | `ws_car._handle_telemetry` | `test_db::test_telemetry_insert_and_read`, `test_ws_integration::test_full_flow_manual` | PV |
| FR-TEL-02 | 02 | 02 | D-07 | `ws_car._handle_telemetry` | `test_api_v11::test_broken_sensor_readings_are_stored_as_missing_and_counted` | PV |
| FR-TEL-03 | 02, 03 | 02 | D-07 | `ws_car._flatten_telemetry`, `state.as_number` | `test_api_v11::test_broken_sensor_readings_are_stored_as_missing_and_counted` | PV |
| FR-TEL-04 | 03 | 02 | D-07 | `ws_car._handle_telemetry` | `test_ws_integration::test_full_flow_manual` (asserts `recv_t`) | PV |
| FR-TEL-05 | 03, 04 | 02 | D-07, D-12 `Track.locate` | `track.Track` | `test_track::test_locate_gives_distance_along_and_from_the_centreline`, `::test_locate_with_a_hint_agrees_with_a_full_search` | PV |
| FR-TEL-06 | 02 | 02 | D-07 | `db.Database` writer task | none | OPEN (TC-01 planned) |
| FR-TEL-07 | 05 | 02, 03 | D-07 | `ws_car._handle_telemetry`, `state.broadcast_ui` | `test_ws_integration::test_full_flow_manual` | PV |

### 2.3 Lap timing and validation

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-LAP-01 | 03, 04 | 06 | D-10 | `laps.LapTracker`, `ws_car._handle_car_lap` | `test_ws_integration::test_car_lap_without_a_driven_lap_is_not_counted` | PV |
| FR-LAP-02 | 03 | 06 | D-10 | `LapTracker.update` | `test_laps::test_circling_on_the_start_line_is_not_a_lap`, `::test_reversing_over_the_line_and_back_is_not_a_lap`, `test_sim_laps::test_donuts_on_the_start_line_are_not_laps` | PV |
| FR-LAP-03 | 03 | 06 | D-10 | `LapTracker.update` | `test_laps::test_a_driven_lap_is_timed_to_the_millisecond`, `::test_consecutive_laps_each_take_one_lap` | PV |
| FR-LAP-04 | 04 | 06 | D-10 | `LapTracker.update` | `test_laps::test_running_wide_invalidates_the_lap_time_but_still_counts_the_lap`, `::test_a_brief_touch_of_the_edge_does_not_invalidate_the_lap` | PV |
| FR-LAP-05 | 03 | 05, 06 | D-10 | `LapTracker.abandon` | `test_laps::test_teleport_abandons_the_lap_in_progress`, `::test_abandon_is_what_a_reset_calls`, `::test_clock_going_backwards_does_not_crash_or_count` | PV |
| FR-LAP-06 | 03 | 06 | D-07 | `ws_car._handle_car_lap`, `_emit_unconfirmed_car_lap` | `test_ws_integration::test_car_lap_without_a_driven_lap_is_not_counted` | PV |
| FR-LAP-07 | 05 | 03, 07 | D-07, D-09 | `ws_car._emit_server_lap` | `test_race::test_race_between_two_cars` | PV |

### 2.4 Manual control and command safety

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-CTL-01 | 01 | 04 | D-08 | `web/src/views/DriveView.tsx` | none (UI) | DM |
| FR-CTL-02 | 01, 05 | 04 | D-08 | `web/src/lib/useDriveControls.ts` | none (UI) | DM |
| FR-CTL-03 | 01 | 04 | D-08 | `useDriveControls.ts` | none (UI) | OPEN (TC-W-01 planned) |
| FR-CTL-04 | 01, 05 | 04 | – | `useDriveControls.ts` (`POWER_LIMITS`) | none (UI) | DM |
| FR-CTL-05 | 05 | 04 | D-08 | `useDriveControls.ts` | none (UI) | DM |
| FR-CTL-06 | 05 | 04 | D-08 | `state.clamp_unit` | `test_control::test_clamp_*` (5 tests), `test_ws_integration::test_full_flow_manual` | PV |
| FR-CTL-07 | 01, 03 | 04 | D-08 | `ws_ui._handle_control` | `test_ws_integration::test_auto_mode_not_forwarded`, `::test_control_unknown_car_ignored` | PV |
| FR-CTL-08 | 01 | 04 | D-08 | `ws_ui._handle_control`, `ws_car._handle_control_ack` | `test_api_v11::test_control_is_acknowledged_and_timed` | PV |
| FR-CTL-09 | 03 | 04 | D-08 | `ws_car.flush_pending_controls`, `db.compute_kpis` | `test_kpis_extended::test_command_latency_percentiles`, `::test_a_car_that_never_acknowledges_is_not_reported_as_lossy` | PV |
| FR-CTL-10 | 01, 06 | 04 | D-08 | `web/src/lib/useConnection.ts` | none (UI) | DM |
| FR-CTL-11 | 05 | 05 | D-10 | `ws_ui._handle_reset` | `test_ws_integration::test_reset_forwarded_in_both_modes`, `::test_reset_unknown_car_ignored` | PV |

### 2.5 Live monitoring

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-LIV-01 | 05 | 03 | D-05 | `web/src/components/TrackMap.tsx` | none (UI) | DM |
| FR-LIV-02 | 05 | 03 | – | `useConnection.ts` (`STALE_AFTER_MS`) | none (UI) | DM |
| FR-LIV-03 | 05 | 03, 04 | – | `DriveView.tsx` | none (UI) | DM |
| FR-LIV-04 | 05 | 03 | – | `contract.ts` (`LOW_BATTERY_V`) | none (UI) | DM |
| FR-LIV-05 | 04 | 03 | – | `DriveView.tsx`, `lib/track.ts` | none (UI) | DM |
| FR-LIV-06 | 05 | 03 | – | `components/Plot.tsx` | none (UI) | DM |
| FR-LIV-07 | 05 | 03 | D-08 | `useConnection.ts` | none (UI) | DM |
| FR-LIV-08 | 05 | 03 | – | `web/src/lib/ws.ts` | none (UI) | OPEN (TC-W-02 planned) |

### 2.6 Races

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-RACE-01 | 04 | 07 | D-09 | `api.race_start`, `race.start_race` | `test_race::test_race_between_two_cars` | PV |
| FR-RACE-02 | 04 | 07 | D-09 | `race.start_race` (`RaceError`) | `test_race::test_cannot_start_a_race_with_no_cars`, `::test_race_between_two_cars` (second start → 409) | PV |
| FR-RACE-03 | 04 | 07 | D-09 | `race.start_race`, `LapTracker.start_at` | `test_laps::test_race_start_times_lap_one_from_the_flag_not_from_moving_off`, `::test_race_start_from_behind_the_line_still_counts_from_the_flag` | PV |
| FR-RACE-04 | 04 | 01, 07 | D-09 | `race.enter_car` | `test_race::test_a_car_connecting_mid_race_joins_it` | PV |
| FR-RACE-05 | 04 | 07 | D-09 | `ws_car._emit_server_lap`, `race.finish_race` | `test_race::test_race_between_two_cars`, `::test_operator_finishes_a_race_without_a_lap_target` | PV |
| FR-RACE-06 | 04 | 07, 09 | DD §5.1 | `db.race_results` | `test_race::test_race_between_two_cars` | PV |
| FR-RACE-07 | 03, 04 | 09 | D-04 | `db.list_races`, `db.get_race` | `test_race::test_race_between_two_cars`, `::test_unknown_race_is_404` | PV |

### 2.7 Analytics, export, track, explanations

| Req | SN | UC | Design | Code | Test | Status |
|---|---|---|---|---|---|---|
| FR-ANA-01 | 03 | 08 | – | `db.list_sessions` | `test_db::test_sessions_newest_first` | PV |
| FR-ANA-02 | 03 | 08 | DD §5 | `db.compute_kpis` | `test_db::test_kpis_exact_values_no_gaps`, `::test_kpis_seq_gaps_and_packet_loss`, `test_kpis_extended::*` (14 tests) | PV |
| FR-ANA-03 | 03 | 08 | DD §4 | `db.compute_kpis` | `test_kpis_extended::test_sensor_errors_are_counted_per_sensor_and_per_frame` | PV |
| FR-ANA-04 | 03, 06 | 08 | DD §5 | `db.compute_kpis` | `test_db::test_kpis_empty_session`, `test_kpis_extended::test_off_track_is_unknown_when_position_was_never_checked` | PV |
| FR-ANA-05 | 03 | 08 | – | `web/src/views/DashboardView.tsx` | none (UI) | DM |
| FR-ANA-06 | 04 | 09 | – | `DashboardView.tsx` | none (UI) | DM |
| FR-ANA-07 | 05 | 08, 09 | – | `DashboardView.tsx` (`REFRESH_MS`) | none (UI) | DM |
| FR-EXP-01 | 07 | 10 | – | `api.telemetry_csv`, `laps_csv`, `race_csv` | `test_api_v11::test_csv_exports` | PV |
| FR-EXP-02 | 07 | 10 | – | `api._csv_chunks` | `test_api_v11::test_csv_exports` | PV |
| FR-TRK-01 | 08 | 11 | D-05, DD §8 | `track.load_track` | `test_api_v11::test_track_can_be_replaced_from_a_file`, `test_track::test_load_track_from_json`, `::test_load_track_defaults_without_a_file` | PV |
| FR-TRK-02 | 08 | 11 | – | `track.Track.__post_init__` | `test_track::test_track_rejects_nonsense` | PV |
| FR-TRK-03 | 08 | 11 | D-05 | `api.track`, `web/src/lib/track.ts` | `test_api_v11::test_track_endpoint_describes_the_track` | PV |
| FR-HLP-01 | 06 | all UI | – | `web/src/lib/glossary.ts`, `components/Hint.tsx` | inspection | DM |
| FR-HLP-02 | 06 | all UI | DD | `glossary.ts` | inspection (checklist IC-01 planned) | OPEN |
| FR-SIM-01 | 08 | – | D-06 | `sim/car.py` | `test_sim_reset::*`, `test_sim_steering::*`, `test_api_v11::test_control_is_acknowledged_and_timed` | PV |
| FR-SIM-02 | 08 | – | – | `sim/car.py` | `test_sim_laps::test_imu_reports_the_motion_not_just_noise` | PV |
| FR-SIM-03 | 08 | – | – | `sim/car.py` | `test_sim_laps::test_autopilot_laps_are_counted_and_plausible`, `::test_sensor_fault_blanks_readings_at_the_requested_rate` | PV |

### 2.8 Non-functional requirements

| Req | Verification and evidence so far | Status |
|---|---|---|
| NFR-PERF-01 | Loopback only: `latency_p95_ms` = 3.3 ms over 591 commands (session 15, 2026-11-20). LAN with phone not yet measured. | OPEN |
| NFR-PERF-02 | 3-minute run with 3 cars: no server-side loss. The 10-minute two-car run is planned (TC-02). | OPEN |
| NFR-PERF-03 | Not measured. | OPEN |
| NFR-PERF-04 | Not measured. | OPEN |
| NFR-PERF-05 | Not measured. | OPEN |
| NFR-USE-01 | Checked at 375 × 812 in desktop browser emulation: no horizontal scroll on Live and Dashboard. Real phone pending. | DM |
| NFR-USE-02 | Not inspected element by element. | OPEN |
| NFR-USE-03 | Not run. | OPEN |
| NFR-USE-04 | Not measured. | OPEN |
| NFR-REL-01 | Not tested. | OPEN |
| NFR-REL-02 | `test_ws_integration::test_malformed_json_ignored` | PV |
| NFR-REL-03 | Not tested. | OPEN |
| NFR-SAF-01 | Allocated to the vehicle. Simulator implements it (`sim/car.py`, `CONTROL_TIMEOUT_S`); no dedicated test. | DM |
| NFR-SAF-02 | Demonstrated in the Live view. | DM |
| NFR-MNT-01 | Inspection: only `server/app/db.py` imports `sqlite3`. | PV |
| NFR-MNT-02 | `scripts/smoke.sh` starts everything from a clean checkout; an outside person has not tried yet. | DM |
| NFR-MNT-03 | This matrix: 13 M-priority FRs, all in the web client, still without an automated test (section 3). | OPEN |
| NFR-MNT-04 | `test_kpis_extended::test_a_v1_database_is_upgraded_in_place` | PV |

## 3. Coverage summary (baseline)

| | Count |
|---|---|
| Functional requirements | 64 (FR-VL 7, FR-TEL 7, FR-LAP 7, FR-CTL 11, FR-LIV 8, FR-RACE 7, FR-ANA 7, FR-EXP 2, FR-TRK 3, FR-HLP 2, FR-SIM 3) |
| Non-functional requirements | 18 |
| Prototype-verified (PV) | 43 FR + 3 NFR |
| With a recorded deviation (DV) | 1 |
| Demonstrated only (DM) | 16 FR + 4 NFR |
| Open | 4 FR + 11 NFR |
| Stakeholder needs without a requirement | 0 |
| M-priority FRs without an automated test | 13, all in the web client (FR-CTL-01, 02, 03, 05, 10; FR-LIV-01, 02, 03, 04, 07, 08; FR-HLP-01, 02) |

The gap is concentrated in the web client, which has no automated tests. Closing it is a Design-phase task (browser test plan, week 3).

## 4. Deviations

| ID | Requirement | Prototype behaviour | Decision |
|---|---|---|---|
| DV-01 | FR-VL-01 | A `hello` without `car_id` is accepted as car `unknown`; an unknown mode becomes `manual`. | Requirement stands. Capstone II implementation must reject such a `hello`. |
