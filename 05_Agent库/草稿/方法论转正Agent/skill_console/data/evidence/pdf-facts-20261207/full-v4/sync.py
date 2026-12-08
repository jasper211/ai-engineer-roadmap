from pathlib import Path
import json,sqlite3,datetime,hashlib,shutil,re
import pdfplumber
B=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console'));E=B/'data/evidence/pdf-facts-20261207';O=E/'full-v4';D=json.loads((O/'complete-facts.json').read_text());n=lambda s:re.sub(r'\s+','',s)
with pdfplumber.open(E/'source.pdf') as pdf:pages=[n(p.extract_text()) for p in pdf.pages]
for f in D['dictionary']:
 for e in f['evidence']:assert n(e['original']) in pages[e['pdf_page']-1],f['id']
for r in D['rows']:
 for c,a in r['cell_footnotes'].items():
  if r['table'].startswith('withdraw'):assert not any(x.startswith('N12') for x in a['direct']+a['related'])
assert set(f['review_bucket'] for f in D['dictionary'])=={'已核对','待人工确认'}
assert len(D['dictionary'])==93
c=sqlite3.connect(B/'data/library.sqlite3');backup=sqlite3.connect(O/'console-before.sqlite3');c.backup(backup);backup.close();sid='pdf-facts-trial-20261207';body=json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0]);(O/'console-record-before.json').write_text(json.dumps(body,ensure_ascii=False,indent=2));url='http://127.0.0.1:8769/evidence/pdf-facts-20261207/full-v4/index.html';now=datetime.datetime.now(datetime.timezone.utc).isoformat()
body.update(title='PDF计划书核查｜73已核对·20待确认',summary='93字段逐页核查：73项无待确认抽取问题，20项关联人工确认；22页／726行／4994数值核对；96项±1美元公式差异涉及94行。',source_url=url,evidence=str(O/'index.html'),validation_scope=D['audit_report'],verification='本轮22页原页视觉核查；726行按原PDF坐标重新取回一致。脚注按直接符号、语义说明、整表背景分开；17个指标重新整理脚注关联。',limitations='未宣称4994格全量人工目检或业务验收。6组人工问题详见工作台：加总、跨情景差异、最低金额规则、参考代码、不可见文字、部分退保计算基准。',previous_report=str(E/'full-v3/index.html'))
with c:
 c.execute('update skills set title=?,body=?,updated=? where id=?',(body['title'],json.dumps(body,ensure_ascii=False),now,sid))
 c.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(sid,'93字段逐页原件核查V4',json.dumps(D['audit_report'],ensure_ascii=False),now))
assert json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0])['source_url']==url
r=dict(record=sid,url=url,db_readback=True,all_field_quotes_rechecked=True,no_cross_scenario_N12_notes_on_withdrawal=True,updated=now,project_logic_changed=False,files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('*.json')})
(O/'sync-receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));shutil.copy2(__file__,O/'sync.py');shutil.copy2('/tmp/audit_pdf_ui.py',O/'build_view.py');print('All 93 field quotes rechecked and console record updated')
