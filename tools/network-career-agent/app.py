#!/usr/bin/env python3
"""Local-only Network Career Agent compact public edition.

No automated application submissions. Public ATS boards only.
"""
import json
import os
import re
import sqlite3
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "jobs.sqlite3"
PORT = int(os.getenv("NCA_PORT", "8765"))
BOARDS = [
    ("ashby", "netgear", "NETGEAR"),
    ("ashby", "vultr", "Vultr"),
    ("ashby", "skylo", "Skylo Technologies"),
    ("ashby", "G2", "G2"),
    ("ashby", "Netspend-Careers-Page", "Netspend"),
    ("greenhouse", "cloudflare", "Cloudflare"),
    ("greenhouse", "gitlab", "GitLab"),
]
TITLE = re.compile(r"\b(network|noc|routing|switching|telecom|technical support|it support|desktop support|service desk)\b", re.I)
SCANNING = threading.Lock()
STATE = {"running": False, "checked": 0, "saved": 0, "errors": [], "last": None}

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
      id INTEGER PRIMARY KEY, company TEXT, title TEXT, url TEXT UNIQUE,
      location TEXT, description TEXT, score INTEGER, status TEXT DEFAULT 'shortlisted',
      approved INTEGER DEFAULT 0, created TEXT)""")
    return db

def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def match_score(title, description):
    value = (title + " " + description).lower()
    score = 20
    if re.search(r"\b(network engineer|noc engineer|network support)\b", title, re.I): score += 48
    elif re.search(r"\b(network|noc|routing|switching)\b", title, re.I): score += 35
    elif re.search(r"\b(it support|technical support|service desk)\b", title, re.I): score += 20
    for term in ("ospf", "vlan", "tcp/ip", "switch", "router", "troubleshooting", "snmp", "cisco"):
        if term in value: score += 5
    if re.search(r"\b(senior|staff|principal|director|lead)\b", title, re.I): score -= 40
    if re.search(r"\b(5\+|6\+|7\+|8\+|10\+)\s*(?:years|yrs)\b", value): score -= 35
    return max(0, min(100, score))

def fetch_board(provider, board):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,72}", board):
        raise ValueError("Invalid board")
    if provider == "ashby":
        url = f"https://api.ashbyhq.com/posting-api/job-board/{board}"
    elif provider == "greenhouse":
        url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"
    else:
        raise ValueError("Unsupported provider")
    with urlopen(Request(url, headers={"User-Agent": "NetworkCareerAgent/0.4", "Accept": "application/json"}), timeout=12) as response:
        raw = response.read(3_000_001)
    if len(raw) > 3_000_000: raise ValueError("Provider data too large")
    return json.loads(raw)

def extract(provider, payload):
    out = []
    for item in payload.get("jobs", [])[:800]:
        title = str(item.get("title", ""))[:200]
        if not TITLE.search(title): continue
        location = item.get("location") or ""
        if isinstance(location, dict): location = location.get("name", "")
        location = str(location)[:180]
        loc = location.lower()
        if loc and not re.search(r"india|bengaluru|bangalore|chennai|hyderabad|pune|delhi|noida|gurugram|mumbai|kolkata|remote|worldwide|anywhere", loc):
            continue
        url = (item.get("jobUrl") if provider == "ashby" else item.get("absolute_url")) or ""
        if not isinstance(url, str) or not url.startswith("https://"): continue
        desc = str((item.get("descriptionPlain") or item.get("descriptionHtml") or item.get("content") or title))[:10000]
        desc = re.sub(r"<[^>]+>", " ", desc)
        out.append((title, location, url, desc))
    return out

def scan():
    if not SCANNING.acquire(blocking=False): return
    STATE.update(running=True, checked=0, saved=0, errors=[])
    try:
        with connect() as db:
            for provider, board, company in BOARDS:
                STATE["checked"] += 1
                try:
                    for title, location, url, description in extract(provider, fetch_board(provider, board)):
                        score = match_score(title, description)
                        if score < 75: continue
                        cur = db.execute("""INSERT OR IGNORE INTO jobs
                          (company,title,url,location,description,score,created) VALUES (?,?,?,?,?,?,?)""",
                          (company,title,url,location,description,score,timestamp()))
                        STATE["saved"] += max(0, cur.rowcount)
                    db.commit()
                except Exception as exc:
                    STATE["errors"].append({"board": company, "error": str(exc)[:100]})
    finally:
        STATE["running"] = False
        STATE["last"] = timestamp()
        SCANNING.release()

HTML = r"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Network Career Agent</title>
<style>
:root{font:15px system-ui;color:#e8f0fa;background:#0a1529}
*{box-sizing:border-box}body{margin:0}header{padding:24px 5%;background:#10203c;border-bottom:1px solid #2e4365}
h1{margin:0 0 8px}p{color:#9fbbd3}main{max-width:1160px;margin:auto;padding:25px}
nav{display:flex;gap:9px;flex-wrap:wrap;margin-bottom:20px}
button,select,input{font:inherit;border-radius:9px;border:1px solid #39577e;padding:10px 14px;background:#1a3152;color:white}
button{cursor:pointer}button:hover{background:#244a78}
button.primary{background:#0f8bd5;border-color:#0f8bd5}input{width:100%;max-width:400px}
section{background:#11223d;border:1px solid #29405e;border-radius:16px;padding:20px;margin-bottom:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:15px}
.card{background:#172c4a;border:1px solid #315078;border-radius:12px;padding:17px}
.card h3{margin:0 0 6px}small{color:#8fb7cf}a{color:#86d1ff}a:focus-visible,button:focus-visible{outline:2px solid #81dafa}
.pill{display:inline-block;border-radius:25px;padding:4px 8px;background:#145b69;color:#a6eee4;font-size:12px}
.row{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.hidden{display:none}#errors{white-space:pre-wrap;color:#f1adad}#count{font-weight:700}
</style>
<header><h1>Network Career Agent</h1><p>Find networking roles • 75% match threshold • approval required • local-only</p></header>
<main>
<nav><button class="primary" id="jobsTab">Opportunities</button><button id="sourcesTab">Career sources</button>
<button id="scanBtn">Find jobs now</button></nav>
<section id="scanPanel"><div class="row"><strong>Discovery status</strong><span id="scanStatus">Not scanned yet</span></div>
<p>Only verified supported public ATS APIs are scanned. Other company URLs are manual career links.</p><div id="errors"></div></section>
<div id="jobsPanel"><section><div class="row"><h2>Job matches <span id="count">0</span></h2><input id="jobSearch" placeholder="Filter by company or title" aria-label="Filter jobs"></div>
<p>Open the listing and verify requirements before approval. No application is automatically submitted.</p></section>
<div class="grid" id="jobs"></div></div>
<div id="sourcesPanel" class="hidden"><section><div class="row"><h2>Company directory <span id="sourceCount"></span></h2>
<input id="sourceSearch" placeholder="Search company or category" aria-label="Search directory"></div>
<p>“API monitored” means a supported read-only feed. Other URLs are references only.</p></section><div class="grid" id="sources"></div></div>
</main><script>
const $=s=>document.querySelector(s);
const card=(parent,title,subtitle,meta,url,buttonText)=>{const d=document.createElement('article');d.className='card';
const h=document.createElement('h3');h.textContent=title;d.append(h);
const p=document.createElement('p');p.textContent=subtitle;d.append(p);
const s=document.createElement('small');s.textContent=meta;d.append(s);
if(url){const q=document.createElement('p');const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=buttonText||'Open careers ↗';q.append(a);d.append(q)}parent.append(d);return d};
const request=async(path,method='GET',payload)=>{const opts={method,headers:{}};if(method==='POST'){opts.headers['Content-Type']='application/json';opts.headers['X-NCA-Request']='1';opts.body=JSON.stringify(payload||{})}
const r=await fetch(path,opts);if(!r.ok)throw Error('Request failed '+r.status);return r.json()};
let currentJobs=[];let careerSources=[];
function show(tab){$('#jobsPanel').classList.toggle('hidden',tab!=='jobs');$('#sourcesPanel').classList.toggle('hidden',tab!=='sources')}
$('#jobsTab').onclick=()=>show('jobs');$('#sourcesTab').onclick=()=>show('sources');
function renderJobs(){const target=$('#jobs');target.replaceChildren();let q=$('#jobSearch').value.toLowerCase();
const rows=currentJobs.filter(j=>(j.title+' '+j.company).toLowerCase().includes(q));
$('#count').textContent=rows.length;
for(const j of rows){const d=card(target,j.title,j.company,j.location+' · '+j.score+'% match · '+j.status,j.url,'View original listing ↗');
const b=document.createElement('button');b.textContent=j.approved?'Approved ✓':'Approve preparation';b.disabled=!!j.approved;
b.onclick=async()=>{if(!confirm('Approve preparing this application? No submission will occur.'))return;
await request('/api/approve','POST',{id:j.id});await loadJobs()};d.append(b)}
if(!rows.length){const e=document.createElement('p');e.textContent='No matching jobs saved yet. Try Find jobs now.';target.append(e)}}
function renderSources(){const target=$('#sources');target.replaceChildren();const q=$('#sourceSearch').value.toLowerCase();
const rows=careerSources.filter(s=>(s.name+' '+s.category).toLowerCase().includes(q));
$('#sourceCount').textContent=rows.length+'/'+careerSources.length;
for(const s of rows)card(target,s.name,s.category,s.discovery==='api'?'API monitored':'Career link only',s.url,'Open site ↗')}
async function loadJobs(){currentJobs=await request('/api/jobs');renderJobs()}
async function loadSources(){careerSources=await request('/api/sources');renderSources()}
async function status(){const s=await request('/api/status');$('#scanStatus').textContent=s.running?'Scanning...':s.last?'Last scan '+s.last+' · '+s.saved+' new jobs saved':'Ready';
$('#errors').textContent=(s.errors||[]).map(x=>x.board+': '+x.error).join('\n')}
$('#scanBtn').onclick=async()=>{await request('/api/scan','POST',{});show('jobs');await status()};
$('#jobSearch').oninput=renderJobs;$('#sourceSearch').oninput=renderSources;
Promise.all([loadJobs(),loadSources(),status()]).catch(e=>alert(e.message));
setInterval(()=>{status().catch(()=>{});loadJobs().catch(()=>{})},10000);
</script></html>"""

