"""Local synthetic-data demonstrator. No third-party Python dependencies."""
import json, secrets, threading, argparse, os
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from engine import ROOT, CONTEXT, classify, aggregate, SIGNALS, THEMES, provider_config

LOCK=threading.RLock()
CSRF=secrets.token_urlsafe(24)
ROWS=[]
ACTIONS=[]

def seed():
    data=json.loads((ROOT/'data/reflections.json').read_text())
    return [{**classify(r['reflection_text'],r['objective_selected'],r['week']), 'id':r['record_id'],'synthetic':True} for r in data]
def live_rows():
    """Saved AI answers, only if they were made on the current dataset."""
    preds,meta=ROOT/'evidence/live-predictions.json',ROOT/'evidence/live-evaluation.json'
    if not (preds.exists() and meta.exists()):return None
    from evaluate import data_hash
    if json.loads(meta.read_text()).get('data_version')!=data_hash():return None
    return json.loads(preds.read_text())
ROWS.extend(live_rows() or seed())

def receipt(result):
    """What the student sees after sending: the tag we kept, never their words."""
    return {k:result[k] for k in ['route','reason','engine','signal','theme','objective','week']}

def evidence():
    p=ROOT/'evidence/evaluation.json'
    data=json.loads(p.read_text()) if p.exists() else {'error':'Run python3 evaluate.py'}
    live=ROOT/'evidence/live-evaluation.json'
    if live.exists():data['live']=json.loads(live.read_text())
    r1=ROOT/'evidence/round1'
    if r1.exists():data['round1']={'ai_agreement':json.loads((r1/'live-evaluation.json').read_text())['signal_agreement'],'rules_agreement':json.loads((r1/'baseline-evaluation.json').read_text())['signal_agreement']}
    return data

def snapshot(week):
    with LOCK:
        return {'dashboard':aggregate(ROWS,week),'trends':[aggregate(ROWS,w) for w in range(1,7)],'actions':[a for a in ACTIONS if a['week']==week]}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass  # No request bodies, IPs or reflection logging.
    def respond(self,data,status=200,kind='application/json'):
        body=json.dumps(data).encode() if kind=='application/json' else data
        self.send_response(status)
        for k,v in {'Content-Type':kind+'; charset=utf-8','Content-Length':str(len(body)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"}.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(body)
    def trusted(self):
        return self.headers.get('Host') in [f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}']
    def do_GET(self):
        if not self.trusted():return self.respond({'error':'Local access only'},403)
        url=urlparse(self.path)
        if url.path=='/api/bootstrap':return self.respond({'context':CONTEXT,'csrf':CSRF,'live_available':bool(provider_config()[1] and provider_config()[2]),'provider':(provider_config()[0] if provider_config()[1] else 'perplexity').capitalize(),'live_dataset':live_rows() is not None,'banner':''})
        if url.path=='/api/dashboard':
            try: week=int(parse_qs(url.query).get('week',['1'])[0]);assert 1<=week<=6
            except (ValueError,AssertionError):return self.respond({'error':'Invalid week'},400)
            return self.respond(snapshot(week))
        if url.path=='/api/review':
            # This entire program is a localhost synthetic-only demonstration, not RBAC.
            with LOCK:return self.respond({'items':[r for r in ROWS if r['route']=='review']})
        if url.path=='/api/evidence':
            return self.respond(evidence())
        files={'/':'index.html','/style.css':'style.css','/app.js':'app.js'}
        if url.path in files:
            p=ROOT/'static'/files[url.path]
            kind={'html':'text/html','css':'text/css','js':'text/javascript'}[p.suffix[1:]]
            return self.respond(p.read_bytes(),kind=kind)
        return self.respond({'error':'Not found'},404)
    def do_POST(self):
        if not self.trusted() or self.headers.get('X-CSRF-Token')!=CSRF:return self.respond({'error':'Request denied'},403)
        origin=self.headers.get('Origin')
        if origin and origin not in [f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}']:return self.respond({'error':'Origin denied'},403)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=16000:raise ValueError('Invalid request size')
            p=json.loads(self.rfile.read(length))
            if not isinstance(p,dict):raise ValueError('Invalid request')
            if self.path=='/api/reflect':
                if p.get('consent') is not True:raise ValueError('Confirm synthetic-data disclosure.')
                result=classify(p.get('text'),p.get('objective'),p.get('week'),p.get('mode','baseline'))
                with LOCK:
                    if len(ROWS)>=500:raise ValueError('Demo capacity reached. Reset the demo.')
                    ROWS.append({**result,'id':secrets.token_hex(6),'synthetic':True})
                # Raw text is never persisted or returned.
                return self.respond(receipt(result))
            if self.path=='/api/review':
                with LOCK:
                    row=next((r for r in ROWS if r['id']==p.get('id') and r['route']=='review'),None)
                    if not row:raise ValueError('Review item no longer available')
                    if p.get('decision')=='exclude':row['route']='excluded'
                    elif p.get('decision')=='approve':
                        if row['reason'] in ['sensitive','injection','identifier']:raise ValueError('Sensitive and unsafe items cannot be published')
                        if p.get('signal') not in SIGNALS[:3]:raise ValueError('Choose an instructional signal')
                        row.update(route='eligible',signal=p['signal'],theme='none' if p['signal']=='understood' else 'additional explanation',confidence=1,engine='human')
                    else:raise ValueError('Invalid decision')
                return self.respond({'ok':True})
            if self.path=='/api/action':
                week=int(p['week'])
                if not 1<=week<=6 or p.get('theme') not in THEMES or p.get('decision') not in ['plan','dismiss']:raise ValueError('Invalid action')
                with LOCK:
                    ACTIONS[:]=[a for a in ACTIONS if not(a['week']==week and a['theme']==p['theme'])]
                    ACTIONS.append({'week':week,'theme':p['theme'],'decision':p['decision']})
                return self.respond({'ok':True})
            if self.path=='/api/load-live':
                fresh=live_rows()
                if not fresh or len(fresh)!=120:raise ValueError('No saved AI run for the current data yet. Run: python3 evaluate.py --mode ai')
                with LOCK:ROWS[:]=fresh;ACTIONS.clear()
                return self.respond({'ok':True})
            if self.path=='/api/reset':
                fresh=seed()
                with LOCK:ROWS[:]=fresh;ACTIONS.clear()
                return self.respond({'ok':True})
            if self.path=='/api/clear':
                with LOCK:ROWS.clear();ACTIONS.clear()
                return self.respond({'ok':True})
            return self.respond({'error':'Not found'},404)
        except (ValueError,TypeError,KeyError) as e:return self.respond({'error':str(e)},400)
        except Exception:return self.respond({'error':'Unable to complete request'},500)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'ClarityLens: http://127.0.0.1:{args.port} (synthetic demo only)',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
