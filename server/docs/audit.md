# Audit workpaper and test plan
All scenarios are fictional. Baseline outcomes are generated, not observed operational evidence. Perform the following live demo steps and capture your own screenshots before describing the project as personally tested.
| Area | Original demo control | Evidence to inspect | Test procedure | Expected |
|---|---|---|---|---|
| Access | Document approval of access | Access record | Filter Exception; review owner and status | Exception visible |
| Changes | Approve before implementation | Change record | Create Pending; attempt Implemented; approve then implement | First blocked; second allowed |
| Audit | Track failed tests | Test and finding | Create failed audit test | Linked finding created |
| Remediation | Verify correction | Linked test | Attempt to close finding while test fails; change test to Pass and retry | First blocked; second allowed |
| Risk | Score likelihood and impact | Risk record | Edit likelihood=5 impact=4 | Score 20 |
| QA | Track software test status | QA record | Create and edit a QA record | Status updated |
| Reporting | Export selected records | CSV | Filter by area and export | Export matches filters |
| History | Record changes | Activity log | Edit record and open log | Edit visible |
## Executive baseline report
300 synthetic audit tests, 81 failures, 219 passes (73%). 81 initial findings are open. Prioritize findings by linked control and operational context; no real risk exposure is inferred. Retest after correction, and retain screenshots and notes. These are simulation results, not findings against a real organization.
## Framework study
