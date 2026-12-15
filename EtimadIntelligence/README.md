# Etimad Intelligence v2 — Procurement Analytics & Continuous Audit Lab

Independent portfolio prototype by Futoun AlTwaijri. No affiliation or endorsement by Etimad, NCGR or DGA.

- [Public aggregate dashboard](index.html): original five published activity rows, transcribed 15 December 2026; source period unconfirmed, figures rounded. The existing 5.88% screened gap is not a finding of misconduct.
- [Continuous Audit Lab](monitor.html): entirely **synthetic** historical baselines and nine simulated ERP transactions in three manually ingested batches. No live feed or ERP connectivity.

## Assessment design
Compare the configurable fixed policy floor with a category-specific robust historical threshold: max(floor, median + 3 × 1.4826 × MAD). Each category has eight fixed historical observations (not trained on current simulated transactions). With fewer than six valid observations, fall back to fixed screening. Invalid or zero cost basis raises a data-quality exception rather than division by zero. The policy floor is illustrative, not derived from an auditing standard.

The lab implements cost variance, PO/receipt/invoice reconciliation, approval evidence and limited bidder signals. Thresholds and priority rules require validation in a real environment. A review flag is not evidence of fraud; no labelled outcomes are available to measure false-positive rates.

Record a rationale and disposition, retain review activity locally, require re-review after a threshold change, and export synthetic exceptions and fixed-only signals with evidence fields as CSV for proposed ERP staging. No live ERP import, independent approver enforcement or tamper-proof audit log.

The continuous monitoring model is illustrated via successive manual batches, repeatable checks and an evidence-led review workflow. Production deployment would require authorized transaction access, scheduled processing, access control, independent approvals and monitored audit logs.

## Test
Run `node EtimadIntelligence/test-engine.js` from repository root.
Tests cover median arithmetic, fallback, policy boundaries, fixed vs adaptive detection, reconciliation, approvals, zero denominator, priority and CSV escaping.
