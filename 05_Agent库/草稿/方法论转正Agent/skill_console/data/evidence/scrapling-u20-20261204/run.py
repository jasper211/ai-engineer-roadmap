import json,time,hashlib,subprocess,re,concurrent.futures
from datetime import datetime,timezone
from pathlib import Path
from scrapling.fetchers import Fetcher
base=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）')
cache=base/'项目工作区/Rw权益项目工作区/U020_月度行情热点解读/15_协同规划_Coordination/交付收敛/calendar_cache'
out=base/'Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console/data/evidence/scrapling-u20-20261204'
def norm(s):return re.sub(r'\W+','',s).lower()
def run(prefix):
 f=next(cache.glob(prefix+'*'));d=json.loads(f.read_text());url=d['source_url'];folder=out/prefix;folder.mkdir(exist_ok=True);(folder/'frozen-source.json').write_bytes(f.read_bytes())
 record={'id':prefix,'url':url,'source_file':str(f),'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'started':datetime.now(timezone.utc).isoformat()}
 t=time.monotonic();r=subprocess.run(['curl','-L','--max-time','35','-sS','-o',str(folder/'baseline.html'),'-w','%{http_code}',url],capture_output=True,text=True);record['baseline']={'exit':r.returncode,'status':r.stdout,'seconds':round(time.monotonic()-t,2),'error':r.stderr}
 t=time.monotonic()
 try:
  p=Fetcher.get(url,timeout=35);raw=p.body;(folder/'scrapling.html').write_bytes(raw);md=p.markdown();(folder/'scrapling.md').write_text(md)
  text=p.get_all_text(separator=' ',strip=True);(folder/'text.txt').write_text(text)
  quotes=[{'field':k,'quote':e[k],'matched':norm(e[k]) in norm(text)} for e in d['result']['events'] for k in ['title_quote','date_quote']]
  record['scrapling']={'status':p.status,'seconds':round(time.monotonic()-t,2),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'title':p.css('title::text').get(),'text_chars':len(text),'markdown_chars':len(md),'quote_checks':quotes,'date_candidates':re.findall(r'\b20\d{2}[-/]\d{1,2}[-/]\d{1,2}\b|20\d{2}年\d{1,2}月\d{1,2}日',text)[:12]}
 except Exception as e:record['scrapling']={'error':str(e),'seconds':round(time.monotonic()-t,2)}
 (folder/'result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2));print(json.dumps(record,ensure_ascii=False),flush=True);return record
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(run,['0941','1186','1942','1a0c']))
(out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
