# Power BI (optional; PBIX not included)
Import data/records.csv as Records using Text/CSV. Set likelihood and impact to whole numbers and date to Date.
```dax
Total Records = COUNTROWS(Records)
Audit Tests = CALCULATE([Total Records], Records[module] = "Audit tests")
Failed Tests = CALCULATE([Audit Tests], Records[status] = "Fail")
Pass Rate = DIVIDE([Audit Tests]-[Failed Tests], [Audit Tests])
Open Findings = CALCULATE([Total Records], Records[module] = "Findings", Records[status] <> "Closed")
```
Format Pass Rate as percentage. Build cards, module/status chart, area slicer, and risk matrix (likelihood × impact). Baseline: 4,396 records, 300 audit tests, 81 failures, 73% pass rate.
