# AuditLens 360 | Enterprise IT Management

Independent, AI-assisted portfolio prototype for Futoun AlTwaijri. All operational data is fictional and created for demonstration.

## Live demo
Open `index.html` or enable GitHub Pages on the repository main branch, root folder. No installation or account required. Changes are stored only in the visitor’s browser.

## Capabilities
- Risk scoring, control inventory, audit testing and remediation workflows
- Access, change, asset and incident management, QA and requirements
- Interactive management overview, search, filters, CSV export and activity history
- Separate local multi-user Python/SQLite server with role-based access, approval workflow, CSRF checks and concurrency control

## Local server
From `server/`, run `python server.py` (Python 3.10+), then visit http://127.0.0.1:8000. First-run random demo passwords appear in the terminal. Keep them private. Run `python test_server.py` for isolated integration tests. Do not expose the demo server to the internet.

## Data and BI
`server/data/records.csv` is the original fictional baseline (4,396 records). `server/analysis.sql` contains analytical queries. `server/docs/powerbi.md` describes the proposed Power BI implementation; no PBIX is included. The live dashboard is HTML/JavaScript, not Power BI.

## Scope
No real company or confidential data, official logos, copied standards or formal compliance claims. The public browser demo is single-user; the separate local server is multi-user. Neither is production-certified.

## V2: featured case and executive report
The original fictional case traces CON-0002 → AUD-0002 → FIN-0001. The dashboard includes evidence, criteria, cause hypothesis, impact, action and retest instructions. The case is illustrative, not evidence of a real organization. The executive report is a baseline snapshot. Browser v2 uses a new storage key so old browser edits are not carried forward.

[Executive briefing](executive_report.html) · [Requirements and architecture](server/docs/design.md) · [SQL queries](server/analysis.sql) · [Integration tests](server/test_server.py)
