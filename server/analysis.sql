-- SQLite: baseline synthetic records, not live browser changes
SELECT module,status,COUNT(*) AS records FROM records GROUP BY module,status;
SELECT area,COUNT(*) AS tests,SUM(status='Fail') AS failures,ROUND(100.0*SUM(status='Pass')/COUNT(*),2) AS pass_pct FROM records WHERE module='Audit tests' GROUP BY area;
SELECT id,title,likelihood*impact AS risk_score FROM records WHERE module='Risks' AND status='Open' ORDER BY risk_score DESC;
SELECT f.id AS finding,t.id AS test,c.id AS control,f.status FROM records f JOIN records t ON f.parent_id=t.id JOIN records c ON f.control_id=c.id WHERE f.module='Findings';
