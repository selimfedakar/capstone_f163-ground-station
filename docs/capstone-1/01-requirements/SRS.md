---
title: "Software Requirements Specification: F163 Ground Station"
subtitle: "Project 2627-F-163 Autonomous RC Car Racing Platform, Software Engineering lane"
version: "2.0 (requirements baseline, week 1 of the phase package)"
date: "2026-11-27"
---

# Software Requirements Specification: F163 Ground Station

| | |
|---|---|
| Document ID | F163-SEN-SRS |
| Version | 2.0, requirements baseline (supersedes `docs/SRS.md` v1.0 of 2026-11-14) |
| Status | Draft for advisor review |
| Course | SEN4991 Capstone Project I, Fall 2026-2027, Bahçeşehir University |
| Advisors | Serkan Şimşek, Tarkan Aydın, Ercan Ertürk |
| SEN lane | Ahmet Selim Fedakar, Cüneytemir Çiftsüren, Ziya Doğan Kuş |
| Other lanes | Computer Engineering: Mithatcan Temizkan, Ali Berkay Dağdeviren. Mechatronics: Almila Özel, Mert Erol İzmirlioğlu |
| Structure | ISO/IEC/IEEE 29148:2018, clause 9.6 (SRS content), adapted to the capstone scope |

## Revision history

| Version | Date | Change | Prepared by | Reviewed by |
|---|---|---|---|---|
| 1.0 | 2026-11-14 | First SRS, 28 FR + 12 NFR, IEEE 830 style (`docs/SRS.md`) | A. S. Fedakar | SEN lane |
| 2.0 | 2026-11-27 | Restructured to ISO/IEC/IEEE 29148. Added stakeholder needs, rationale, fit criteria, priority and verification method to every requirement. Added lap timing, race, command acknowledgement, sensor-error and export requirements found while prototyping. Moved data definitions to the data dictionary and traceability to its own matrix. | C. Çiftsüren | pending: A. S. Fedakar, Z. D. Kuş, advisors |

---

## 1. Introduction

### 1.1 Purpose

This document specifies **what** the F163 ground station must do and **how well**, in a form that a developer who was not part of the team could implement and verify with the same result. It is the exit artefact of the Requirements phase (see `00-process/PROCESS.md`) and the input to the Design phase.

Every requirement in section 3 is:

- **Uniquely identified** and never renumbered (deleted requirements keep their ID with status *Deleted*).
- **Singular** (one "shall" per requirement) and **testable** through a stated *fit criterion*.
- **Justified** by a rationale and a source (a stakeholder need, an interface, or a constraint).
- **Assigned** a priority and a verification method.
- **Traced** forward to use cases, design elements and tests in `TRACEABILITY.md`.

### 1.2 Scope

The F163 platform is built by three lanes (Figure D-01). This SRS covers only the **ground station**, the software owned by the Software Engineering (SEN) lane. The ground station:

1. lets an operator drive a car from a web or mobile browser with low command latency;
2. receives, validates and stores every telemetry sample the cars send;
3. times and validates laps and runs races between several cars;
4. computes post-race key performance indicators (KPIs) and exports the data.

**Out of scope** (owned by other lanes): car hardware, sensors and actuators, the wireless link, the onboard computer software, autonomous driving and racing strategy. The ground station treats a car as a peer that obeys interface IF-1.

**Out of scope for this release**: user accounts and authentication, more than one server, a native mobile application, and databases other than SQLite.

![D-01 System context](../diagrams/out/D01-system-context.png)

### 1.3 Product overview

#### 1.3.1 Product perspective

The ground station sits between the cars (through IF-1) and the people at the track (through IF-2 and IF-3). It is the only place where data from all cars comes together, which is why lap timing and race classification belong to it rather than to each car.

During the fall semester no car hardware exists. A **simulator** that implements IF-1 stands in for the cars; it is a test fixture of this lane, not a product requirement (requirements on it are in section 3.10).

#### 1.3.2 Product functions (summary)

