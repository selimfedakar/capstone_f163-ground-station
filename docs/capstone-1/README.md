# Capstone I Engineering Package: F163 Ground Station

Software Engineering lane of project 2627-F-163 *Autonomous RC Car Racing Platform* (SEN4991, Fall 2026).

This folder is the Capstone I deliverable of the SEN lane: the engineering baseline that Capstone II will implement. It is organised by development phase (see `00-process/PROCESS.md`). The code elsewhere in the repository is a frozen **feasibility prototype** used to check that the requirements are achievable and testable; it is evidence, not the deliverable.

**The whole package as one document:** [F163-SEN-Capstone1-Package.pdf](F163-SEN-Capstone1-Package.pdf) (41 pages; this is the version shown to the advisors) and [F163-SEN-Capstone1-Package.docx](F163-SEN-Capstone1-Package.docx). Both are generated from the Markdown files below by `build.sh`; edit the Markdown, then rebuild.

## Contents and status (end of week 1, 2026-11-27)

| Phase | Document | ID | Version | Status |
|---|---|---|---|---|
| Process | [Development process and phase plan](00-process/PROCESS.md) | F163-SEN-PROC | 1.0 | Draft for review |
| Process | [Team, responsibilities and work log](00-process/TASKS.md) | F163-SEN-TASKS | 1.0 | Roles proposed |
| P1 Requirements | [Software requirements specification](01-requirements/SRS.md) | F163-SEN-SRS | 2.0 | Baseline draft |
| P1 Requirements | [Use-case specifications](01-requirements/USE-CASES.md) | F163-SEN-UC | 1.0 | Baseline draft |
| P1 Requirements | [Data dictionary and KPI definitions](01-requirements/DATA-DICTIONARY.md) | F163-SEN-DD | 1.0 | Baseline draft |
| P1 Requirements | [Traceability and verification matrix](01-requirements/TRACEABILITY.md) | F163-SEN-RTM | 1.0 | Baseline draft |
| P2 Design | [Software design description](02-design/DESIGN.md) | F163-SEN-SDD | 0.4 | In progress |
| P2 Design | [Interface contract](../CONTRACT.md) | F163-CONTRACT | 1.1 | Proposed to CMP lane |
| P3 Verification | Test plan | F163-SEN-TP | – | Week 3 |

Diagrams D-01…D-12 are in `diagrams/` (PlantUML sources in `src/`, rendered PNG and SVG in `out/`).

## Suggested reading order

1. `00-process/PROCESS.md`: how the work is organised and where it stands.
2. `01-requirements/SRS.md`: what the system must do, section 2 (needs) then section 3.
3. `01-requirements/USE-CASES.md`: the same requirements as user stories with flows.
4. `01-requirements/DATA-DICTIONARY.md`: every data item and every KPI formula.
5. `01-requirements/TRACEABILITY.md`: proof that each requirement is covered.
6. `02-design/DESIGN.md`: how the system is structured.
7. `00-process/TASKS.md`: who did and does what.

## Key figures at this baseline

| | |
|---|---|
| Stakeholder needs | 8 |
| Functional requirements | 64, each with rationale, fit criterion, priority and verification method |
| Non-functional requirements | 18, each with a measurable fit criterion |
| Use cases | 11 (7 fully dressed) |
| UML diagrams | 12 (context, use case, domain, data, component, deployment, 3 sequence, 2 state, class) |
| Requirements verified by an automated prototype test | 46 of 82 |

## Building the PDF and Word versions

```bash
docs/capstone-1/build.sh
```

Needs PlantUML, pandoc and Google Chrome (`brew install plantuml pandoc`). Output goes to `docs/capstone-1/dist/` (not committed). To publish a new version, copy the PDF and DOCX from `dist/` over the ones in this folder.