class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200, mime="application/json"):
        raw = (json.dumps(obj).encode() if not isinstance(obj, bytes) else obj)
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path=urlsplit(self.path).path
        if path == "/":
            return self.send_json(HTML.encode(), mime="text/html; charset=utf-8")
        if path == "/api/sources":
            return self.send_json(json.loads((ROOT / "career_sources.json").read_text()))
        if path == "/api/status":
            return self.send_json(STATE)
        if path == "/api/jobs":
            with connect() as db:
                return self.send_json([dict(x) for x in db.execute("SELECT * FROM jobs ORDER BY score DESC, created DESC")])
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        host=self.headers.get("Origin", "")
        if host != f"http://127.0.0.1:{PORT}" or self.headers.get("X-NCA-Request") != "1":
            return self.send_json({"error":"Invalid request origin"}, 403)
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send_json({"error":"JSON required"}, 415)
        n=int(self.headers.get("Content-Length","0"))
        if n < 2 or n > 4096:
            return self.send_json({"error":"Invalid size"}, 413)
        body=json.loads(self.rfile.read(n))
        path=urlsplit(self.path).path
        if path == "/api/scan":
            if not SCANNING.locked():
                threading.Thread(target=scan, daemon=True).start()
            return self.send_json({"started":True}, 202)
        if path == "/api/approve":
            with connect() as db:
                db.execute("UPDATE jobs SET approved=1, status='approved' WHERE id=?", (int(body["id"]),))
                db.commit()
            return self.send_json({"approved":True})
        self.send_json({"error": "Not found"}, 404)

if __name__ == "__main__":
    print(f"Network Career Agent: http://127.0.0.1:{PORT} (local only)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