| Function group | Requirement prefix | Use cases |
|---|---|---|
| Vehicle link and sessions | FR-VL | UC-01 |
| Telemetry ingestion and storage | FR-TEL | UC-02 |
| Lap timing and validation | FR-LAP | UC-06 |
| Manual control and command safety | FR-CTL | UC-04, UC-05 |
| Live monitoring | FR-LIV | UC-03 |
| Races | FR-RACE | UC-07, UC-09 |
| Post-race analytics | FR-ANA | UC-08, UC-09 |
| Data export | FR-EXP | UC-10 |
| Track configuration | FR-TRK | UC-11 |
| In-interface explanations | FR-HLP | all UI use cases |

#### 1.3.3 User characteristics

| User class | Typical person | Skills assumed | Main goal |
|---|---|---|---|
| Operator | Team member driving a car by hand | Can use a browser; no software knowledge | Drive safely with immediate response |
| Race director | Team member or advisor running a heat | Knows the race rules | Start, follow and finish races fairly |
| Team analyst | CMP or SEN member after a run | Reads charts; may open CSV in a spreadsheet or Python | Understand performance and faults |
| Track administrator | SEN member setting up a venue | Can edit a JSON file | Describe the real track once |

One person may hold several roles. There is no login (constraint C-05).

#### 1.3.4 Limitations

- Lap timing and track limits are only as good as the position the car reports (assumption AS-03, open issue OI-01).
- The system runs on a trusted local network; it does not defend against a hostile client.

### 1.4 Definitions

| Term | Definition |
|---|---|
| Car, vehicle | A peer connected on IF-1: the simulator now, the CMP onboard stack later. |
| Session | Everything recorded between one vehicle connection and its disconnection. |
| Telemetry sample | One message from a car describing its state at one instant (data dictionary section 2). |
| Lap | One full circuit of the track, from one forward crossing of the start/finish line to the next. |
| Valid lap | A lap during which the car spent at most 0.25 s outside track limits in total. |
| Off track | Farther from the track centreline than half the track width. |
| Race | A group of cars timed from one common start and ranked. |
| Command delay | Time from the operator's command leaving the browser until the car's acknowledgement returns. |
| Sensor error | A reading that is missing or physically implausible (data dictionary section 4). |
| Packet loss | A telemetry sample that never arrived, detected by a gap in `seq`. |
| p50, p95 | 50th and 95th percentile, nearest-rank method. |

### 1.5 References

| ID | Document |
|---|---|
| R-1 | `docs/CONTRACT.md`, Interface Contract v1.1 (proposed): byte-level definition of IF-1 to IF-4 |
| R-2 | `01-requirements/USE-CASES.md`, use-case specifications |
| R-3 | `01-requirements/DATA-DICTIONARY.md`, data and KPI definitions |
| R-4 | `01-requirements/TRACEABILITY.md`, traceability and verification matrix |
| R-5 | `02-design/DESIGN.md`, software design description (in progress) |
| R-6 | SEN4991 project description for 2627-F-163, SEN responsibilities (announced 2026-10-30) |
| R-7 | ISO/IEC/IEEE 29148:2018, Requirements engineering |
| R-8 | IEEE 1016-2009, Software design descriptions |

### 1.6 Conventions

- **"shall"** marks a requirement; "should" a recommendation; "will" a statement of fact.
- **Priority** (MoSCoW): **M** must (release fails without it), **S** should, **C** could, **W** won't in this release.
- **Verification method**: **T** test (automated or scripted), **D** demonstration, **I** inspection, **A** analysis.
- **Status**: *Proposed*, *Agreed* (by the SEN lane and advisor), *Prototype-verified* (an automated test in the feasibility prototype passes), *Deleted*.
- Units are SI. Times are Unix seconds (UTC) unless stated.

---

## 2. Stakeholders and stakeholder needs

### 2.1 Stakeholders

| ID | Stakeholder | Interest |
|---|---|---|
| SH-1 | Advisors (S. Şimşek, T. Aydın, E. Ertürk) | A disciplined, documented, reproducible engineering process; a working platform by the end of Capstone II |
| SH-2 | SEN lane | A buildable, testable specification |
| SH-3 | CMP lane | A clear contract for what the car must send and accept |
| SH-4 | Mechatronics lane | Known bandwidth and latency needs of the wireless link |
| SH-5 | Operators, race directors, analysts | Usable tools at the track |

### 2.2 Stakeholder needs

Stakeholder needs are the "why". Every functional requirement traces to at least one need.

