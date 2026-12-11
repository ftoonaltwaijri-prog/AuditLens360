"""Local administrator reporting and consistent SQLite backup; no network access."""
import argparse, csv, sqlite3
from pathlib import Path
from datetime import datetime
import server

def main():
    p=argparse.ArgumentParser(); p.add_argument('action', choices=['export','backup']); a=p.parse_args()
    if not server.DB.exists(): p.error('Start the server first.')
    out=server.ROOT/'runtime'/('report_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')); out.mkdir()
    with sqlite3.connect(server.DB) as db:
        if a.action=='backup':
            with sqlite3.connect(out/'workspace.db') as target: db.backup(target)
        else:
            for name,sql in {'records':'SELECT * FROM records ORDER BY id','summary':'SELECT module,status,COUNT(*) AS total FROM records GROUP BY module,status','audit_by_area':"SELECT area,COUNT(*) AS tests,SUM(status='Fail') AS failures FROM records WHERE module='Audit tests' GROUP BY area"}.items():
                cur=db.execute(sql)
                with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
                    w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(tuple("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v for v in row) for row in cur)
    print(out)
if __name__=='__main__': main()
