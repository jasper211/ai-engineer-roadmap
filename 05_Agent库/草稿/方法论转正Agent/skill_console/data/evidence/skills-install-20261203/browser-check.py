import threading,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from scrapling.fetchers import StealthyFetcher
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(b'<html><body><h1>Scrapling browser fixture</h1><div id="result"></div><script>setTimeout(()=>{document.querySelector("#result").textContent="JS_RENDER_OK";document.querySelector("#result").className="ready"},100)</script></body></html>')
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
 p=StealthyFetcher.fetch(f'http://127.0.0.1:{srv.server_port}/',headless=True,wait_selector='.ready')
 value=p.css('#result::text').get();assert value=='JS_RENDER_OK',value
 out=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console/data/evidence/skills-install-20261203')
 f=out/'scrapling-validation.json';d=json.loads(f.read_text());d['browser']={'status':'passed','sample':'local synthetic JavaScript fixture','asserted_text':value,'http_status':p.status};f.write_text(json.dumps(d,ensure_ascii=False,indent=2));print(d)
finally:srv.shutdown()