| ID | Need | Source |
|---|---|---|
| SN-01 | An operator can drive a car from a web or mobile interface with low command latency. | R-6, item 1 |
| SN-02 | All sensor telemetry (IMU, GNSS, speed, battery) is captured in real time into a database. | R-6, item 2 |
| SN-03 | After a run, KPIs such as lap times, maximum speed and sensor error rates are computed and shown. | R-6, item 3 |
| SN-04 | Several cars can race each other and be compared fairly. | Project title "racing platform"; SEN lane meeting 2026-11-20 |
| SN-05 | The people at the track can see, at any moment, whether every car is connected, healthy and safe. | SH-5; safety |
| SN-06 | Every number shown can be explained: what it means and how it was computed. | Advisor review 2026-11-20; SH-5 |
| SN-07 | Recorded data can be taken out of the system for further analysis. | SH-3 (tuning the autonomous stack) |
| SN-08 | The ground station works with the simulator now and with the real cars later without modification. | Lane split; R-1 |

---

## 3. Requirements

### 3.1 Vehicle link and sessions (FR-VL)

**FR-VL-01** The system shall accept vehicle connections on IF-1 and require the first message of a connection to be `hello` with a `car_id` and a `mode` of `manual` or `auto`.\
*Rationale:* the car must identify itself before any data can be attributed to it. *Fit criterion:* messages received before a valid `hello` are ignored and create no session; a `hello` without `car_id` or with another mode is rejected. *Priority* M, *verification* T, *source* SN-02, SN-08.

**FR-VL-02** On a valid `hello` the system shall open a new session and reply `hello_ack` containing the session identifier and the server time.\
*Rationale:* the session is the unit of every later analysis. *Fit criterion:* one new session record per accepted connection; reply received within 100 ms on the LAN. *Priority* M, *verification* T, *source* SN-02.

**FR-VL-03** The system shall record for each session the car identifier, mode, start time, end time and the software version (`fw`) the car reports.\
*Rationale:* an analyst must know which software was driving when comparing runs. *Fit criterion:* all five fields stored; `fw` may be absent. *Priority* M (S for `fw`), *verification* T, *source* SN-03.

**FR-VL-04** When a vehicle disconnects the system shall store all data received from it and close its session within 2 s.\
*Fit criterion:* after disconnect, the stored sample count equals the received sample count and the end time is set. *Priority* M, *verification* T, *source* SN-02, SN-05.

**FR-VL-05** If a vehicle connects with a `car_id` that already has an open connection, the system shall treat the new connection as the current one and must not let the old connection remove it.\
*Rationale:* a car that loses Wi-Fi briefly reconnects before the server notices the old socket is dead. *Priority* M, *verification* T, *source* SN-05.

**FR-VL-06** At start-up the system shall close every session left open by an earlier abnormal termination.\
*Rationale:* otherwise those sessions show as running forever. *Priority* S, *verification* T, *source* SN-03.

**FR-VL-07** The system shall support at least two vehicles connected at the same time, each with independent session, sequence numbering and lap timing.\
*Priority* M, *verification* T, *source* SN-04.

### 3.2 Telemetry ingestion and storage (FR-TEL)

**FR-TEL-01** The system shall accept telemetry samples in the format of IF-1 (R-1 section 2.2) at the nominal rate of 20 Hz per vehicle.\
*Priority* M, *verification* T, *source* SN-02.

**FR-TEL-02** The system shall discard a telemetry sample that has no integer sequence number `seq`, and shall store every other sample.\
*Rationale:* without `seq` neither ordering nor loss can be established. *Fit criterion:* a sample with `seq` absent or non-integer is not stored and is logged; all others are stored. *Priority* M, *verification* T, *source* SN-02.

**FR-TEL-03** The system shall store a missing or non-numeric sensor reading as *missing* (NULL), never as zero or as the previous value.\
*Rationale:* a zero speed or zero voltage would be read as real and corrupt every KPI. *Priority* M, *verification* T, *source* SN-02, SN-03.

**FR-TEL-04** The system shall stamp each stored sample with the server time at which it was received, in addition to the car's own time `t`.\
*Rationale:* data rate and link silences must be measured on one clock (data dictionary section 2). *Priority* M, *verification* T, *source* SN-03.

