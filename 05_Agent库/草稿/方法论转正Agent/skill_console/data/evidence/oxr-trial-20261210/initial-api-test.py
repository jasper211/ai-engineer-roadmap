from pathlib import Path
import subprocess,time,json,concurrent.futures
b=Path.cwd()
(b/'brochure-09.response.json').write_bytes((b/'response.json').read_bytes())
def run(stem):
 start=time.time();r=subprocess.run(['curl','--max-time','55','-sS','-D',stem+'.headers.txt','-o',stem+'.response.json','-w','%{http_code}','https://free-oxr.somark.cn/api/v1/parse/sync','-F','file=@'+stem+'.pdf','-F','api_key=dummy','-F','output_formats=json','-F','output_formats=markdown'],capture_output=True,text=True)
 rec={'sample':stem,'endpoint':'https://free-oxr.somark.cn/api/v1/parse/sync','http':r.stdout,'exit':r.returncode,'stderr':r.stderr,'elapsed':time.time()-start};(b/(stem+'.receipt.json')).write_text(json.dumps(rec,indent=2));print(json.dumps(rec),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(run,['illustration-02','illustration-05','brochure-27','terms-10','terms-17']))
