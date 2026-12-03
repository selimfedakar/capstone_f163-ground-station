---
title: "Data Dictionary: F163 Ground Station"
version: "1.0"
date: "2026-11-27"
---

# Data Dictionary: F163 Ground Station

| | |
|---|---|
| Document ID | F163-SEN-DD |
| Version | 1.0 (requirements baseline) |
| Related | `SRS.md` sections 3.2, 3.7, 3.17; `docs/CONTRACT.md` v1.1 |
| Purpose | For every item of data: why it exists, where it comes from, its unit, valid range, rate, how a missing value is handled, and which requirement or KPI uses it. For every KPI: the exact formula. |

Two implementations built from this document must produce the same stored data and the same KPI values for the same input. That is the test of this document.

## 1. Conventions

| Topic | Rule |
|---|---|
| Units | SI. Speed m/s, acceleration m/s², angular rate rad/s, angle degrees, voltage V, time s (durations) or Unix seconds UTC (instants). |
| Missing value | Stored as NULL, exported as an empty CSV field, shown as "–". Never replaced by 0 or by an older value. |
| Two clocks | `t` is the **car's** clock: used for everything measured along the drive (lap times, distance, accelerations). `recv_t` is the **server's** clock: used for data rate and link silences. Values from the two clocks are never subtracted from each other. |
| Monotonic time | Command round trips are measured on the server's monotonic clock, not on wall time. |
| Percentile | Nearest rank: sort ascending, take element ⌈p/100 × n⌉ (1-based). Empty set gives unknown. |
| Rounding | Stored values keep the precision received, except lap times and crossing instants, which are stored to 1 ms. KPIs are rounded only when reported. |

## 2. Telemetry sample

One sample per car every 50 ms (20 Hz). About 1 200 samples per car per minute, 12 000 per 10-minute run; about 150 bytes per stored row, so roughly 1.8 MB per car per 10 minutes.

Column *Source* names the device and the lane responsible for it. *Typical* is the range seen from the simulator (fall); real-car ranges will be measured in spring.

| Wire field (IF-1) | Stored column | Type | Unit | Valid range | Source (lane) | Why it exists (used by) | Typical (simulator) |
|---|---|---|---|---|---|---|---|
| `car_id` | via `sessions.car_id` | text | – | 1–64 chars | Car config (CMP) | Attribute data to a car (all) | `car-1` |
| `seq` | `seq` | integer | – | strictly increasing per session | Onboard software (CMP) | Order samples; detect loss: `packet_loss_pct`, `seq_gaps` (FR-TEL-02) | 0 … 12 000 |
| `t` | `t` | real | Unix s | > 0 | Onboard clock (CMP) | Lap timing, distance, durations (FR-LAP-03) | – |
| – | `recv_t` | real | Unix s | > 0 | Server clock (SEN) | `telemetry_rate_hz`, `max_gap_s` (FR-TEL-04) | – |
| `imu.ax` | `ax` | real | m/s² | \|ax\| ≤ 160 | IMU accelerometer (Mechatronics) | Acceleration and braking: `max_accel_mps2`, `max_brake_mps2`; live plot | −1 … +4.1 |
| `imu.ay` | `ay` | real | m/s² | \|ay\| ≤ 160 | IMU accelerometer | Cornering load: `max_lateral_mps2`; live plot | −0.2 … +5.7 |
| `imu.az` | `az` | real | m/s² | \|az\| ≤ 160 | IMU accelerometer | Sensor health (≈ 9.81 at rest) | 9.7 … 9.9 |
| `imu.gx`, `imu.gy` | `gx`, `gy` | real | rad/s | finite | IMU gyroscope | Sensor health; future roll/pitch analysis | ≈ 0 |
| `imu.gz` | `gz` | real | rad/s | finite | IMU gyroscope | Turn rate readout | −0.1 … +1.5 |
| `gps.lat` | `lat` | real | degrees | −90 … 90 | GNSS / localisation (Mechatronics, CMP) | Map position, lap timing, track limits (FR-TEL-05, FR-LAP) | anchor ± 0.0001 |
| `gps.lon` | `lon` | real | degrees | −180 … 180 | GNSS / localisation | as `lat` | anchor ± 0.0001 |
| `speed_mps` | `speed_mps` | real | m/s | \|v\| ≤ 50 | Wheel-speed sensor (Mechatronics) | `max_speed_mps`, `avg_speed_mps`, `distance_m`, `moving_time_s` | 0 … 4.25 |
| `heading_deg` | `heading_deg` | real | degrees | 0 ≤ h ≤ 360 | Localisation (CMP) | Car orientation on the map | 0 … 360 |
| `battery_v` | `battery_v` | real | V | 0 < V ≤ 30 | Battery monitor (Mechatronics) | `min_battery_v`; low-battery warning at 6.8 V | 8.4 → 6.0 |
| `steering` | `steering` | real | – | −1 … +1, negative = left | Actuator echo (CMP) | Confirms what the car actually applied; live plot | −1 … +1 |
| `throttle` | `throttle` | real | – | −1 … +1, negative = brake/reverse | Actuator echo (CMP) | as `steering` | 0 … 0.85 |
| – | `track_s` | real | m | 0 ≤ s < track length | Server, from `lat`/`lon` and the track (SEN) | Lap progress | 0 … 34.85 |
| – | `off_track` | 0/1 | – | NULL if no position | Server (SEN) | `off_track_s`, `off_track_pct`, lap validity | 0 |