**FR-TEL-05** The system shall locate each sample's position on the configured track and store its distance along the centreline and whether it was off track.\
*Priority* M, *verification* T, *source* SN-03, SN-04.

**FR-TEL-06** The system shall persist samples in batches of at most 50 samples or 1 s, whichever comes first.\
*Rationale:* bounds data at risk on a crash to 1 s while keeping write load low. *Priority* S, *verification* T, *source* SN-02.

**FR-TEL-07** The system shall forward every accepted telemetry sample to all connected operator interfaces unchanged and independently of storage.\
*Rationale:* live views must not wait for disk writes. *Fit criterion:* a sample reaches the operator interfaces before its batch is written. *Priority* M, *verification* T, *source* SN-05.

### 3.3 Lap timing and validation (FR-LAP)

**FR-LAP-01** The system shall determine laps itself from the positions the car reports; a car's own lap report shall not by itself create a counted lap.\
*Rationale:* one authority makes laps comparable between cars and prevents the false 0.8 s laps observed in the prototype when a car circled on the line. *Priority* M, *verification* T, *source* SN-03, SN-04.

**FR-LAP-02** The system shall count a lap only when the car crosses the start/finish line in the direction of travel after covering at least 90 % of the track length since its previous crossing.\
*Fit criterion:* circling on the line, reversing over it, or crossing after a partial circuit produces no lap. *Priority* M, *verification* T, *source* SN-03.

**FR-LAP-03** The system shall time a lap from the interpolated instant of one line crossing to the next, on the car's clock, with a resolution of 1 ms.\
*Rationale:* interpolation between two 50 ms samples removes up to 50 ms of error; the car's clock removes network jitter. *Fit criterion:* for a car at constant speed the computed lap time differs from the true one by less than 5 ms. *Priority* M, *verification* T, *source* SN-03.

**FR-LAP-04** The system shall mark a lap invalid when the car was off track for more than 0.25 s in total during it, and shall store the off-track time with the lap.\
*Priority* M, *verification* T, *source* SN-04.

**FR-LAP-05** The system shall abandon the lap in progress, without recording it, when the car is reset or its position jumps further than a car can drive (more than 1 m and faster than 15 m/s).\
*Priority* M, *verification* T, *source* SN-03.

**FR-LAP-06** When a car reports a lap of its own, the system shall store it next to the matching server-timed lap if one exists within 1.5 s, and otherwise store it as *unconfirmed*, show it as such, and exclude it from every KPI.\
*Rationale:* the car's report is a cross-check that reveals faults in either timer. *Priority* S, *verification* T, *source* SN-03.

**FR-LAP-07** The system shall broadcast each lap to the operator interfaces with its number, time, validity, off-track time and, during a race, its race lap number and race time.\
*Priority* M, *verification* T, *source* SN-05.

### 3.4 Manual control and command safety (FR-CTL)

**FR-CTL-01** The operator interface shall let the operator choose one connected car and command its throttle and steering, each in the range -1 to +1, where negative steering means left.\
*Priority* M, *verification* T/D, *source* SN-01.

**FR-CTL-02** The operator interface shall command the car only while the operator holds a key or on-screen control, and shall send a zero command on release.\
*Rationale:* hold-to-drive is how RC transmitters behave and fails safe. *Priority* M, *verification* D, *source* SN-01, SN-05.

**FR-CTL-03** The operator interface shall send commands when the value changes and every 100 ms while it is non-zero, never faster than 30 commands per second.\
*Priority* M, *verification* T, *source* SN-01.

**FR-CTL-04** The operator interface shall offer power limits of 40 %, 70 % and 100 % of full throttle.\
*Priority* S, *verification* D, *source* SN-01, SN-05.

**FR-CTL-05** The operator interface shall send a zero command and stop commanding when the browser tab is hidden or loses focus.\
*Priority* M, *verification* D, *source* SN-05.

**FR-CTL-06** The system shall clamp throttle and steering to [-1, +1] before forwarding them.\
*Priority* M, *verification* T, *source* SN-05.

**FR-CTL-07** The system shall forward commands only to cars in manual mode and shall log every command, forwarded or not.\
*Priority* M, *verification* T, *source* SN-01, SN-03.

