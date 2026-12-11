import argparse, csv, datetime, hashlib, hmac, json, os, secrets, sqlite3, time, uuid
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
ROOT=Path(__file__).resolve().parent
DB=ROOT/'runtime'/'workspace.db'
FIELDS='id module area title status owner date likelihood impact control_id parent_id origin'.split()
STATUS={'Risks':['Open','Mitigated'],'Controls':['Active','Review due'],'Access':['Approved','Exception'],'Changes':['Pending','Approved','Implemented','Exception'],'Assets':['Active','Retired'],'Incidents':['Open','Resolved'],'Audit tests':['Pass','Fail'],'Findings':['Open','In progress','Closed'],'Software QA':['Pass','Fail'],'Requirements':['Accepted','Pending']}
AREAS=['Access management','Change management','IT operations','Data governance','Asset management']
ROLES={'admin':set(STATUS),'auditor':{'Audit tests','Findings','Risks','Controls'},'operator':{'Access','Changes','Assets','Incidents','Software QA','Requirements','Findings'},'viewer':set()}
def connect():
 d=sqlite3.connect(DB,timeout=15); d.row_factory=sqlite3.Row; d.execute('PRAGMA foreign_keys=ON'); return d
def digest(p,s): return hashlib.scrypt(p.encode(),salt=bytes.fromhex(s),n=16384,r=8,p=1).hex()
def tokenhash(t): return hashlib.sha256(t.encode()).hexdigest()
def initialize():
 DB.parent.mkdir(exist_ok=True)
 with connect() as d:
  d.execute('PRAGMA journal_mode=WAL')
  d.executescript('CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,module TEXT,area TEXT,title TEXT,status TEXT,owner TEXT,date TEXT,likelihood INTEGER,impact INTEGER,control_id TEXT,parent_id TEXT,origin TEXT,version INTEGER NOT NULL DEFAULT 1); CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY,role TEXT NOT NULL,salt TEXT NOT NULL,password TEXT NOT NULL); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,username TEXT REFERENCES users(username),csrf TEXT NOT NULL,expires REAL); CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,date TEXT,actor TEXT,id TEXT,action TEXT,before_json TEXT,after_json TEXT); CREATE TABLE IF NOT EXISTS attempts(ip TEXT PRIMARY KEY,n INTEGER,until REAL);')
  if not d.execute('SELECT 1 FROM records LIMIT 1').fetchone():
   with (ROOT/'data/records.csv').open(encoding='utf-8',newline='') as f: d.executemany('INSERT INTO records('+','.join(FIELDS)+') VALUES('+','.join('?'*12)+')',([r[k] for k in FIELDS] for r in csv.DictReader(f)))
  if not d.execute('SELECT 1 FROM users LIMIT 1').fetchone():
   for role in ROLES:
    p=secrets.token_urlsafe(15); s=secrets.token_hex(16); d.execute('INSERT INTO users VALUES(?,?,?,?)',(role,role,s,digest(p,s))); print(f'{role}: {p}',flush=True)
   print('Save these demo passwords privately. They are displayed only on first setup.',flush=True)
