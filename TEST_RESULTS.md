# Verification report — V2

Executed successfully in an isolated temporary SQLite database using `python server/test_server.py`:

| Check | Expected | Actual |
|---|---|---|
| Baseline seed | 4,396 records | 4,396; pass |
| Anonymous access | HTTP 401 | Pass |
| Four demo roles | Successful login | Pass |
| Unauthorized modification | HTTP 403 | Pass |
| Missing CSRF token | HTTP 403 | Pass |
| Implementation before approval | HTTP 400 | Pass |
| Cross-user visibility | Approved change visible to operator | Pass |
| Stale version | HTTP 409 | Pass |
| Segregation of approval and implementation | Admin approves; operator implements | Pass |
| Failed test | Linked finding generated | Pass |
| Premature closure | HTTP 400 | Pass |
| Passing retest then closure | HTTP 200 | Pass |
| Central history | Operator event present | Pass |
| Logout | Session rejected with HTTP 401 | Pass |

JavaScript syntax: `node --check` passed for application scripts. Browser automation was attempted, but Chromium blocked both file and localhost navigation with ERR_BLOCKED_BY_ADMINISTRATOR. Browser behavior for V2 is therefore not certified as tested. The previous public version was manually exercised by the portfolio owner.

## Manual V2 acceptance test
1. Open the public demo, confirm 4,396 records and 73% baseline pass rate.
2. In Featured audit case, select Review linked finding and attempt Closed before retesting. Expected: rejection.
3. Cancel, select Review linked test, simulate successful retest by selecting Pass and save. Expected: linked test changes to Pass.
4. Review linked finding, choose Closed and save. Expected: closure and dashboard open findings reduced by one.
5. Open Activity log; verify updates. Reload and verify local persistence. Select Reset demo to restore baseline.

These are software workflow tests, not actual enterprise control tests. The 300 audit test and 120 QA records are synthetic data, not tests executed on this application.