**FR-CTL-08** The system shall number each forwarded command, measure the time until the car acknowledges it, and record that time with the command.\
*Rationale:* the latency requirement NFR-PERF-01 cannot be verified without measuring it. *Priority* M, *verification* T, *source* SN-01.

**FR-CTL-09** The system shall count a forwarded command as lost when no acknowledgement arrives within 2 s, and shall report the loss figure as unknown for a car that never acknowledges.\
*Priority* S, *verification* T, *source* SN-03.

**FR-CTL-10** The operator interface shall display the current command delay as the 95th percentile of the last 5 s of measurements.\
*Priority* M, *verification* D, *source* SN-01, SN-06.

**FR-CTL-11** The operator interface shall let the operator send a *reset* that asks a car to return to the start line and stop.\
*Priority* S, *verification* T, *source* SN-05.

### 3.5 Live monitoring (FR-LIV)

**FR-LIV-01** The operator interface shall show every connected car on a top-down map of the track, at its reported position and heading.\
*Priority* M, *verification* D, *source* SN-05.

**FR-LIV-02** The operator interface shall show, for every car, its connection state as one of *live*, *delayed* (no sample for 1 s) or *offline*.\
*Priority* M, *verification* T/D, *source* SN-05.

**FR-LIV-03** The operator interface shall show for the selected car: speed, battery voltage, applied throttle and steering, forward and sideways acceleration, heading, turn rate, last and best lap, lap count, and the latest sequence number.\
*Priority* M, *verification* D, *source* SN-05.

**FR-LIV-04** The operator interface shall warn when a car's battery is below 6.8 V.\
*Priority* M, *verification* D, *source* SN-05.

**FR-LIV-05** The operator interface shall indicate when a car is off track.\
*Priority* S, *verification* D, *source* SN-04.

**FR-LIV-06** The operator interface shall plot the last 60 s of speed, battery, throttle, steering and forward and sideways acceleration for all cars together.\
*Priority* S, *verification* D, *source* SN-05.

**FR-LIV-07** The operator interface shall show the round-trip delay to the server, refreshed at least once per second.\
*Priority* M, *verification* D, *source* SN-05.

**FR-LIV-08** The operator interface shall reconnect by itself after a connection loss, waiting at most 5 s between attempts.\
*Priority* M, *verification* T, *source* SN-05.

### 3.6 Races (FR-RACE)

**FR-RACE-01** The race director shall be able to start a race with an optional name and an optional lap target of 1 to 500 laps.\
*Priority* M, *verification* T, *source* SN-04.

**FR-RACE-02** The system shall refuse to start a race when one is already running or no car is connected, and shall say why.\
*Priority* M, *verification* T, *source* SN-04.

**FR-RACE-03** On a race start the system shall reset every connected car to the start line and time every car from the same start instant.\
*Priority* M, *verification* T, *source* SN-04.

**FR-RACE-04** A car that connects during a race shall join it and be timed from its first sample.\
*Priority* S, *verification* T, *source* SN-04.

**FR-RACE-05** The system shall finish a race automatically when the first car completes the lap target, or when the race director finishes it.\
*Priority* M, *verification* T, *source* SN-04.

**FR-RACE-06** The system shall classify cars by laps completed (more first) and, on equal laps, by the time their last lap was completed (earlier first), and show the gap to the leader in seconds or in laps.\
*Priority* M, *verification* T, *source* SN-04.

**FR-RACE-07** The system shall keep every race and its classification after it finishes.\
*Priority* M, *verification* T, *source* SN-03, SN-04.

### 3.7 Post-race analytics (FR-ANA)

**FR-ANA-01** The system shall list all sessions, newest first, with car, mode, start time and duration, and mark sessions still running.\
*Priority* M, *verification* T, *source* SN-03.

**FR-ANA-02** The system shall compute for a session every KPI defined in the data dictionary section 5, using exactly the formulas given there.\
*Rationale:* the formulas are part of the requirement, so any implementation gives the same numbers. *Priority* M, *verification* T, *source* SN-03.

**FR-ANA-03** The system shall report sensor error rate and packet loss as separate figures, and sensor errors per sensor.\
*Priority* M, *verification* T, *source* SN-03.

