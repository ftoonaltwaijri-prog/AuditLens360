# AuditLens 360 — Multi-user server edition
Independent fictional IT governance, risk, audit and operations portfolio project — Futoun AlTwaijri.

## Windows setup (Python 3.10+; no extra packages)
1. Extract the ZIP into a folder. Open that folder in File Explorer, type `cmd` in its address bar and press Enter.
2. Run `py server.py` (or `python server.py`). On first startup four random passwords appear in the terminal. Save them privately; they are not printed again. Keep the terminal open.
3. Open http://127.0.0.1:8000 in Edge. Sign in as `admin`, `auditor`, `operator` or `viewer` using the corresponding password.
4. Open a separate browser profile or InPrivate window for another user. Use Refresh shared data after an edit by another user. Stop with Ctrl+C. Restarting retains changes.
5. To test: `py test_server.py` runs isolated HTTP integration tests; it does not change your workspace.

## Demo workflow
Operator creates a pending change; admin approves it; operator refreshes and implements it. Auditor marks an audit test Fail; a finding is generated. Auditor cannot close it until the linked test passes. Viewer cannot edit. Stale edits are rejected. Activity history records the authenticated actor and before/after data on the server. All roles can read the fictional workspace.

## Private network demonstration
Default is localhost only. For a trusted isolated test network, `py server.py --host 0.0.0.0` allows another device to use http://HOST_LAN_IP:8000. This is unencrypted HTTP; use only disposable demo credentials and fictional data. Do not expose it to the internet or enable router port forwarding. Prefer separate browser profiles on one machine. No actual deployment is included.

## Architecture and limitations
Browser -> JSON HTTP API -> shared SQLite (WAL, transactional writes, optimistic version check). Server-side authorization, scrypt password hashes, random session tokens, HttpOnly/SameSite cookies, CSRF checks and basic login throttling. Four initial demo accounts; no user management UI, MFA, HTTPS, enterprise identity, formal penetration test, high availability or independent security assurance. The event log is application-level, not immutable against database administrators. This is a working multi-user portfolio prototype, not certified production software. Before production, use a maintained web framework/server, TLS, identity lifecycle, least-privilege read access, database migrations, backups, monitoring, load/security tests and professional review.

## Data, reporting and publication

## Documentation
The docs folder contains prior baseline requirements, audit exercise and Power BI guide; browser-local descriptions in those older documents refer to the previous version. This README supersedes them for architecture and execution.

## Portfolio edition additions
- Double-click Start.bat on Windows (Python must be installed). Test.bat runs isolated integration checks.
- `py report.py export` generates a current records CSV, module/status summary and audit-area summary under runtime/. Use the exported records for Power BI if you have changed the baseline.
- `py report.py backup` creates a consistent local SQLite backup, including sensitive account hashes and sessions. Keep it private; never upload runtime/.
- See docs/demo.md for a short interview demonstration.
All seed data is fictional. Do not publish runtime databases or credentials.