**Heading convention** (open issue OI-03): degrees counter-clockwise from east (0 = east, 90 = north). A compass bearing *b* converts as `heading = (90 − b) mod 360`.

**IMU axes**: x forward, y left, z up. So `ax` > 0 is speeding up, `ay` > 0 is turning left, `gz` > 0 is turning left.

## 3. Other stored entities

### 3.1 `sessions` — one per vehicle connection

| Column | Type | Unit | Null? | Meaning | Set when |
|---|---|---|---|---|---|
| `id` | integer | – | no | Session identifier, increasing | `hello` accepted |
| `car_id` | text | – | no | From `hello` | `hello` |
| `mode` | text | – | no | `manual` or `auto` | `hello` |
| `started_at` | real | Unix s | no | Server time of `hello` | `hello` |
| `ended_at` | real | Unix s | yes | Server time of disconnect; NULL while running | disconnect, or next server start |
| `fw` | text | – | yes | Software version reported by the car | `hello` |

### 3.2 `laps` — one per counted lap or unconfirmed car report

| Column | Type | Unit | Null? | Meaning |
|---|---|---|---|---|
| `session_id` | integer | – | no | Owning session |
| `lap_number` | integer | – | no | 1, 2, … within the session |
| `lap_time_s` | real | s | no | Crossing time minus previous crossing time, car clock, 1 ms |
| `t` | real | Unix s | no | Interpolated crossing instant, car clock |
| `recv_t` | real | Unix s | yes | Server time when recorded |
| `valid` | 0/1 | – | yes | 0 if off track > 0.25 s during the lap; NULL in pre-v1.1 data |
| `source` | text | – | yes | `server` (counted) or `car` (unconfirmed report); NULL in pre-v1.1 data (counted) |
| `off_track_s` | real | s | yes | Time off track during the lap |
| `car_time_s` | real | s | yes | The car's own time for the same lap, when it reported one |
| `race_id` | integer | – | yes | Race the lap counted for |
| `race_lap` | integer | – | yes | 1, 2, … within the race |

### 3.3 `control_log` — one per operator command

| Column | Type | Unit | Null? | Meaning |
|---|---|---|---|---|
| `session_id` | integer | – | no | Session of the commanded car |
| `ts` | real | Unix s | no | Browser time when the command was sent |
| `throttle`, `steering` | real | – | no | Values after clamping to [−1, +1] |
| `recv_t` | real | Unix s | yes | Server time when received |
| `forwarded` | 0/1 | – | yes | 0 if the car was in auto mode |
| `ack_rtt_ms` | real | ms | yes | Server → car → server round trip; NULL if never acknowledged |
| `ui_rtt_ms` | real | ms | yes | Latest browser ↔ server round trip, reported by the browser |

### 3.4 `races` and `race_entries`

| Table.column | Type | Unit | Meaning |
|---|---|---|---|
| `races.id` | integer | – | Race identifier |
| `races.name` | text | – | Given name, or "Race at HH:MM" |
| `races.laps_target` | integer | – | 1–500, NULL for no limit |
| `races.started_at`, `ended_at` | real | Unix s | Server times |
| `race_entries.race_id`, `session_id` | integer | – | Which session took part in which race |
| `race_entries.car_id` | text | – | Copy for convenience |
| `race_entries.start_t` | real | Unix s | Start instant on that car's clock |
| `race_entries.end_t` | real | Unix s | Last sample in the race, car clock |
| `race_entries.joined_at` | real | Unix s | Server time of entry |

![D-04 Logical data model](../diagrams/out/D04-er-data-model.png)