**FR-ANA-04** The system shall report a KPI as *unknown* rather than zero when the data needed to compute it is absent.\
*Priority* M, *verification* T, *source* SN-03, SN-06.

**FR-ANA-05** The session report shall show the line the car drove on the track map coloured by speed, the lap times with invalid laps distinguished, and speed, acceleration and battery over time.\
*Priority* S, *verification* D, *source* SN-03.

**FR-ANA-06** The race report shall show the classification, the lines driven by each car, and lap times per lap and speed over time for all cars on shared axes.\
*Priority* S, *verification* D, *source* SN-04.

**FR-ANA-07** Reports of running sessions and races shall refresh at least every 5 s.\
*Priority* C, *verification* D, *source* SN-05.

### 3.8 Data export (FR-EXP)

**FR-EXP-01** The system shall export a session's full telemetry, a session's laps, and a race's classification as CSV files with a header row.\
*Priority* M, *verification* T, *source* SN-07.

**FR-EXP-02** Exported values shall be identical to the stored values, with missing readings as empty fields.\
*Priority* M, *verification* T, *source* SN-07.

### 3.9 Track configuration (FR-TRK)

**FR-TRK-01** The system shall read the track (name, GNSS anchor, width and closed centreline in metres) from a file named by configuration, and use the simulator track when none is given.\
*Rationale:* moving to a real venue must not require a code change. *Priority* M, *verification* T, *source* SN-08.

**FR-TRK-02** The system shall reject a track with fewer than three centreline points, a non-positive width, or coincident consecutive points, and shall not start with it.\
*Priority* S, *verification* T, *source* SN-08.

**FR-TRK-03** The system shall provide the active track to the operator interfaces, which shall draw it from that description only.\
*Priority* M, *verification* T, *source* SN-08.

### 3.10 In-interface explanations (FR-HLP)

**FR-HLP-01** Every value shown in the operator interface shall have an explanation, available on hover or tap, stating what it means and how it is computed, in Turkish.\
*Priority* M, *verification* I, *source* SN-06.

**FR-HLP-02** The explanation of a computed value shall agree with its definition in the data dictionary.\
*Priority* M, *verification* I, *source* SN-06.

### 3.11 Simulator (test fixture) requirements (FR-SIM)

The simulator is not delivered to users but the requirements below make results with it reproducible.

**FR-SIM-01** The simulator shall implement IF-1 exactly as a real car must, including acknowledgement and reset.

**FR-SIM-02** The simulator shall model the car as a kinematic bicycle at 20 Hz and report IMU readings derived from its motion.

**FR-SIM-03** The simulator shall offer an autopilot that completes laps, a manual mode with a 0.5 s command timeout, a pace factor, and injected packet loss and sensor faults at given probabilities.

All three: priority M, verification T, source SN-08.

### 3.12 Performance requirements (NFR-PERF)

| ID | Requirement | Fit criterion | Pri | Ver |
|---|---|---|---|---|
| NFR-PERF-01 | One-way command latency shall be at most 100 ms at the 95th percentile on the track LAN. | `latency_p95_ms` ≤ 100 over a 5-minute manual drive with two cars connected and a phone as second client | M | T |
| NFR-PERF-02 | The system shall sustain 20 Hz from each of two cars for 10 minutes without losing a sample at the server. | stored samples = received samples; every `seq` gap is attributable to injected loss | M | T |
| NFR-PERF-03 | A live sample shall reach the operator interface within 100 ms of arriving at the server (p95). | measured on loopback with two cars | S | T |
| NFR-PERF-04 | The KPI report of a 10-minute session shall be returned within 500 ms. | about 12 000 samples, demo laptop | M | T |
| NFR-PERF-05 | The session report of a 10-minute session shall be fully displayed within 3 s. | demo laptop, Chrome | S | T |

### 3.13 Usability requirements (NFR-USE)

| ID | Requirement | Fit criterion | Pri | Ver |
|---|---|---|---|---|
| NFR-USE-01 | The interface shall be usable on a phone 375 px wide. | no horizontal scrolling on any view; all controls reachable | M | T/D |
| NFR-USE-02 | Touch targets shall be at least 44 × 44 px. | inspection of every interactive element | M | I |
| NFR-USE-03 | A first-time operator shall be able to drive a car within 2 minutes without instructions beyond the screen. | 3 of 3 untrained users in a hallway test | S | D |
| NFR-USE-04 | Text shall be readable outdoors. | text contrast ratio ≥ 4.5:1 | S | I |

