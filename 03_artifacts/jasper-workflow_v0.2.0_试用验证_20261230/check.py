import os,zipfile,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
V,S,N,P=[Path(os.environ[k]) for k in ('V','S','NEW','PK')]
z=N/'jasper-workflow-v0.2.0.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
 for p in sorted(P.rglob('*')):
    if p.is_file() and p.suffix in ('.py','.md','.json','.yaml'):f.write(p,p.relative_to(N))
sha=hashlib.sha256(z.read_bytes()).hexdigest()
(V/'digest.txt').write_text(sha)
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(z) as f:
    assert f.testzip() is None
    f.extractall(tmp)
 base=Path(tmp)/'jasper-workflow'
 def run(*args,py=sys.executable):
    return subprocess.check_output([py,*args],cwd=base,text=True)
 checks=[run(os.environ['VALIDATOR'],base,py=S/'.venv-crawl4ai/bin/python'),run('scripts/selftest.py'),run('scripts/scenarios.py')]
 assert '合计 38 项' in checks[1] and '场景合计 26' in checks[2]
 for task,k,identity in [('OB知识库提取其他产品册子','ob-insurance-course','local-ob-insurance-course'),('录音逐字稿做提案PPT','deck','local-deck'),('汇率全景研究简报','rw-macro-research','local-rw-macro-research'),('独立复核保险计划书金额','insurance-pdf-extract-trial','insurance-illustration-facts-candidate'),('扫描件产品手册提取','oxr-document-parser','oxr-document-parser-trial-20261210')]:
    b=json.loads(run('scripts/workflow.py','plan',task,'--catalog',S/'data/library.sqlite3'))
    e=b['recommendation']['entries'][k]
    assert e['records'][0][0]==identity,e
    if k=='insurance-pdf-extract-trial':assert not e['local'] and e['records'][0][1]=='备选'
    else:
        assert len(e['local'])==1
        if identity.startswith('local-'):assert e['local'][0]['sha256']==e['records'][0][2]
    checks.append('PASS '+k+' · '+identity+' · '+('已查到本机文件' if e['local'] else '仅试用登记，未发现全局入口')+'\n')
 print(*[v.strip().splitlines()[-1] for v in checks],sep='\n')
 (N/'checks.txt').write_text('解压后离线验证，仅检查流程与文件，未处理真实产品。\n'+''.join(checks)+'SHA-256 '+sha+'\n')
