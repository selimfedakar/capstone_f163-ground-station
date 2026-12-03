---
title: "Use-Case Specifications: F163 Ground Station"
version: "1.0"
date: "2026-11-27"
---

# Use-Case Specifications: F163 Ground Station

| | |
|---|---|
| Document ID | F163-SEN-UC |
| Version | 1.0 (requirements baseline) |
| Related | `SRS.md` v2.0, `DATA-DICTIONARY.md`, `TRACEABILITY.md` |
| Format | Cockburn "fully dressed" for the primary use cases, "casual" for the rest |

## 1. Actors

| Actor | Kind | Description | Interface |
|---|---|---|---|
| Operator | Primary, human | Drives a car by hand during a run or demo. | IF-2 |
| Race director | Primary, human | Starts, follows and finishes races. | IF-2, IF-3 |
| Team analyst | Primary, human | Reviews sessions and races after the run, exports data. | IF-3 |
| Track administrator | Primary, human | Describes the track the cars run on. | IF-4 |
| Vehicle | Secondary, system | A car's onboard stack (CMP lane) or the simulator. Sends telemetry, obeys commands. | IF-1 |

## 2. Use-case model

![D-02 Use-case model](../diagrams/out/D02-use-case-overview.png)

| ID | Use case | Primary actor | Level | Priority | Detail |
|---|---|---|---|---|---|
| UC-01 | Connect vehicle and open session | Vehicle | User goal | M | Fully dressed |
| UC-02 | Stream and record telemetry | Vehicle | User goal | M | Fully dressed |
| UC-03 | Monitor cars live | Race director, Operator | User goal | M | Fully dressed |
| UC-04 | Drive a car manually | Operator | User goal | M | Fully dressed |
| UC-05 | Reset car to start line | Operator | Subfunction | S | Casual |
| UC-06 | Time and validate laps | (system, included) | Subfunction | M | Fully dressed |
| UC-07 | Run a race | Race director | User goal | M | Fully dressed |
| UC-08 | Review session report | Team analyst | User goal | M | Fully dressed |
| UC-09 | Review race results | Team analyst | User goal | S | Casual |
| UC-10 | Export data (CSV) | Team analyst | Subfunction | M | Casual |
| UC-11 | Configure track | Track administrator | User goal | M | Casual |

---

## 3. Fully dressed use cases

### UC-01 Connect vehicle and open session

| Field | Content |
|---|---|
| Primary actor | Vehicle |
| Stakeholders and interests | Analyst: every run is recorded and attributable to one car and software version. Race director: sees the car appear. |
| Preconditions | Server is running; the vehicle knows the server address. |
| Trigger | The vehicle opens a connection on IF-1. |
| Success guarantee | A new session exists with car, mode, firmware and start time; operator interfaces show the car as live. |
| Minimal guarantee | No partial session is created for a connection that never identified itself. |

**Main success scenario**

1. Vehicle opens a WebSocket on `/ws/car`.
2. Vehicle sends `hello` with `car_id`, `fw` and `mode`.
3. System validates the message and creates a session.
4. System registers the car as the current connection for that `car_id`.
5. System replies `hello_ack` with `session_id` and `server_time`.
6. System announces `car_connected` to every operator interface.
7. If a race is running, the system enters the car in it (UC-07, step 9).

**Extensions**

- 2a. A message arrives before `hello`: the system ignores it and keeps waiting; no session is created.
- 3a. `hello` lacks `car_id` or names an unknown mode: the system rejects it; no session is created. (The v1.1 prototype instead accepts it as car `unknown` in manual mode; recorded as deviation DV-01 in `TRACEABILITY.md`.)
- 4a. Another connection with the same `car_id` is open: the new connection replaces it; when the old socket later closes it does not remove the new one.
- \*a. At any time the connection closes: the system flushes stored data, sets the session end time and announces `car_disconnected` (FR-VL-04).

**Requirements**: FR-VL-01..07, FR-RACE-04. **Sequence**: D-07. **States**: D-11.

### UC-02 Stream and record telemetry

| Field | Content |
|---|---|
| Primary actor | Vehicle |
| Preconditions | UC-01 succeeded. |
| Trigger | Vehicle sends a `telemetry` message (nominally every 50 ms). |
| Success guarantee | The sample is stored with its server receive time and track position, and every operator interface has received it. |
| Minimal guarantee | A sample that cannot be ordered (no `seq`) is never stored. A missing reading is never stored as zero. |