### 3.14 Reliability and safety requirements (NFR-REL, NFR-SAF)

| ID | Requirement | Fit criterion | Pri | Ver |
|---|---|---|---|---|
| NFR-REL-01 | Loss of an operator interface shall not affect cars, other interfaces, or recording. | kill a browser mid-run; recording continues without gaps | M | T |
| NFR-REL-02 | A malformed message from any peer shall be ignored without closing other connections. | fuzz test with invalid JSON and wrong types | M | T |
| NFR-REL-03 | A server restart shall lose at most the last 1 s of telemetry. | kill -9 during a run; compare stored vs sent | S | T |
| NFR-SAF-01 | A car shall stop applying throttle when it receives no command for 0.5 s. (Allocated to the vehicle: CMP lane and simulator.) | measured on the simulator | M | T |
| NFR-SAF-02 | The operator shall see within 1 s that a car's link is stale. | state changes to *delayed* at 1 s | M | T |

### 3.15 Maintainability and portability (NFR-MNT)

| ID | Requirement | Fit criterion | Pri | Ver |
|---|---|---|---|---|
| NFR-MNT-01 | All storage access shall go through one module, so the database can be replaced without changing interfaces or handlers. | inspection of imports | M | I |
| NFR-MNT-02 | The complete system shall start from a clean checkout with documented commands and no manual database setup. | a person outside the team follows the README successfully | M | D |
| NFR-MNT-03 | Every M-priority functional requirement shall be covered by at least one automated test. | traceability matrix has no empty test cell for M requirements | M | I |
| NFR-MNT-04 | An older database shall be upgraded in place when the schema gains columns. | test with a v1 database file | S | T |

### 3.16 External interface requirements

The exact message formats are in R-1; this section states the requirement level.

| ID | Interface | Between | Requirement |
|---|---|---|---|
| IF-1 | Vehicle link | Car and server | WebSocket `/ws/car`, JSON text frames, as R-1 section 2. Messages: `hello`, `hello_ack`, `telemetry`, `lap`, `control`, `control_ack`, `reset`. |
| IF-2 | Operator link | Browser and server | WebSocket `/ws/ui`, JSON, as R-1 section 3. Messages: `state`, `telemetry`, `lap`, `race`, `car_connected`, `car_disconnected`, `control`, `control_ack`, `reset`, `ping`, `pong`. |
| IF-3 | Analytics API | Browser and server | HTTP REST `/api/*`, JSON and CSV, as R-1 section 4. |
| IF-4 | Track file | Administrator and server | JSON file named by `F163_TRACK`, as R-1 section 4.1. |

Every change to IF-1 shall be agreed with the CMP lane and raise the contract version (constraint C-03).

### 3.17 Data requirements

Every stored item, its unit, range, source and use, and every KPI formula, are defined in R-3 (data dictionary). Those definitions are part of this specification.

### 3.18 Design constraints

| ID | Constraint | Reason |
|---|---|---|
| C-01 | The operator interface runs in a standard browser (Chrome, Safari) on laptop and phone. | No app-store distribution in the capstone timeline |
| C-02 | Server in Python 3.10 or later. | Shared language with the CMP lane |
| C-03 | IF-1 changes require agreement of the CMP lane and a version bump. | Cross-lane integration |
| C-04 | Storage is a single SQLite file. | Zero administration on a trackside laptop |
| C-05 | No authentication in this release; the system runs on a trusted LAN. | Scope |
| C-06 | All open-source dependencies shall have licences allowing academic use. | University policy |

### 3.19 Assumptions and dependencies

| ID | Assumption or dependency | Owner | If false |
|---|---|---|---|
| AS-01 | At most four cars run at once. | SEN | Re-check NFR-PERF-02 |
| AS-02 | The wireless link carries IP traffic (Wi-Fi). | Mechatronics | A car-side bridge is needed (OI-02) |
| AS-03 | The car reports position accurate to about 0.2 m in the track frame. | CMP, Mechatronics | FR-LAP and FR-TEL-05 cannot be met on a 1.6 m wide track (OI-01) |
| AS-04 | The car timestamps samples with a monotonic clock. | CMP | Lap times may jump |
| DEP-01 | CMP provides an onboard build that speaks IF-1. | CMP | Integration test slips to spring |

