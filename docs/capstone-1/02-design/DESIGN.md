---
title: "Software Design Description: F163 Ground Station"
version: "0.4 (in progress)"
date: "2026-11-27"
---

# Software Design Description: F163 Ground Station

| | |
|---|---|
| Document ID | F163-SEN-SDD |
| Version | 0.4, work in progress (Design phase, week 1 of 2) |
| Structure | IEEE 1016-2009 design viewpoints |
| Input | SRS v2.0 and data dictionary v1.0 |
| Supersedes | `docs/ARCHITECTURE.md` (its technology decisions are kept as ADR-001…003) |

## 0. Status of this document

| Viewpoint (IEEE 1016 §5) | Section | Diagrams | Status |
|---|---|---|---|
| Context | 1 | D-01 | Done |
| Composition | 2 | D-05 | Done |
| Logical (classes) | 3 | D-03, D-12 | Server done; web client and simulator planned for W2 |
| Information | 4 | D-04 | Done (details in the data dictionary) |
| Interface | 5 | – | Done by reference to the interface contract |
| Interaction | 6 | D-07, D-08, D-09 | Three main scenarios done; error scenarios W2 |
| State dynamics | 7 | D-10, D-11 | Done for lap timing and sessions; operator interface states W2 |
| Deployment | 8 | D-06 | Done |
| Design rationale | 9 | – | ADR-001…003 carried over; ADR-004…006 to be written W2 |
| Algorithm | 10 | – | Lap timing and KPI algorithms described; complexity analysis W2 |

## 1. Context viewpoint

The ground station is one of three subsystems of F163 (D-01). It has four external interfaces: IF-1 to the vehicles, IF-2 and IF-3 to browsers, IF-4 the track file. Requirement allocation: all FR-* of the SRS are allocated to the ground station except NFR-SAF-01, which is allocated to the vehicle.

![D-01 System context](../diagrams/out/D01-system-context.png)

## 2. Composition viewpoint

![D-05 Component view](../diagrams/out/D05-component-view.png)

| Component | Responsibility | Requirements | Prototype module |
|---|---|---|---|
| Vehicle gateway | Accept IF-1, validate and sanitise messages, drive the per-sample pipeline | FR-VL, FR-TEL, FR-LAP-06 | `server/app/ws_car.py` |
| Operator gateway | Accept IF-2, relay commands with numbering, relay resets, answer pings | FR-CTL-06…09, FR-CTL-11, FR-LIV-07 | `server/app/ws_ui.py` |
| Session and fan-out state | Registry of connected cars and interfaces; broadcast | FR-VL-05, FR-VL-07, FR-TEL-07 | `server/app/state.py` |
| Lap timing | Locate positions on the track; detect and validate laps | FR-TEL-05, FR-LAP-01…05 | `server/app/laps.py`, `track.py` |
| Race control | Start, join, finish races | FR-RACE | `server/app/race.py` |
| Storage and KPI engine | Single owner of the database; batched writes; KPI formulas | FR-TEL-06, FR-ANA, NFR-MNT-01 | `server/app/db.py` |
| REST API | IF-3: sessions, KPIs, races, CSV, track | FR-ANA, FR-EXP, FR-TRK-03 | `server/app/api.py` |
| Track configuration | Load and validate IF-4 | FR-TRK-01, FR-TRK-02 | `server/app/track.py` |
| Connection manager (web) | One WebSocket per browser, reconnect, live store refreshed at 10 Hz | FR-LIV-02, FR-LIV-08, FR-CTL-10 | `web/src/lib/useConnection.ts`, `ws.ts` |
| Drive, Live, Dashboard views (web) | Present data and take operator input | FR-CTL, FR-LIV, FR-ANA-05…07, FR-HLP | `web/src/views/*` |

**Dependency rule.** Gateways and the API may call state, lap timing, race control and storage; nothing calls the gateways. Only storage touches the database (NFR-MNT-01). The web client depends only on IF-2 and IF-3.

## 3. Logical viewpoint

### 3.1 Domain model

The domain model (D-03) is implementation-independent and is the vocabulary of the SRS.

![D-03 Domain model](../diagrams/out/D03-domain-model.png)

### 3.2 Server design classes

![D-12 Server design classes](../diagrams/out/D12-class-server.png)

Design notes:

- `AppState` is the only shared mutable state. All handlers run on one asyncio event loop and do not block, so an update to it is never interleaved with another.
- `CarConn` holds everything that lives for one vehicle connection, including its `LapTracker` and the commands awaiting acknowledgement, keyed by `cseq`.
- `Track` is immutable after construction; `locate()` searches ±40 segments around the previous segment and falls back to a full search when the result is more than 2 m away, so a 20 Hz stream costs O(1) per sample.
- `Database` owns one writer task with a queue; reads open their own connections. This keeps SQLite's single-writer rule without locking in handlers.

### 3.3 Web client and simulator classes

Planned for W2 (owner per `00-process/TASKS.md`).

## 4. Information viewpoint

![D-04 Logical data model](../diagrams/out/D04-er-data-model.png)

Every attribute, unit, range and rule is defined in `../01-requirements/DATA-DICTIONARY.md`. Indexes: `telemetry(session_id, t)`, `laps(session_id)`, `laps(race_id)`, `control_log(session_id)`. Schema evolution adds nullable columns only, so older databases upgrade in place (NFR-MNT-04).