## 4. Sensor-error rules

A reading is a **sensor error** if it is missing or outside the physically plausible range. A sample is an **error sample** if at least one of its readings is an error.

| Sensor | Error when | Threshold rationale |
|---|---|---|
| GNSS | `lat` or `lon` missing, \|lat\| > 90 or \|lon\| > 180 | Outside the Earth |
| IMU | any of `ax, ay, az, gx, gy, gz` missing, or \|ax\|, \|ay\| or \|az\| > 160 m/s² | ≈ 16 g, the full-scale limit of hobby IMUs |
| Speed | missing or \|speed\| > 50 m/s | 180 km/h, ten times the car's top speed |
| Heading | missing or outside 0 … 360 | Not an angle |
| Battery | missing, ≤ 0 V or > 30 V | Above any small RC pack (a 6S LiPo peaks at 25.2 V) |

Packet loss is a different quantity: the sample never arrived. Both are reported separately (FR-ANA-03).

## 5. KPI definitions

Notation: *S* is the set of stored samples of the session (or of the window *[t_from, t_to]* for a race entry), ordered by `seq`. For consecutive samples *i−1, i*: *dt_i = t_i − t_{i−1}*; a pair is **integrable** if 0 < *dt_i* ≤ 1 s. A sample is **moving** if its speed is valid and \|speed\| > 0.1 m/s. *L* is the set of counted laps (`source` = `server`, or NULL in old data); *L_valid* those with `valid` ≠ 0.

| KPI | Formula | Unit, rounding | Unknown when |
|---|---|---|---|
| `lap_count` | \|L\| | count | never (0) |
| `invalid_laps` | number of laps in *L* with `valid` = 0 | count | never |
| `unconfirmed_car_laps` | number of laps with `source` = `car` | count | never |
| `best_lap_s` | min lap time over *L_valid* | s, 3 dp | *L_valid* empty |
| `avg_lap_s` | mean lap time over *L_valid* | s, 3 dp | *L_valid* empty |
| `max_speed_mps` | max speed over samples with a valid speed | m/s, 2 dp | no valid speed |
| `avg_speed_mps` | mean speed over samples with a valid speed (standing time included) | m/s, 2 dp | no valid speed |
| `distance_m` | Σ \|speed_i\| × dt_i over integrable pairs whose speed is valid | m, 2 dp | never (0) |
| `moving_time_s` | Σ dt_i over integrable pairs whose sample *i* is moving | s, 2 dp | never (0) |
| `avg_moving_speed_mps` | `distance_m` / `moving_time_s` | m/s, 2 dp | `moving_time_s` = 0 |
| `off_track_s` | Σ dt_i over integrable pairs where sample *i* is moving and `off_track` = 1 | s, 2 dp | no sample was located on the track |
| `off_track_pct` | 100 × `off_track_s` / (Σ dt_i over integrable, moving, located pairs) | %, 2 dp | as above |
| `max_accel_mps2` | max `ax` over plausible readings | m/s², 2 dp | no IMU data |
| `max_brake_mps2` | −min `ax` over plausible readings | m/s², 2 dp | no IMU data |
| `max_lateral_mps2` | max \|`ay`\| over plausible readings | m/s², 2 dp | no IMU data |
| `min_battery_v` | min battery over valid readings | V, 2 dp | no valid reading |
| `telemetry_rows` | \|S\| | count | never |
| `seq_gaps` | Σ max(0, seq_i − seq_{i−1} − 1) | count | never |
| `packet_loss_pct` | 100 × `seq_gaps` / (max seq − min seq + 1) | %, 4 dp | 0 when *S* is empty |
| `telemetry_rate_hz` | (n_recv − 1) / (max recv_t − min recv_t), n_recv = samples with `recv_t` | Hz, 2 dp | fewer than 2 such samples |
| `max_gap_s` | max (recv_t_i − recv_t_{i−1}) | s, 3 dp | fewer than 2 samples |
| `sensor_error_rows` | number of error samples (section 4) | count | never |
| `sensor_error_pct` | 100 × `sensor_error_rows` / \|S\| | %, 4 dp | 0 when *S* is empty |
| `sensor_errors.{gps, imu, speed, heading, battery}` | errors per sensor | count | never |
| `controls_sent` | commands logged in the window (by `recv_t`) | count | never |
| `controls_acked` | commands with `ack_rtt_ms` present | count | never |
| `controls_lost` | forwarded − acked | count | `controls_acked` = 0 |
| `control_rtt_p50_ms`, `_p95_ms` | percentile of `ack_rtt_ms` | ms, 2 dp | no acknowledged command |
| `latency_p50_ms`, `_p95_ms` | percentile of (`ack_rtt_ms` + `ui_rtt_ms`) / 2 over commands having both | ms, 2 dp | none has both |
| `duration_s` | `ended_at` − `started_at`; while running, max t − min t | s, 2 dp | 0 when no data |

