---
title: "Team, Responsibilities and Work Log: F163 Ground Station"
version: "1.0"
date: "2026-11-27"
---

# Team, Responsibilities and Work Log

| | |
|---|---|
| Document ID | F163-SEN-TASKS |
| Version | 1.0 |
| Purpose | Who is responsible for what, who did what and when. Past entries are taken from the Git history and meeting records; planned entries are proposals to be confirmed at the next SEN lane sync. |

## 1. Team

F163 has seven students in three departments and three advisors (roster of the project meeting chat, checked 2026-11-27).

| Name | Department | Lane | Role |
|---|---|---|---|
| Ahmet Selim Fedakar | Software Engineering | SEN, ground station | Lane lead; architecture and interface contract owner |
| Cüneytemir Çiftsüren | Software Engineering | SEN, ground station | Requirements and data owner; verification lead |
| Ziya Doğan Kuş | Software Engineering | SEN, ground station | User-interface design and usability owner |
| Mithatcan Temizkan | Computer Engineering | CMP, onboard software | Onboard computer, planning and control |
| Ali Berkay Dağdeviren | Computer Engineering | CMP, onboard software | Onboard computer, planning and control |
| Almila Özel | Mechatronics Engineering | MEC, vehicle hardware | Chassis, sensors, actuators, wireless link |
| Mert Erol İzmirlioğlu | Mechatronics Engineering | MEC, vehicle hardware | Chassis, sensors, actuators, wireless link |

| Advisor | Title |
|---|---|
| Serkan Şimşek | Dr. Öğr. Üyesi |
| Tarkan Aydın | Doç. Dr. |
| Ercan Ertürk | Prof. Dr. |

Lane responsibilities follow the work split announced on 2026-10-30. The roles of the three SEN members are proposed in this version and become final when all three have confirmed them. Roles inside the CMP and MEC lanes are for those lanes to define.

## 2. Responsibility matrix (RACI)

R responsible (does the work), A accountable (signs off), C consulted, I informed. "AS" Ahmet Selim Fedakar, "CÇ" Cüneytemir Çiftsüren, "ZK" Ziya Doğan Kuş, "CMP" Computer Engineering lane, "MEC" Mechatronics lane, "ADV" advisors.

| Deliverable | AS | CÇ | ZK | CMP | MEC | ADV |
|---|---|---|---|---|---|---|
| Interface contract (IF-1…IF-4) | A, R | C | I | C | I | I |
| SRS (F163-SEN-SRS) | C | A, R | C | C | I | I |
| Use-case specifications | C | A, R | R | I | I | I |
| Data dictionary and KPI definitions | C | A, R | I | C | C | I |
| Traceability matrix | C | A, R | C | | | I |
| Software design description (SDD) | A, R | C | C | C | | I |
| Architecture decisions (ADRs) | A, R | C | C | | | I |
| UML design diagrams, server | R | A, R | I | | | I |
| UML design diagrams, web client | C | C | A, R | | | I |
| UML design diagrams, simulator | A, R | C | I | | | I |
| User-interface design (wireframes) | I | C | A, R | | | I |
| Usability evaluation (NFR-USE) | I | C | A, R | | | I |
| Test plan and test cases | C | A, R | R | | | I |
| Process and phase plan | A | R | C | | | I |
| Capstone I proposal report (portal) | A, R | R | R | C | C | I |
| Feasibility prototype (frozen) | R | R | | | | I |

## 3. Work log

### 3.1 Completed

| Date | Who | Work | Evidence |
|---|---|---|---|
| 2026-10-30 | ADV | Department-based work split announced: SEN owns the ground station. | Teams announcement |
| 2026-11-14 | AS | Interface contract v1; SRS v1.0 (28 FR, 12 NFR); architecture document with technology decisions; semester plan; advisor note. | commits `fc8ab09`, `1c6aa4a` |
| 2026-11-14 | AS | First prototype: server, simulator, web client, 19 tests, smoke test. | commits `b340a91`, `6fa9000`, `5f3a19b`, `bb9aec4` |
| 2026-11-16 | AS | Shared the repository with the advisors before the meeting. | Teams group chat |
| 2026-11-20 | AS, CÇ, ZK | Advisor meeting. Outcome: Capstone I is evaluated on engineering documents, not code; present the work as phases; documents must be reproducible by someone else; show who did what. | Meeting record, section 3.3 |
| 2026-11-20 – 26 | CÇ | Prototype review; found false laps and other gaps; prototype v1.1: server-side lap timing, races, command acknowledgement and latency, sensor-error rate, CSV export, redesigned interface with explanations; contract v1.1 proposal; tests 19 → 79. | PR #1, commit `85afc88` |
| 2026-11-27 | CÇ | Phase package week 1: SRS v2.0 (64 FR, 18 NFR) with rationale, fit criteria, priority and verification for every requirement; use-case model and 11 use cases; data dictionary with KPI formulas and constants; traceability matrix to code and tests; 12 UML diagrams; process plan; this log. | this package |

### 3.2 Planned (proposed owners)

| Week | Task | Proposed owner | Reviewer | Output |
|---|---|---|---|---|
| W2 | Review SRS v2.0 and use cases; agree roles above | AS | CÇ | review comments, SRS v2.1 |
| W2 | Complete SDD: simulator class diagram, error-handling design | AS | CÇ | SDD v1.0 |
| W2 | Web client design classes and interface states (SDD sections 3.3, 7) | ZK | AS | SDD v1.0 |
| W2 | Confirm wireless link choice and position sensor with the MEC lane (OI-01, OI-02) | AS | MEC (A. Özel, M. E. İzmirlioğlu) | recorded decision |
| W2 | Write ADRs for the v1.1 decisions (lap authority, track configuration, command acknowledgement) | AS | CÇ | ADR-004…006 |
| W2 | Walk through IF-1 with the CMP lane; record decisions on OI-01, OI-03, OI-05 | AS, CÇ | CMP (M. Temizkan, A. B. Dağdeviren) | contract v1.1 agreed or revised |
| W2 | UI wireframes for Drive, Live and Dashboard with annotated requirement IDs | ZK | CÇ | wireframe set |
| W3 | Test plan and test cases for every requirement | CÇ | AS | test plan v1.0, RTM v1.1 |
| W3 | Browser test approach for the web client; usability test plan (NFR-USE-01…04) | ZK | CÇ | test plan sections |
| W3 | Performance test design for NFR-PERF-01…05 (10-minute two-car run, LAN latency with a phone) | CÇ | AS | TC-01, TC-02 procedures |
| W4 | Capstone I proposal report (portal template) built from this package | AS, CÇ, ZK | ADV | submitted report |

### 3.3 Meeting record, 2026-11-20

| Item | Content |
|---|---|
| Attendees | Advisors; SEN lane (A. S. Fedakar, C. Çiftsüren, Z. D. Kuş) and other F163 members |
| Feedback | The prototype and its user interface are Capstone II material. Capstone I should show the work of a software engineer: requirements, architecture and the other engineering artefacts, presented phase by phase. Documents should be complete enough that someone else given them would reach the same result. Make the division of work visible. |
| Actions | Produce a phase-structured documentation package (this package); keep the prototype as supporting evidence; next meeting Friday 15:30, D329. |