## 5. Interface viewpoint

Message-level definitions are in `docs/CONTRACT.md` (v1.1, proposed). Summary:

| Interface | Transport | Direction | Messages |
|---|---|---|---|
| IF-1 `/ws/car` | WebSocket, JSON | car → server | `hello`, `telemetry` (20 Hz), `lap`, `control_ack` |
| | | server → car | `hello_ack`, `control` (≤ 30 Hz, numbered), `reset` |
| IF-2 `/ws/ui` | WebSocket, JSON | browser → server | `hello`, `control`, `reset`, `ping` |
| | | server → browser | `state`, `telemetry`, `lap`, `race`, `car_connected`, `car_disconnected`, `control_ack`, `pong` |
| IF-3 `/api/*` | HTTP, JSON and CSV | browser → server | `GET /track`, `/sessions`, `/sessions/{id}/telemetry[.csv]`, `/laps[.csv]`, `/kpis`, `/races`, `/races/{id}`, `/races/{id}/results.csv`; `POST /races`, `/races/{id}/finish` |
| IF-4 track file | JSON file | admin → server | `{name, anchor, width_m, centerline}` |

## 6. Interaction viewpoint

### 6.1 Vehicle connects and streams telemetry (UC-01, UC-02, UC-06)

![D-07](../diagrams/out/D07-seq-connect-telemetry.png)

Live fan-out (step 13) does not wait for storage (step 12), which is what makes FR-TEL-07 and NFR-PERF-03 achievable while writes are batched.

### 6.2 Manual drive command with acknowledgement (UC-04)

![D-08](../diagrams/out/D08-seq-manual-control.png)

Two round trips are measured, each on a single clock: browser ↔ server (`ui_rtt_ms`, from ping) and server ↔ car (`ack_rtt_ms`, monotonic). The one-way estimate is their sum divided by two. The browser also measures the full loop on its own clock for the live display. No measurement subtracts timestamps from two different machines.

### 6.3 Race from start to automatic finish (UC-07)

![D-09](../diagrams/out/D09-seq-race.png)

## 7. State dynamics viewpoint

### 7.1 Lap tracker (one per car)

![D-10](../diagrams/out/D10-state-lap-tracker.png)

### 7.2 Vehicle session

![D-11](../diagrams/out/D11-state-session.png)

## 8. Deployment viewpoint

![D-06](../diagrams/out/D06-deployment.png)

| Node | Software | Notes |
|---|---|---|
| Trackside laptop | Python 3.10+, uvicorn, FastAPI server, SQLite file; simulator processes in fall | Single process server; one simulator process per simulated car |
| Browser (laptop, phone) | Static web bundle | Served by Vite in development, by any static server in production |
| Car onboard computer (spring) | CMP stack with an IF-1 client | Over Wi-Fi on the track LAN (AS-02) |

## 9. Design rationale

| ID | Decision | Alternatives considered | Reason | Status |
|---|---|---|---|---|
| ADR-001 | FastAPI on uvicorn for the server | Node.js + Express | Async WebSocket and HTTP in one process; same language as the CMP lane; schema validation | Accepted (from `ARCHITECTURE.md` §4.1) |
| ADR-002 | SQLite, batched writes, single writer | TimescaleDB, InfluxDB | 40 rows/s is far within SQLite's range; zero administration at the track; storage isolated for a later swap | Accepted (§4.2) |
| ADR-003 | WebSocket with JSON for car and browser | Raw UDP, MQTT | One transport for both links; browsers support it natively; readable frames | Accepted (§4.3) |
| ADR-004 | The server, not the car, is the lap authority | Car reports laps (v1) | One authority makes cars comparable; the prototype showed false laps from car-side detection | Proposed; open issue OI-05 |
| ADR-005 | The track is configuration (IF-4), not code | Track hard-coded in server and UI | A new venue needs no code change; one description shared by timing and drawing | Proposed |
| ADR-006 | Measure latency by command acknowledgement | Infer from telemetry echo; NTP-synchronised timestamps | Echo is quantised to 50 ms; clocks of different machines cannot be trusted | Proposed |

## 10. Algorithms

### 10.1 Lap detection (FR-LAP-01…05)

For each sample: project the position onto the centreline polyline to get distance along it, *s*, and distance from it, *d*. Let *Δs* be the change in *s* since the previous sample, wrapped to (−L/2, L/2] where *L* is the track length. If |*Δs*| exceeds max(1 m, 15 m/s × Δt) the sample is a jump: abandon the lap. Otherwise add *Δs* to the lap's progress and, if *d* > width/2, add Δt to off-track time. A forward crossing happens when *s_prev + Δs ≥ L*; its instant is interpolated as *t_prev + Δt × (L − s_prev)/Δs*. A lap is recorded when progress ≥ 0.9 *L*.

### 10.2 KPIs (FR-ANA-02)

KPIs are computed in two passes over the session's samples ordered by `seq`: an aggregate pass (counts, extremes, sensor errors) and a window pass using the previous sample (gaps, distance, moving time, off-track time). Both are single SQL queries; cost is O(n) in the number of samples, about 12 000 for a 10-minute run.
