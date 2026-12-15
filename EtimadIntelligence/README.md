# Etimad Intelligence v2 — Procurement Analytics & Continuous Audit Lab

Independent portfolio prototype by Futoun AlTwaijri. No affiliation or endorsement by Etimad, NCGR or DGA.

- [Public aggregate dashboard](index.html): original five published activity rows, transcribed 15 December 2026; source period unconfirmed, figures rounded. The existing 5.88% screened gap is not a finding of misconduct.
- [Continuous Audit Lab](monitor.html): entirely **synthetic** historical baselines and nine simulated ERP transactions in three manually or automatically replayed demo batches. No live feed or ERP connectivity.

## Assessment design
Compare the configurable fixed policy floor with a category-specific robust historical threshold: max(floor, median + 3 × 1.4826 × MAD). Each category has eight fixed historical observations (not trained on current simulated transactions). With fewer than six valid observations, fall back to fixed screening. Invalid or zero cost basis raises a data-quality exception rather than division by zero. The policy floor is illustrative, not derived from an auditing standard.

The lab implements cost variance, PO/receipt/invoice reconciliation, approval evidence and limited bidder signals. Thresholds and priority rules require validation in a real environment. A review flag is not evidence of fraud; no real-world labelled outcomes are available to measure false-positive rates.

Record a rationale and disposition, retain review activity locally, require re-review after a threshold change, and export synthetic exceptions and fixed-only signals with evidence fields as CSV for proposed ERP staging. No live ERP import, independent approver enforcement or tamper-proof audit log.

The continuous monitoring model is illustrated via successive manual batches, repeatable checks and an evidence-led review workflow. Production deployment would require authorized transaction access, scheduled processing, access control, independent approvals and monitored audit logs.

## Test
Run `node EtimadIntelligence/test-engine.js` from repository root.
Tests cover median arithmetic, fallback, policy boundaries, fixed vs adaptive detection, reconciliation, approvals, zero denominator, priority and CSV escaping.

## v2.1 — original English feedback
- Public dashboard adds the descriptive bid/tender count discrepancy. Aggregate reporting definitions are unknown, so it is not a participation or fraud rate.
- Synthetic ERP lab adds bids-per-tender comparisons against separate category history, with robust lower bands and a distinct low-participation rule.
- The cost-screening validation panel uses eight predetermined scenario labels and excludes the zero-denominator case. At a 2% floor, fixed vs adaptive produces 3 vs 3 true flags, 1 vs 0 false flags, and 0 vs 0 missed anomalies across this small illustrative sample only. These labels do not establish real-world accuracy.
- Automatic demo batch playback supports repeated checks. [BPMN 2.0 model](procurement-review.bpmn) documents conditional evidence and disposition branches, ERP reporting and the next monitoring run. It is not an executable production workflow.
- Reference: [IIA Global Internal Audit Standards](https://www.theiia.org/en/standards/2024-standards/global-internal-audit-standards/) for evidence-led findings; [OECD Recommendation on Public Procurement](https://legalinstruments.oecd.org/public/doc/320/body-text.en.html) for risk management and monitoring. No certification or mandated threshold is claimed.
