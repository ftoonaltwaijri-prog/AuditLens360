# Business and system requirements
## BRD
Goal: centralize fictional IT governance, control review, incident and change tracking, and management reporting. Stakeholders: IT manager, control owner, auditor, QA analyst, business analyst. Success: every baseline finding links to a failed test and control; users can search, edit, export and review changes; risk scores recalculate after edits. Implemented: authenticated roles and approval segregation. Future goals: evidence repository and independently protected logs.
## SRS and acceptance criteria
| Requirement | Acceptance criterion |
|---|---|
| R01 Risk register | Score = likelihood × impact (1–25); high threshold ≥15 is an illustrative local rule |
| R02 Control inventory | Each record references an existing control |
| R03 Access review | Review access exceptions and record status |
| R04 Changes | Approval required before changing status to implemented |
| R05 Audit testing | Failed test opens linked finding |
| R06 Remediation | Finding cannot close until linked test passes |
| R07 Asset and incident records | Filter and edit records by status and area |
| R08 QA and requirements | Track test and acceptance status |
| R09 Reporting | Export filtered CSV; calculate dashboard KPIs |
| R10 History | Record creates/updates in central server activity log |
## Architecture
Browser HTML/CSS/JavaScript → authenticated JSON API → Python server → shared SQLite. CSV baseline and local reporting exports → Power BI.
## Logical ERD
```mermaid
erDiagram
 RECORD ||--o{ RECORD : control_id
 RECORD ||--o{ RECORD : parent_id
 RECORD {
 string id PK
 string module
 string area
 string title
 string status
 string owner
 date date
 int likelihood
 int impact
 string control_id
 string parent_id
 string origin
 }
```
The single-table design simplifies the demo; module and relationship rules are enforced by server and baseline validation. A production design would normalize users, controls, tests, evidence and status events and enforce database foreign keys.