### 5.1 Race classification

For each race entry: `laps` = counted laps with that `race_id`; `total_time_s` = crossing time of the last such lap − `start_t`. Sort by `laps` descending, then `total_time_s` ascending (no time sorts last), then `car_id`. The first is the leader. For the others: if on the leader's lap, `gap_s` = `total_time_s` − leader's `total_time_s`; otherwise `gap_laps` = leader's laps − own laps. All other figures of an entry are the KPIs of section 5 over *[start_t, end_t]*.

## 6. Values computed live in the operator interface

These are not stored; they exist to support the person at the track.

| Value | Definition | Refresh |
|---|---|---|
| Server delay | Round trip of a `ping` from the browser to the server and back | every 1 s |
| Command delay | p95 of the last 5 s of browser-measured loops: acknowledgement arrival − command `ts` | 10 Hz |
| Signal | *live*: sample within the last 1 s; *delayed*: connected but no sample for 1 s; *offline*: disconnected | 10 Hz |
| Off track (live) | Distance from the position to the centreline > width / 2 | per sample |
| Turn rate | `gz` × 180 / π | per sample |
| g-force | acceleration / 9.81 | per sample |
| km/h | m/s × 3.6 | per sample |

## 7. Constants

Every threshold that changes a result, in one place. Changing any of them is a requirements change.

| Constant | Value | Used in | Why this value |
|---|---|---|---|
| Telemetry rate | 20 Hz | FR-TEL-01 | Enough to locate a 4 m/s car within 0.2 m |
| Command rate cap | 30 Hz | FR-CTL-03 | Above human input bandwidth; bounded link load |
| Command heartbeat | 100 ms | FR-CTL-03 | Five heartbeats inside the 0.5 s safety timeout |
| Vehicle command timeout | 0.5 s | NFR-SAF-01 | At 5 m/s the car covers at most 2.5 m before throttle is cut |
| Acknowledgement timeout | 2 s | FR-CTL-09 | Twenty times the latency target |
| Stale link | 1 s | FR-LIV-02 | Twenty missed samples |
| Storage batch | 50 rows or 1 s | FR-TEL-06 | Bounds loss on crash to 1 s |
| Lap minimum progress | 90 % of track length | FR-LAP-02 | Tolerates line cutting, rejects partial circuits |
| Off-track tolerance | 0.25 s per lap | FR-LAP-04 | Five samples: a brief touch is not a penalty |
| Implausible jump | > 1 m and > 15 m/s | FR-LAP-05 | Four times the car's top speed |
| Race start grace | 1.5 s | FR-RACE-03 | Time for the reset jump to arrive |
| Car-lap match window | 1.5 s | FR-LAP-06 | Generous against clock skew, far below a lap |
| Moving threshold | 0.1 m/s | section 5 | Above sensor noise at rest |
| Integration gap | 1 s | section 5 | A longer gap is a dropout, not driving |
| Low battery | 6.8 V | FR-LIV-04 | 3.4 V per cell on a 2S LiPo |
| Latency target | 100 ms p95 | NFR-PERF-01 | Project requirement R-6 |
| Reconnect back-off cap | 5 s | FR-LIV-08 | Recovers quickly after a server restart without flooding it |
| Live plot window | 60 s | FR-LIV-06 | Shows several laps (about 9 s each) at once |

## 8. Track description (IF-4)

| Field | Type | Unit | Rule |
|---|---|---|---|
| `name` | text | – | Shown in the interface |
| `anchor.lat`, `anchor.lon` | real | degrees | Origin of the local frame |
| `width_m` | real | m | > 0 |
| `centerline` | list of [x, y] | m | ≥ 3 points, closed loop, driving order, point 0 on the start/finish line, consecutive points distinct |
| `length_m` (derived) | real | m | Sum of segment lengths, closing segment included |

Local frame: x east, y north, metres from the anchor; `x = (lon − lon₀) × 111 320 × cos(lat₀)`, `y = (lat − lat₀) × 111 320`.

Default (simulator) track: two 8 m straights joined by two 3 m-radius bends, width 1.6 m, length 34.85 m, anchor 41.0421 N, 29.0093 E.