**Main success scenario**

1. Vehicle sends `telemetry` with `seq`, `t`, IMU, GNSS position, speed, heading, battery, applied throttle and steering.
2. System checks that `seq` is an integer.
3. System replaces every missing or non-numeric reading with *missing*.
4. System stamps the server receive time.
5. System locates the position on the track (distance along, off track) (FR-TEL-05).
6. System passes the position to lap timing (UC-06).
7. System forwards the original sample to all operator interfaces.
8. System queues the sample for storage; the queue is written every 50 samples or 1 s.

**Extensions**

- 2a. `seq` is missing or not an integer: the system logs a warning and discards the sample; the use case ends.
- 4a. `t` is missing: the system uses the server receive time as `t`.
- 5a. No position in the sample: off-track and distance are stored as missing; lap timing is skipped for this sample.
- 6a. UC-06 completes a lap: the system stores and broadcasts the lap.

**Requirements**: FR-TEL-01..07. **Sequence**: D-07. **Data**: data dictionary section 2.

### UC-03 Monitor cars live

| Field | Content |
|---|---|
| Primary actor | Race director (also Operator) |
| Preconditions | Operator interface open in a browser. |
| Success guarantee | The user sees, for every car, its position, health and timing, never older than about 1 s, or a clear indication that it is stale. |

**Main success scenario**

1. User opens the Live view.
2. System sends the current state: connected cars and the running race, if any.
3. System draws the track from the active track description and places each car on it.
4. For each incoming sample the system updates the car's position, readouts and 60-second plots.
5. For each lap the system updates the timing table and adds the lap to the lap feed.
6. Once per second the system measures and shows the delay to the server.

**Extensions**

- 4a. No sample from a car for 1 s: the car is shown as *delayed*. After disconnection: *offline*.
- 4b. A car's battery falls below 6.8 V: its battery value is shown as a warning.
- 4c. A car is off track: the map and the readout say so.
- \*a. The browser loses the server connection: the interface shows *disconnected* and reconnects with back-off up to 5 s; on reconnection it receives the state again (step 2).
- \*b. The user hovers or taps the "?" next to any value: the system shows its explanation (FR-HLP-01).

**Requirements**: FR-LIV-01..08, FR-HLP-01, NFR-SAF-02.

### UC-04 Drive a car manually

| Field | Content |
|---|---|
| Primary actor | Operator |
| Stakeholders and interests | Operator: immediate, predictable response. Everyone at the track: the car stops when the operator lets go. Analyst: every command and its delay recorded. |
| Preconditions | The car is connected in manual mode (UC-01). |
| Success guarantee | The car applies the operator's commands; each command's delay is measured and stored. |
| Minimal guarantee | When the operator lets go, the tab is hidden or the link drops, the car stops applying throttle within 0.5 s. |

**Main success scenario**

1. Operator opens the Drive view and selects a car.
2. System shows the car on the map and its readouts.
3. Operator chooses a power limit (40, 70 or 100 %).
4. Operator holds a key or on-screen lever.
5. Interface sends `control` with throttle and steering scaled by the power limit, its send time and the latest server round trip; it repeats every 100 ms while held and on every change, at most 30 per second.
6. System clamps the values, numbers the command and forwards it to the car.
7. Car applies the command and acknowledges it.
8. System records the command with its acknowledgement delay and returns the acknowledgement to the interface.
9. Interface shows the command delay (p95 over 5 s) and the throttle and steering the car reports applying.
10. Operator releases; the interface sends a zero command.

**Extensions**

- 1a. The car is in auto mode: the interface states that commands are ignored; commands are logged but not forwarded.
- 5a. The tab is hidden or the window loses focus: the interface sends a zero command and stops sending.
- 7a. No acknowledgement within 2 s: the command is recorded as unacknowledged.
- 7b. The car receives no command for 0.5 s: the car cuts throttle by itself (NFR-SAF-01).
- 9a. Command delay p95 exceeds 100 ms: the value is shown as a warning.

**Requirements**: FR-CTL-01..10, NFR-PERF-01, NFR-SAF-01. **Sequence**: D-08.

### UC-06 Time and validate laps

| Field | Content |
|---|---|
| Primary actor | none (included by UC-02 and UC-07) |
| Success guarantee | Every completed circuit is recorded once, with an accurate time and a validity flag; nothing else is recorded as a lap. |