def event(d,actor,ident,action,old,new):
 d.execute('INSERT INTO events(date,actor,id,action,before_json,after_json) VALUES(?,?,?,?,?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),actor,ident,action,json.dumps(old),json.dumps(new)))
class Problem(Exception):
 def __init__(self,status,msg): self.status=status; self.msg=msg
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def send(self,status,body,ctype='application/json',cookie=None):
  if not isinstance(body,bytes): body=json.dumps(body).encode()
  self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
  if cookie: self.send_header('Set-Cookie',cookie)
  self.end_headers(); self.wfile.write(body)
 def payload(self):
  if self.headers.get('Content-Type','').split(';')[0]!='application/json': raise Problem(415,'JSON required')
  n=int(self.headers.get('Content-Length','0')); 
  if n<1 or n>32768: raise Problem(400,'Invalid request size')
  v=json.loads(self.rfile.read(n));
  if not isinstance(v,dict): raise Problem(400,'Object required')
  return v
 def auth(self,d,write=False):
  c=SimpleCookie(); c.load(self.headers.get('Cookie','')); t=c.get('al_session'); t=t.value if t else ''
  s=d.execute('SELECT s.*,u.role FROM sessions s JOIN users u USING(username) WHERE token=? AND expires>?',(tokenhash(t),time.time())).fetchone()
  if not s: raise Problem(401,'Sign in required')
  if write and not hmac.compare_digest(s['csrf'],self.headers.get('X-CSRF-Token','')): raise Problem(403,'Invalid request token')
  return s
 def route(self,method):
  path=self.path.split('?')[0]
  if method=='GET' and path in ('/','/app.js','/evidence.js','/login.js'):
   f=ROOT/('index.html' if path=='/' else path[1:]); return self.send(200,f.read_bytes(),'text/html; charset=utf-8' if path=='/' else 'text/javascript; charset=utf-8')
  with connect() as d:
   if method=='POST' and path=='/api/login':
    p=self.payload(); ip=self.client_address[0]; d.execute('BEGIN IMMEDIATE'); a=d.execute('SELECT * FROM attempts WHERE ip=?',(ip,)).fetchone(); now=time.time()
    if a and a['until']>now and a['n']>=8: raise Problem(429,'Too many attempts; retry in 5 minutes')
    u=d.execute('SELECT * FROM users WHERE username=?',(str(p.get('username','')),)).fetchone(); pw=str(p.get('password',''))[:256]
    valid=hmac.compare_digest(digest(pw,u['salt'] if u else '00'*16),u['password'] if u else '0'*128)
    if not u or not valid:
     d.execute('INSERT OR REPLACE INTO attempts VALUES(?,?,?)',(ip,(a['n']+1 if a and a['until']>now else 1),now+300)); d.commit(); raise Problem(401,'Invalid credentials')
    d.execute('DELETE FROM attempts WHERE ip=?',(ip,)); d.execute('DELETE FROM sessions WHERE expires<?',(now,)); t=secrets.token_urlsafe(32); csrf=secrets.token_urlsafe(24); d.execute('INSERT INTO sessions VALUES(?,?,?,?)',(tokenhash(t),u['username'],csrf,now+28800)); event(d,u['username'],'session','Login',None,None); d.commit(); return self.send(200,{'username':u['username'],'role':u['role'],'csrf':csrf,'modules':sorted(ROLES[u['role']])},cookie='al_session='+t+'; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800')
   s=self.auth(d,method=='POST')
   if path=='/api/me' and method=='GET': return self.send(200,{'username':s['username'],'role':s['role'],'csrf':s['csrf'],'modules':sorted(ROLES[s['role']])})
   if path=='/api/records' and method=='GET': return self.send(200,[dict(r) for r in d.execute('SELECT * FROM records ORDER BY id')])
   if path=='/api/history' and method=='GET': return self.send(200,[dict(r) for r in d.execute('SELECT date,actor,id,action FROM events ORDER BY seq DESC LIMIT 300')])
   if path=='/api/logout' and method=='POST':
    d.execute('DELETE FROM sessions WHERE token=?',(s['token'],));d.commit();return self.send(200,{},cookie='al_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')
   if path=='/api/save' and method=='POST':
    p=self.payload(); d.execute('BEGIN IMMEDIATE'); ident=str(p.get('id','')); old=d.execute('SELECT * FROM records WHERE id=?',(ident,)).fetchone(); old=dict(old) if old else None; m=p.get('module'); role=s['role']; actor=s['username']
    if m not in ROLES[role] or (old and old['module']!=m): raise Problem(403,'Role cannot edit this module')
    if ident and not old: raise Problem(404,'Record not found')
    if old and p.get('version')!=old['version']: raise Problem(409,'Another user edited this record. Refresh and retry.')
    if m=='Findings' and not old: raise Problem(400,'Findings are generated by failed audit tests')
    if p.get('status') not in STATUS[m] or p.get('area') not in AREAS: raise Problem(400,'Invalid area or status')
    r={k:str(p.get(k,'')) for k in ['title','owner','date','area','status','control_id']}; r.update(id=ident or uuid.uuid4().hex,module=m,origin='Synthetic',parent_id=old['parent_id'] if old else '',likelihood=0,impact=0,version=old['version']+1 if old else 1)
    if not r['title'].strip() or len(r['title'])>160 or not r['owner'].strip() or len(r['owner'])>80: raise Problem(400,'Invalid title or owner')
    datetime.date.fromisoformat(r['date'])
    if m=='Risks':
     for k in ['likelihood','impact']:
      if type(p.get(k)) is not int or not 1<=p[k]<=5: raise Problem(400,'Risk values must be 1–5')
      r[k]=p[k]
    if m=='Controls': r['control_id']=r['id']
    elif m=='Findings': r['control_id']=old['control_id']
    if m!='Controls' and not d.execute("SELECT 1 FROM records WHERE id=? AND module='Controls'",(r['control_id'],)).fetchone(): raise Problem(400,'Unknown control')
    if m=='Changes':
     if not old and r['status'] not in ('Pending','Exception'): raise Problem(400,'Create a pending change first')
     if r['status']=='Approved' and (not old or old['status']!='Approved') and role!='admin': raise Problem(403,'Admin approval required')
     if r['status']=='Implemented' and (not old or old['status'] not in ('Approved','Implemented')): raise Problem(400,'Approve change first')
     if r['status']=='Implemented' and old and old['status']=='Approved' and role!='operator': raise Problem(403,'Operator must implement the approved change')
     if old and old['status'] in ('Approved','Implemented') and r['status'] in ('Approved','Implemented') and any(r[k]!=old[k] for k in ('title','area','control_id','owner')): raise Problem(400,'Return to Pending before changing approved scope')
    if m=='Findings' and old['status']=='Closed' and r['status']!='Closed' and role not in ('admin','auditor'): raise Problem(403,'Auditor must reopen finding')
    if m=='Findings' and r['status']=='Closed':
     if role not in ('admin','auditor'): raise Problem(403,'Auditor must close finding')
     if not d.execute("SELECT 1 FROM records WHERE id=? AND status='Pass'",(r['parent_id'],)).fetchone(): raise Problem(400,'Retest must pass before closure')
    keys=FIELDS+['version']; d.execute('INSERT INTO records('+','.join(keys)+') VALUES('+','.join('?'*len(keys))+') ON CONFLICT(id) DO UPDATE SET '+','.join(k+'=excluded.'+k for k in keys[1:]),[r[k] for k in keys]); event(d,actor,r['id'],'Update' if old else 'Create',old,r)
    if m=='Audit tests' and r['status']=='Fail' and not d.execute("SELECT 1 FROM records WHERE module='Findings' AND parent_id=? AND status!='Closed'",(r['id'],)).fetchone():
     f=dict(r,id=uuid.uuid4().hex,module='Findings',title='Correct failed test '+r['id'],status='Open',parent_id=r['id'],version=1);d.execute('INSERT INTO records('+','.join(keys)+') VALUES('+','.join('?'*len(keys))+')',[f[k] for k in keys]);event(d,actor,f['id'],'Auto-generated finding',None,f)
    d.commit();return self.send(200,r)
   raise Problem(404,'Not found')
 def handle_route(self,method):
  try: self.route(method)
  except Problem as e: self.send(e.status,{'error':e.msg})
  except (ValueError,TypeError,KeyError): self.send(400,{'error':'Invalid request'})
  except Exception as e: print(type(e).__name__,flush=True); self.send(500,{'error':'Server error'})
 def do_GET(self): self.handle_route('GET')
 def do_POST(self): self.handle_route('POST')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--host',default='127.0.0.1');p.add_argument('--port',type=int,default=8000);a=p.parse_args();initialize();print(f'Open http://{a.host}:{a.port} (private demo only)',flush=True);ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