---

## 4. Verification

Each requirement's method is given above. The detailed mapping requirement → test case → result is in R-4. Acceptance tests for the end of Capstone I:

| ID | Acceptance test | Requirements |
|---|---|---|
| AT-01 | Two simulated cars connect; both appear live on the map and in the timing table. | FR-VL-01..07, FR-LIV-01, FR-LIV-02 |
| AT-02 | An operator drives one car on a laptop and on a phone; command delay p95 ≤ 100 ms. | FR-CTL-*, NFR-PERF-01, NFR-USE-01 |
| AT-03 | A 3-lap race between two cars finishes by itself with a correct classification. | FR-RACE-*, FR-LAP-* |
| AT-04 | A car driven wide is shown off track and its lap is marked invalid. | FR-LAP-04, FR-LIV-05 |
| AT-05 | A 10-minute two-car run with 1 % injected loss and 1 % sensor faults reports both figures separately and within 0.2 percentage points of the injected rates. | FR-ANA-02, FR-ANA-03, NFR-PERF-02 |
| AT-06 | Telemetry, laps and race results open correctly in a spreadsheet. | FR-EXP-* |
| AT-07 | A person outside the team starts the system from the README. | NFR-MNT-02 |

## 5. Open issues

| ID | Issue | Needed from | Due |
|---|---|---|---|
| OI-01 | Position accuracy: consumer GNSS (2 to 5 m) cannot resolve a 1.6 m wide track. Choose RTK GNSS, UWB anchors, overhead camera or onboard localisation. | CMP, Mechatronics | before spring |
| OI-02 | Wi-Fi or Bluetooth; if not IP, who builds the bridge. | Mechatronics | Dec 2026 |
| OI-03 | Heading convention: counter-clockwise from east (current) or compass bearing. | CMP | Dec 2026 |
| OI-04 | Survey of the real track (centreline, width, anchor). | SEN with Mechatronics | spring |
| OI-05 | Lap authority: server (this SRS) or car. | CMP, advisors | Dec 2026 |
| OI-06 | Real number of cars and the venue. | Advisors | Dec 2026 |

## Appendix A. Mapping from SRS v1.0

| v1.0 | v2.0 | Note |
|---|---|---|
| FR-1, FR-6 | FR-LIV-02, FR-VL-02 | |
| FR-2, FR-3 | FR-CTL-01 | |
| FR-4 | FR-CTL-01, NFR-USE-01 | |
| FR-5 | FR-CTL-03 | 30 Hz cap kept, heartbeat added |
| FR-7, FR-19 | FR-LIV-07 | |
| FR-8 | FR-CTL-07 | |
| FR-9, FR-10 | FR-VL-01..04 | |
| FR-11, FR-12 | FR-TEL-01, FR-TEL-06 | |
| FR-13 | FR-LAP-01, FR-LAP-06 | Car laps became a cross-check |
| FR-14 | FR-ANA-02 (packet loss) | |
| FR-15, FR-17 | FR-CTL-06, FR-CTL-07 | |
| FR-16 | FR-TEL-07, FR-LAP-07 | |
| FR-18 | FR-VL-07 | |
| FR-20..FR-24 | IF-3, FR-ANA-01, FR-ANA-02 | |
| FR-25..FR-28 | FR-ANA-01, FR-ANA-05 | |
| NFR-1 | NFR-PERF-01 | Now measured per command (FR-CTL-08) |
| NFR-2, NFR-3 | NFR-PERF-02 | |
| NFR-4, NFR-5 | NFR-PERF-05, NFR-PERF-04 | |
| NFR-6 | NFR-USE-01, NFR-USE-02 | 390 px → 375 px |
| NFR-7 | NFR-SAF-01, NFR-SAF-02 | |
| NFR-8 | FR-LIV-08, FR-VL-04 | |
| NFR-9 | data dictionary section 2 (two clocks) | |
| NFR-10 | NFR-MNT-01 | |
| NFR-11 | NFR-MNT-02 | |
| NFR-12 | NFR-MNT-03 | |