**Main success scenario**

1. System receives a located position for a car (UC-02 step 6).
2. System computes how far along the centreline the car moved since the previous sample.
3. If the car is off track, the system adds the elapsed time to the lap's off-track time.
4. The car crosses the start/finish line forwards having covered at least 90 % of the track since its previous crossing.
5. System interpolates the crossing instant between the two samples.
6. System records the lap: number, time (crossing minus previous crossing), validity (off-track time ≤ 0.25 s), off-track time.
7. System starts timing the next lap from the crossing instant.

**Extensions**

- 2a. The movement is impossible (more than 1 m and faster than 15 m/s): the lap in progress is abandoned (D-10).
- 4a. The crossing comes after less than 90 % of the track: no lap; timing restarts from the crossing.
- 4b. The car crosses backwards: progress is reduced; no lap.
- 6a. The car also reported this lap: its own time is stored next to the server's if the crossings are within 1.5 s; otherwise the car's report is stored as unconfirmed.
- \*a. The car is reset: the lap in progress is abandoned.

**Requirements**: FR-LAP-01..07. **States**: D-10.

### UC-07 Run a race

| Field | Content |
|---|---|
| Primary actor | Race director |
| Preconditions | At least one car is connected; no race is running. |
| Success guarantee | All participating cars were timed from one start; the race ended by the agreed rule; the classification is stored. |

**Main success scenario**

1. Race director enters an optional name and lap target and presses Start race.
2. System creates the race.
3. System resets every connected car to the start line (UC-05).
4. System starts every car's lap timing at that car's start instant.
5. System announces the race to all operator interfaces.
6. Cars race; for every counted lap the system records the race lap number and race time (UC-06).
7. Interfaces show standings: position, laps, gap, last and best lap.
8. The first car completes the lap target; the system finishes the race, records each car's end time and announces the result.
9. (Any time during the race) a car that connects joins it, timed from its first sample.

**Extensions**

- 1a. A race is already running or no car is connected: the system refuses and says why (HTTP 409).
- 8a. No lap target: the race director presses Finish race.
- 8b. A car disconnects: its entry ends at its last sample; it stays in the classification.

**Requirements**: FR-RACE-01..07. **Sequence**: D-09.

### UC-08 Review session report

| Field | Content |
|---|---|
| Primary actor | Team analyst |
| Preconditions | At least one session recorded. |
| Success guarantee | The analyst sees every KPI of the session, computed by the data dictionary formulas. |

**Main success scenario**

1. Analyst opens the Dashboard; the system lists sessions, newest first.
2. Analyst selects a session.
3. System shows KPIs grouped as laps, speed and distance, forces and battery, data link and sensors, commands.
4. System shows the driven line coloured by speed, lap times (invalid laps hatched), and speed, acceleration and battery over time.

**Extensions**

- 2a. The session is still running: figures refresh every 5 s.
- 3a. A KPI cannot be computed (for example no position data): it is shown as unknown, not zero.
- 3b. The car reported laps the server could not confirm: they are listed separately and excluded from KPIs.
- 4a. Analyst exports data (UC-10).

**Requirements**: FR-ANA-01..05, FR-ANA-07.

---

## 4. Casual use cases

**UC-05 Reset car to start line.** The operator presses Reset (or R). The system forwards `reset` to the car whatever its mode, and abandons the lap in progress. The simulator moves the car to the line and stops it; a real car may ignore the message and must be carried back. Requirements: FR-CTL-11, FR-LAP-05.

**UC-09 Review race results.** The analyst opens Dashboard → Races and selects a race. The system shows the classification (position, laps, total time, gap, best and average lap, top speed, distance, off-track time, packet loss, delay), the lines driven by all cars, lap time per lap and speed over time for all cars on shared axes. Requirements: FR-RACE-06, FR-RACE-07, FR-ANA-06.

**UC-10 Export data (CSV).** From a session or race report the analyst downloads telemetry, laps or race results as CSV. Values equal the stored values; missing readings are empty fields. Requirements: FR-EXP-01, FR-EXP-02.

**UC-11 Configure track.** The administrator writes a JSON file with name, GNSS anchor, width and closed centreline in metres (point 0 on the start/finish line, points in driving order), sets `F163_TRACK` to its path and starts the server. The system validates the file and refuses to start on an invalid track; the interfaces draw the new track. Requirements: FR-TRK-01..03.
