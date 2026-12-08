from pathlib import Path
import json,sqlite3,datetime,hashlib,shutil
b=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console');o=b/'data/evidence/pdf-facts-20261207/full-v2';d=json.loads((o/'complete-facts.json').read_text())
for f in d['facts']:
 p=f['pdf_page'];f.update(part=1 if p<=5 else 2 if p<=12 else 3,printed_page=p if p<=5 else p-5 if p<=12 else p-12)
 name=f['field'];f['notes']=[]
 if '名义' in name and p==1:f['notes']=['N01-star']
 if '征费' in name:f['notes']=['N01-double-star']
 if '豁免' in name:f['notes']=['N01-tilde']
 if '意外护理' in name or '跨保单终身' in name:f['notes']=['N01-hash']
 if 'IRR' in name:f['notes']=['N22-7']
 if '最低名义' in name:f['notes']=['N22-10','N22-warning-28']
 if f.get('derived'):f['notes']=['N22-3','N22-8','N22-9']
 if name=='意外护理保障年龄':f['original']='年屆18\n- 意外護理保障 不適用 500,000# 免費 不適用\n至65歲';f['status']='跨行版式已视觉核对；18至65岁适用年龄，业务待复核'
 if name=='计划书编号':f['field']='页脚参考代码';f['status']='代码原文已读取；其业务含义未由文档明确标注，待人工确认'
 if name=='最低名义金额数值':f['status']='缺失项：全文未发现具体行政最低数值；须查正式条款／公司规则'
for n in d['notes']:
 n['linked_fields']=[f['id'] for f in d['facts'] if n['id'] in f['notes']]
for l in d['ledger']:
 if l['pdf_page']==1 and l['id'] in ['P01-L001','P01-L002']:l['status']='文本层可抽取，但页面重要事项框的可见性／阅读顺序异常，需对照原PDF人工确认'
d['checks']['business_review']=['最低名义金额及禁止提取／视作退保的适用条件','第1页重要事项文本层与可见版式差异','参考代码含义未明确','演示、非保证及正式合同边界'];d['checks']['visual_scope']='22页结构总览已核对；上一轮1/13/16/22页字段抽样；未逐单元格人工验收'
(o/'complete-facts.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));(o/'data.js').write_text('window.PDF_FACTS='+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+';')
(o/'coverage.json').write_text(json.dumps(d['coverage'],ensure_ascii=False,indent=2))
js=o/'view.js';s=js.read_text();s=s.replace("E(r.status)]));","E(r.status)+(r.notes||[]).map(id=>{const n=D.notes.find(x=>x.id===id);return '<details><summary>'+E(id)+'</summary><pre>'+E(n.original)+'</pre></details>'}).join('')]));")
s=s.replace("if(view==='rows'||view==='review'){out=", "if(view==='rows'||view==='review'){out=")
s=s.replace("$('#content').innerHTML=out||", "if(view==='review')out='<article class=\"card\"><strong>非数值复核项</strong><ul>'+D.checks.business_review.map(x=>'<li>'+E(x)+'</li>').join('')+'</ul><p>以下94条为表格加总差异，含重复摘要出现次数，不代表94个独立错误。</p></article>'+out;$('#content').innerHTML=out||")
js.write_text(s)
# Update existing reference, preserve V1 and before-state backup.
c=sqlite3.connect(b/'data/library.sqlite3');backup=sqlite3.connect(o/'console-before.sqlite3');c.backup(backup);backup.close();sid='pdf-facts-trial-20261207';body=json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0]);(o/'console-record-before.json').write_text(json.dumps(body,ensure_ascii=False,indent=2))
url='http://127.0.0.1:8769/evidence/pdf-facts-20261207/full-v2/index.html'
body.update(title='PDF计划书完整事实｜永明22页',summary='完整字段可直接查看：37基础字段、8类表格726行／4994数值单元格、50条说明脚注。',source_url=url,evidence=str(o/'index.html'),verification='726条表格行双解析器对照一致；94条加总差异（含摘要重复）待复核；22页结构视觉核对。未完成全量人工验收。',inputs_outputs='原始22页计划书 → 可筛选字段、逐行表格、原文／双页码／坐标、脚注关联、复核队列及CSV/JSON。',limitations='完整抽取不等于业务审核通过。最低名义金额条件、原页不可见文字及加总差异均保留复核。',validation_scope=d['checks'],previous_report=str(o.parent/'验证报告.html'))
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
with c:
 c.execute('update skills set title=?,body=?,updated=? where id=?',(body['title'],json.dumps(body,ensure_ascii=False),now,sid))
 c.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(sid,'完整PDF事实与脚注同步',json.dumps({'url':url,'counts':d['checks'],'project_logic_changed':False},ensure_ascii=False),now))
assert json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0])['source_url']==url
(o/'sync-receipt.json').write_text(json.dumps({'url':url,'record':sid,'database_readback':True,'source_unchanged':True,'project_logic_changed':False,'console_change':'新增只读本机证据路由；原业务状态流程未改变'},ensure_ascii=False,indent=2))
shutil.copy2('/tmp/finalize_pdf_v2.py',o/'finalize.py');shutil.copy2('/tmp/pdf_ui.py',o/'build_view.py')
print(json.dumps(d['checks'],ensure_ascii=False))
