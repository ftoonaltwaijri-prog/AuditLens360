import server, tempfile, threading, contextlib, io, urllib.request, urllib.error, http.cookiejar, json
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 server.DB=Path(tmp)/'runtime'/'test.db'; out=io.StringIO()
 with contextlib.redirect_stdout(out): server.initialize()
 passwords=dict(line.split(': ',1) for line in out.getvalue().splitlines() if ': ' in line)
 srv=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}/api/'
 def client():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
 def req(c,path,body=None,csrf='',expected=200):
  r=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','X-CSRF-Token':csrf})
  try:
   with c.open(r) as x: status=x.status;data=json.load(x)
  except urllib.error.HTTPError as x:status=x.code;data=json.load(x)
  assert status==expected,(path,status,data);return data
 def login(role):
  c=client(); u=req(c,'login',{'username':role,'password':passwords[role]});return c,u['csrf']
 req(client(),'records',expected=401)
 a,at=login('admin');o,ot=login('operator');v,vt=login('viewer');u,ut=login('auditor')
 rows=req(a,'records');assert len(rows)==4396
 change=next(r for r in rows if r['module']=='Changes' and r['status']=='Pending');change['status']='Implemented';req(o,'save',change,ot,400)
 change['status']='Approved';req(o,'save',change,ot,403);req(v,'save',change,vt,403);req(a,'save',change,'',403)
 approved=req(a,'save',change,at);req(a,'save',change,at,409);assert next(r for r in req(o,'records') if r['id']==change['id'])['status']=='Approved'
 approved['status']='Implemented';req(a,'save',approved,at,403);req(o,'save',approved,ot)
 t=next(r for r in rows if r['module']=='Audit tests' and r['status']=='Pass');t['status']='Fail';t=req(u,'save',t,ut);f=next(r for r in req(u,'records') if r['parent_id']==t['id']);f['status']='Closed';req(u,'save',f,ut,400);t['status']='Pass';req(u,'save',t,ut);req(u,'save',f,ut);assert any(e['actor']=='operator' and e['id']==change['id'] for e in req(a,'history'))
 req(a,'logout',{},at);req(a,'records',expected=401);srv.shutdown();srv.server_close()
 print('PASS: seed, authentication, roles, CSRF, shared records, conflict detection, approval workflow, findings and retest, activity log, logout')
