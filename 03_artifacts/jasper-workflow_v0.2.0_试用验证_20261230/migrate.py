import os,datetime,json,sqlite3,hashlib,shutil,sys
from pathlib import Path
V,S,N=[Path(os.environ[k]) for k in ('V','S','NEW')]
B=V/'before';P=V/'preview'
target=S if sys.argv[1]=='live' else P
db=target/'data/library.sqlite3'
if target==P:
 db.parent.mkdir(exist_ok=True)
 if not db.exists():shutil.copy2(B/'library.sqlite3',db)
else:
 for name in ['layers.json','app.js','test_layers.py']:
    assert (S/name).read_bytes()==(B/name).read_bytes()
old='jasper-workflow-trial-v010';new='jasper-workflow-trial-v020'
ob='local-ob-insurance-course';pdf='insurance-illustration-facts-candidate';ox='oxr-document-parser-trial-20261210'
dest=S/'data/evidence'/N.name
z='jasper-workflow-v0.2.0.zip'
sha=hashlib.sha256((N/z).read_bytes()).hexdigest()
assert sha==(V/'digest.txt').read_text() and sha in (N/'checks.txt').read_text()
h=N/'index.html';h.write_text(h.read_text().replace('DIGEST',sha));assert sha in h.read_text()
url='http://127.0.0.1:8769/evidence/'+N.name+'/index.html'
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
def fmt(v):return json.dumps(v,ensure_ascii=False)
with sqlite3.connect(db) as c:
 c.execute('attach database ? as orig',((B/'library.sqlite3').as_uri()+'?mode=ro',))
 c.execute('BEGIN IMMEDIATE')
 def get(k):
    row=c.execute('select body from main.skills where id=?',(k,)).fetchone()
    assert row==c.execute('select body from orig.skills where id=?',(k,)).fetchone()
    return json.loads(row[0])
 def event(k,action):
    c.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(k,action,fmt(dict(id=k,version='0.2.0',evidence=url)),stamp))
 def update(k,d,action):
    c.execute('update skills set body=?,updated=? where id=?',(fmt(d),stamp,k))
    event(k,action)
 d=get(old)
 assert hashlib.sha256(Path(d['package_path']).read_bytes()).hexdigest()==d['package_sha256']
 d.update(id=new,material_id=new,revision='0.2.0',title=d['title'].replace('0.1.0','0.2.0'),summary='按交付物区分 OB 产品资料、课件、计划书取数和独立复核，并匹配录音提案、宏观全景研究。试用包需按路径读取。',source_url=url,evidence=url,skill_path=str(dest/'jasper-workflow'),package_path=str(dest/z),package_sha256=sha,package_url='http://127.0.0.1:8769/uploads/'+z,verification='解压包结构检查、38 项原有检查和 26 个场景通过。另核对 5 项本机入口及登记。未运行产品提取。',examples='请读取本机试用包 '+str(dest/'jasper-workflow/SKILL.md')+'，根据本次交付目标预览工作流程，列出首选 Skill、可选辅助及待确认事项。先不写库、不上传、不安装。',tags=d['tags']+['OB','保险资料','Deck','RW Macro Research'])
 c.execute('insert into materials values(?,?,?,?,?,?)',(new,'link',url,'v0.2.0 独立试用包','已分析',stamp))
 c.execute('insert into skills values(?,?,?,?,?,?,?)',(new,new,d['title'],d['category'],d['status'],fmt(d),stamp))
 event(new,'收录 v0.2.0 试用包 · 未安装')
 event(old,'保留为历史版本 · 证据不变')
 d=get(ob)
 d.update(stage='R',label='提取 OB 产品小册子、产品手册和保单条款',summary='给 OB 知识库增加新产品时，从这里开始。先查同款和版本，再按原件整理差异和入库候选。也可核查港险培训课件。',recommendation='OB 产品资料提取和课件审核首选。项目内只取计划书数据时沿用原 PDF 工具。',purpose='OB 深度提取、资料补录准备、港险课件 01 逐页透视及 02 全篇逻辑。',inputs_outputs='产品册子与保单条款 → 主卡候选、原页出处、脚注、差异和缺件。课件 → 01 逐页透视或 02 全篇逻辑。',workflow='只读查重 → 核对原件版本 → 按 00 规范整理 L0–L6 → 对照原页与差异 → 按授权范围处理。',course_example=d['examples'],examples='$ob-insurance-course 请按 OB 知识库规范深度提取这款产品的小册子和保单条款。只读查重，核对公司、产品代际及版本，保留原文、PDF 顺序页、印刷页和脚注，区分手册示例与合同条款。交付主卡候选、差异和待确认清单，先不写库。',tags=d['tags']+['OB入库','产品册子','手册提取','产品资料提取','产品小册子提取','保单条款提取','OB知识库','保险PDF'])
 update(ob,d,'补充 OB 产品资料提取推荐与课件示例')
 d=get(pdf)
 d.update(stage='V',label='独立复核保险 PDF 已提取的金额、页码与脚注',summary='已有字段表要回查原件时，按需试用。可定位原句、表格与脚注，差异留给人工核对。OB 新产品资料请先用 OB Insurance Course。',purpose='逐项复核已有保险字段、算例差异及漏项。保留历史取证和独立试用能力。',examples='请读取保险 PDF 事实抽取试用包，先独立核对原件，再与已有字段表比对。列出金额差异、原句、双页码、脚注、遗漏及待确认事项。仅在副本中验证，不写入 OB，不安装。',historical_example=d['examples'])
 update(pdf,d,'改为专项独立复核 · 保留试用包及样本')
 event(ox,'归入专项识别辅助 · 安装状态不变')
 assert c.execute('pragma integrity_check').fetchone()==('ok',)
 if target==S:
    assert not dest.exists() and not (S/'data/uploads'/z).exists()
    shutil.copytree(N,dest)
    shutil.copy2(N/z,S/'data/uploads'/z)
    for n in ['app.js','layers.json','test_layers.py']:
        tmp=S/(n+'.v020.tmp')
        shutil.copy2(P/n,tmp);os.replace(tmp,S/n)
 print(target.name,c.execute('select count(*) from skills').fetchone(),sha)
