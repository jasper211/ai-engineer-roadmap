import json,time
from pathlib import Path
from scrapling.fetchers import StealthyFetcher
out=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console/data/evidence/scrapling-u20-20261204')
d=json.loads((out/'1942/result.json').read_text());t=time.monotonic()
try:
 p=StealthyFetcher.fetch(d['url'],headless=True,timeout=35000);(out/'1942/browser.html').write_bytes(p.body);(out/'1942/browser.md').write_text(p.markdown());d['browser']={'status':p.status,'title':p.css('title::text').get(),'seconds':round(time.monotonic()-t,2),'text_chars':len(p.get_all_text())}
except Exception as e:d['browser']={'error':str(e),'seconds':round(time.monotonic()-t,2)}
(out/'1942/result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));print(d['browser'])
