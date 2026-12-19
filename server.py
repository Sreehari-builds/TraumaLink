"""TraumaLink local demo, Python 3.9+."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, sqlite3, webbrowser, sys, os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
DB = 'demo.sqlite'
def seed():
    hospitals = []
    for i,(name,area,eta,beds,icu) in enumerate([
        ('Harbour Medical Centre','East Junction',8,4,0),
        ('Cedar Trauma Hospital','Lake Road',12,7,3),
        ('Northstar General','Station Cross',19,5,2)]):
        hospitals.append(dict(id=i+1,name=name,area=area,eta=eta,beds=beds,icu=icu,
            phone=f'DEMO-10{i+1}',ready='Available' if i else 'Limited',
            services=['Emergency','CT','Blood bank','Operating theatre','Trauma specialist','Surgeon'][0:6 if i==1 else 3]))
    return dict(h=hospitals,c=[],seq=1000)

def database():
    db=sqlite3.connect(DB)
    db.execute('CREATE TABLE IF NOT EXISTS workspace (id INTEGER PRIMARY KEY, version INTEGER, data TEXT)')
    db.execute('INSERT OR IGNORE INTO workspace VALUES (1,0,?)',(json.dumps(seed()),))
    db.commit()
    return db

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,kind='application/json',code=200):
        self.send_response(code)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path=='/state':
            with sqlite3.connect(DB) as db:
                v,d=db.execute('SELECT version,data FROM workspace').fetchone()
            return self.send(json.dumps(dict(v=v,**json.loads(d))).encode())
        if self.path in ['/','/index.html']:
            return self.send(Path('index.html').read_bytes(),'text/html')
        self.send_error(404)
    def do_POST(self):
        if self.path!='/state' or self.headers.get('Content-Type')!='application/json':
            return self.send_error(400)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<8000000: raise ValueError()
            d=json.loads(self.rfile.read(size))
            v=d.pop('v')
            if d.get('reset'): d=seed()
            with sqlite3.connect(DB) as db:
                # Only one tab can commit a given revision.
                changed=db.execute('UPDATE workspace SET version=version+1,data=? WHERE version=?',
                                   (json.dumps(d),v)).rowcount
            self.send(b'{}',code=200 if changed else 409)
        except (ValueError,KeyError,TypeError):
            self.send_error(400)

if __name__=='__main__':
    database().close()
    server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
    url='http://127.0.0.1:8765/'
    print('TraumaLink running at',url,'- Ctrl+C to stop')
    if '--quiet' not in sys.argv: webbrowser.open(url)
    server.serve_forever()
