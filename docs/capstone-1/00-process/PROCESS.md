---
title: "Development Process and Phase Plan: F163 Ground Station"
version: "1.0"
date: "2026-11-27"
---

# Development Process and Phase Plan

| | |
|---|---|
| Document ID | F163-SEN-PROC |
| Version | 1.0 |
| Scope | Software Engineering lane, Capstone I (Fall 2026) and Capstone II (Spring 2027) |

## 1. Principle

> A specification is good when a different team, given only the documents, would build a system that behaves the same and passes the same tests.
> *(Advisor guidance, meeting of 2026-11-20, paraphrased.)*

The process below is built around that criterion. Capstone I produces the **engineering baseline**: requirements, design and verification plan. Capstone II implements and verifies against it.

## 2. Life-cycle model

We follow a **V-model**, because every left-hand phase must produce the test basis for its right-hand counterpart, and because cross-lane integration (car hardware, onboard software, ground station) needs fixed interfaces early.

```
 Capstone I (fall 2026)                         Capstone II (spring 2027)

 P1 Requirements  --------------------------->  P6 Acceptance test (AT-xx)
    SRS, use cases, data dictionary, RTM            against SRS section 4
      \                                              /
  P2 Architecture & design  -------------->  P5 Integration test (with CMP, Mechatronics)
     SDD, UML, interface contract                 against IF-1..IF-4
        \                                          /
   P3 Verification planning  ----------->  P4 Implementation + unit test
      test plan, test cases                   against design classes
```

### 2.1 The feasibility prototype

Between 2026-11-14 and 2026-11-26 the lane built a working prototype (server, simulator, web client, 79 automated tests). In this process it is a **requirements-phase spike**, not a deliverable:

- It proved that every M-priority requirement is feasible on the planned technology.
- It exposed requirements that were missing or wrong, for example false laps from a car circling on the start line, which led to FR-LAP-01 and FR-LAP-02.
- It gives each requirement an executable check today (the PV status in the traceability matrix).

The prototype is frozen at commit `85afc88`. Capstone II will refine or re-implement it against this baseline; any behaviour that disagrees with the SRS is recorded as a deviation (`TRACEABILITY.md` section 4) and the SRS wins.

## 3. Phases

| Phase | Purpose | Inputs | Outputs (artefact IDs) | Exit criteria | Status |
|---|---|---|---|---|---|
| P0 Inception | Agree scope and lane split | Project description, kickoff | Lane split (2026-10-30), Contract v1 | Advisors confirm split | Done |
| P1 Requirements | Define what and how well | P0, stakeholder meetings, prototype findings | F163-SEN-SRS v2.0, -UC, -DD, -RTM, diagrams D-01…D-04 | Advisor review held; CMP agrees IF-1; every open issue has an owner and date | **Baseline drafted (week 1)** |
| P2 Architecture & design | Define how | P1 baseline | F163-SEN-SDD (IEEE 1016 viewpoints), ADRs, D-05…D-12, Contract v1.1 | Every FR allocated to a design element; every interface specified to the message level | In progress (about 40 %) |
| P3 Verification planning | Define how we will prove it | P1, P2 | Test plan (ISO/IEC/IEEE 29119-3), test cases TC-xx, acceptance procedures AT-xx | Every requirement has a test case or inspection item | Not started |
| P4 Implementation | Build | P2, P3 | Code, unit tests | Unit tests pass; static checks clean | Capstone II |
| P5 Integration | Join the lanes | P4, CMP and Mechatronics builds | Integration test report | IF-1 tests pass with a real car | Capstone II |
| P6 Acceptance | Prove the requirements | P5 | Acceptance report, demo | AT-01…AT-07 pass | Capstone II |

## 4. Capstone I schedule

| Week | Dates | Planned work | Deliverable |
|---|---|---|---|
| W1 | 23–29 Nov | Requirements baseline; start of design | SRS v2.0, use cases, data dictionary, RTM, 12 diagrams, this plan, task log |
| W2 | 30 Nov – 6 Dec | Complete design: web client and simulator classes, error handling, interface review with CMP; UI wireframes | SDD v1.0, ADR set, CMP sign-off of IF-1 |
| W3 | 7–13 Dec | Verification planning: test plan, test cases for every requirement, browser test approach | Test plan v1.0, RTM v1.1 with test-case IDs |
| W4 | 14–20 Dec | Consolidate and review; Capstone I proposal report on the BAU Engineering Portal | Capstone I package v1.0 |

Deadlines set by the course (portal submission date, presentation date) are to be confirmed with the advisors.

## 5. Document control

| Rule | Detail |
|---|---|
| Identification | Every document has an ID (`F163-SEN-xxx`), a version and a revision history. |
| Requirement IDs | `FR-<area>-NN`, `NFR-<area>-NN`; never reused or renumbered. |
| Storage | All documents are Markdown in `docs/capstone-1/` in the Git repository; diagrams are PlantUML sources in `diagrams/src/`, rendered by `build.sh`. A PDF and DOCX are generated for submission. |
| Review | A document is *baselined* when another SEN member has reviewed it and the advisor has seen it. Review comments are GitHub pull-request comments. |
| Change after baseline | Open a change request (issue labelled `CR`) stating the requirement IDs affected, the reason and the impact on design and tests; apply after the SEN members agree; bump the minor version. Changes to IF-1 also need the CMP lane. |
| Versions | 0.x drafts, 1.0 first baseline, 1.x approved changes, 2.0 major restructure. |

## 6. Meetings and communication

| Meeting | Who | When | Record |
|---|---|---|---|
| Advisor meeting | Whole F163 team and advisors | As scheduled by the advisors (currently Fridays 15:30, D329) | Minutes in `00-process/TASKS.md` section 3 |
| SEN lane sync (proposed) | Ahmet Selim, Cüneytemir, Ziya | Twice a week | Task board (GitHub Projects, proposed) |
| Cross-lane interface review | SEN and CMP | On every contract change | Contract revision history |
