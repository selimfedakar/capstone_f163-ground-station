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

| Name | Department / lane | Role in the SEN lane |
|---|---|---|
| Ahmet Selim Fedakar | Software Engineering | Lane lead; architecture and interface contract owner |
| Cüneytemir Çiftsüren | Software Engineering | Requirements and data owner; verification lead |
| Mithatcan Temizkan | Computer Engineering | (CMP lane member) |
| (to be completed) | Computer Engineering, Mechatronics | Roster on the capstone portal |
| Serkan Şimşek, Tarkan Aydın, Ercan Ertürk | Advisors | Review and approval |

Roles of the SEN members are proposed in this version and become final when both have confirmed them.

## 2. Responsibility matrix (RACI)

R responsible (does the work), A accountable (signs off), C consulted, I informed. "AS" Ahmet Selim, "CÇ" Cüneytemir, "CMP" Computer Engineering lane, "MEC" Mechatronics lane, "ADV" advisors.

| Deliverable | AS | CÇ | CMP | MEC | ADV |
|---|---|---|---|---|---|
| Interface contract (IF-1…IF-4) | A, R | C | C | I | I |
| SRS (F163-SEN-SRS) | C | A, R | C | I | I |
| Use-case specifications | C | A, R | I | I | I |
| Data dictionary and KPI definitions | C | A, R | C | C | I |
| Traceability matrix | C | A, R | | | I |
| Software design description (SDD) | A, R | C | C | | I |
| Architecture decisions (ADRs) | A, R | C | | | I |
| UML design diagrams, server | R | A, R | | | I |
| UML design diagrams, web client | C | A, R | | | I |
| UML design diagrams, simulator | A, R | C | | | I |
| Test plan and test cases | C | A, R | | | I |
| Process and phase plan | A | R | | | I |
| Capstone I proposal report (portal) | A, R | R | C | C | I |
| Feasibility prototype (frozen) | R | R | | | I |

## 3. Work log

### 3.1 Completed

| Date | Who | Work | Evidence |
|---|---|---|---|
| 2026-10-30 | ADV | Department-based work split announced: SEN owns the ground station. | Teams announcement |
| 2026-11-14 | AS | Interface contract v1; SRS v1.0 (28 FR, 12 NFR); architecture document with technology decisions; semester plan; advisor note. | commits `fc8ab09`, `1c6aa4a` |
| 2026-11-14 | AS | First prototype: server, simulator, web client, 19 tests, smoke test. | commits `b340a91`, `6fa9000`, `5f3a19b`, `bb9aec4` |
| 2026-11-16 | AS | Shared the repository with the advisors before the meeting. | Teams group chat |
| 2026-11-20 | AS, CÇ | Advisor meeting. Outcome: Capstone I is evaluated on engineering documents, not code; present the work as phases; documents must be reproducible by someone else; show who did what. | Meeting record, section 3.3 |
| 2026-11-20 – 26 | CÇ | Prototype review; found false laps and other gaps; prototype v1.1: server-side lap timing, races, command acknowledgement and latency, sensor-error rate, CSV export, redesigned interface with explanations; contract v1.1 proposal; tests 19 → 79. | PR #1, commit `85afc88` |
| 2026-11-27 | CÇ | Phase package week 1: SRS v2.0 (64 FR, 18 NFR) with rationale, fit criteria, priority and verification for every requirement; use-case model and 11 use cases; data dictionary with KPI formulas and constants; traceability matrix to code and tests; 12 UML diagrams; process plan; this log. | this package |

### 3.2 Planned (proposed owners)

| Week | Task | Proposed owner | Reviewer | Output |
|---|---|---|---|---|
| W2 | Review SRS v2.0 and use cases; agree roles above | AS | CÇ | review comments, SRS v2.1 |
| W2 | Complete SDD: web client and simulator class diagrams, error-handling design | AS | CÇ | SDD v1.0 |
| W2 | Write ADRs for the v1.1 decisions (lap authority, track configuration, command acknowledgement) | AS | CÇ | ADR-004…006 |
| W2 | Walk through IF-1 with the CMP lane; record decisions on OI-01, OI-03, OI-05 | AS, CÇ | CMP | contract v1.1 agreed or revised |
| W2 | UI wireframes for Drive, Live and Dashboard with annotated requirement IDs | CÇ | AS | wireframe set |
| W3 | Test plan and test cases for every requirement; browser test approach for the web client | CÇ | AS | test plan v1.0, RTM v1.1 |
| W3 | Performance test design for NFR-PERF-01…05 (10-minute two-car run, LAN latency with a phone) | CÇ | AS | TC-01, TC-02 procedures |
| W4 | Capstone I proposal report (portal template) built from this package | AS, CÇ | ADV | submitted report |

### 3.3 Meeting record, 2026-11-20

| Item | Content |
|---|---|
| Attendees | Advisors; SEN lane (A. S. Fedakar, C. Çiftsüren) and other F163 members |
| Feedback | The prototype and its user interface are Capstone II material. Capstone I should show the work of a software engineer: requirements, architecture and the other engineering artefacts, presented phase by phase. Documents should be complete enough that someone else given them would reach the same result. Make the division of work visible. |
| Actions | Produce a phase-structured documentation package (this package); keep the prototype as supporting evidence; next meeting Friday 15:30, D329. |
