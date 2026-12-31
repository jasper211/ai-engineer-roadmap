from pathlib import Path
import sqlite3,json,hashlib,collections,datetime,csv
from contextlib import closing
z=Path(__file__).resolve().parent
base=z.parents[4]
g=base/'Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿'
s=g/'方法论转正Agent/skill_console'
r=base/'项目工作区/Rw权益项目工作区'
l=r/'六线内容交付总控台/runs'
d=l/'20261222-12_S6研序工作台'
u=r/'原子服务设计/U071_新规解读包/service_data/ledger.sqlite3'
v=Path.home()/'Documents/Codex/2026-11-18/new-chat/outputs/内容交付总控台_v2'
def ro(f):
 c=sqlite3.connect(f.as_uri()+'?mode=ro',uri=True)
 c.row_factory=sqlite3.Row
 c.execute('pragma query_only=ON');c.execute('begin')
 return closing(c)
def read(f):return json.loads(f.read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
out={'observed':datetime.datetime.now().astimezone().isoformat(timespec='seconds'),'scope':'本地文件和只读查询。仅留运行元数据，未调用原服务。'}
with ro(s/'data/library.sqlite3') as c:
 k={'status':dict(c.execute('select status,count(*) from skills group by status')),'events':c.execute('select count(*) from events').fetchone()[0],'registered':[]}
 for id,title,body in c.execute("select id,title,body from skills where status='已接入' order by id"):
  a=json.loads(body);f=Path(a['installation_result']['installed_path'])/'SKILL.md'
  k['registered'].append(dict(id=id,title=title,revision=a['revision'],file_exists=f.is_file(),entry_sha256=sha(f) if f.is_file() else None))
 k['local_only_check']={x: (Path.home()/'.codex/skills'/x/'SKILL.md').is_file() for x in ['deck','grilling','rw-macro-research','oxr-document-parser']}
 out['skills']=k
with ro(d/'runtime/ledger.sqlite') as c:
 t=dict(c.execute("select id,mode,scope,status,seq,step,revision,cutoff,pinned,json_extract(original,'$.pauseData') as pauseData from tasks where id='a8add34a3233f48ac39867bc'").fetchone())
 t['pinned']=json.loads(t['pinned'])
 t['events']=[dict(x) for x in c.execute("select seq,rev,at,kind,status from events where task=? order by seq",(t['id'],))]
 t['attempts']=dict(c.execute('select state,count(*) from attempts where task=? group by state',(t['id'],)))
 out['s6']=t
with ro(u) as c:
 a=dict(c.execute('select job,vid,created,(select count(*) from console_reviews where version_id=r.vid) as version_review_rows from revisions r order by created desc limit 1').fetchone())
 out['U71']=a
jobs=[read(p) for p in v.glob('jobs/*/job.json')]
out['job_counts']=dict(collections.Counter(j['line'] for j in jobs))
for line in ['U21','U22']:
 j=max((a for a in jobs if a['line']==line),key=lambda x:x['created'])
 out[line]={i:j.get(i) for i in ['id','created','month','cutoff','human_review','status','release_approved','content_review_passed']}
h=read(v/'hkia_catalog.json');p=h['periods'][0];item=p['items'][0]
out['HKIA']=dict(generation=h['generation_enabled'],period=p['id'],basis=p['basis'],item=item['id'],status=item['status'])
a=v/'u20_full_monthly_data';m=a/'2026-11';p=m/read(m/'active_run.json')['path'];w=a/'_review_workspaces/2026-11/b83587311c298969-62cbf2396ab0362b'
j=read(w/'current.json');tr=read(w/'training/status.json');old=read(p/'training_candidate/status.json')
cut=lambda o:{k:o[k] for k in ['state','completed','total']}
out['U20']={'version':p.name,'decision':j['decision'],'identity_verified':j['identity_verified'],'release':j['formal_release_approved'],'candidate':cut(old),'training':cut(tr),'report_sha':sha(p/'report.html'),'training_sha':sha(w/'training/training.html'),'report_match':sha(p/'report.html')==j['binding']['report_sha256']==tr['binding']['report']['report_sha256'],'training_match':tr['html_sha256']==sha(w/'training/training.html'),'manifest_match':j['binding']['manifest_sha256']==tr['binding']['report']['manifest_sha256'],'active_match':str(p)==j['binding']['version_path']}
files=[s/'app.py',s/'README.md',g/'PTA/12_任务看板_Task_Dashboard/api/views.py',g/'PTA/06_开发技能_Develop_Skills/skills/execution_planning.py',g/'AIT/06_开发技能_Develop_Skills/skills/track_router.py',g/'VNW/06_开发技能_Develop_Skills/skills/l3_analysis_contract.py',g/'OB/06_开发技能_Develop_Skills/skills/knowledge_retrieval.py',g/'方法论转正Agent/promote_candidate.py',l/'20261217-01/U20输入对照.md',l/'20261218-01_需求基线_v1.0/00_总体需求说明书.md',next(l.glob('20261221-09*/490*.csv')),next(l.glob('20261221-10*/实施*.md')),d/'engine.py',d/'research.py',d/'service.py',d/'qa/验收记录.json',next(l.glob('E02_P0-3*/P0*.md')),v/'server.py',v/'hkia_catalog.json',w/'current.json',w/'training/status.json',p/'training_candidate/status.json']
out['evidence']=[dict(path=str(f).replace(str(base)+'/','').replace(str(Path.home()),'~'),sha256=sha(f)) for f in files]
print(out['U20'],t['attempts'],k['status'],sum(x['file_exists'] for x in k['registered']))
file=z/'现场摘要.json'
with file.open('x') as f:json.dump(out,f,ensure_ascii=False,indent=2)
