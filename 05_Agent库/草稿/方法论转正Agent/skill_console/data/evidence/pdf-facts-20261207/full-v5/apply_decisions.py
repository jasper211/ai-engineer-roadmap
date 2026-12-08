from pathlib import Path
import json,shutil,datetime,sqlite3,csv,hashlib
B=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console'));E=B/'data/evidence/pdf-facts-20261207';V=E/'full-v4';O=E/'full-v5';O.mkdir(exist_ok=True)
for p in V.iterdir():
 if p.suffix in ['.html','.css','.js','.json','.csv']:shutil.copy2(p,O/p.name)
shutil.copytree(V/'crops',O/'crops',dirs_exist_ok=True);shutil.copy2('/tmp/pdf-first-page-poppler.png',O/'page-01-poppler.png')
D=json.loads((V/'complete-facts.json').read_text());now=datetime.datetime.now(datetime.timezone.utc).isoformat()
choices={
'H01':('处理方式已确认；差异原因未确认','保留原表金额、重算值及差额；内部归档和展示可继续，不自动修正、不宣称加总一致。','用于精密计算或解释差异原因时，补公司取整规则与精度说明。'),
'H02':('处理方式已确认；情景差异原因未确认','两种情景分别保存、分别展示；不自动合并，不将提取前差额解释为提取影响。','需要跨情景归因或互相替代时，补生成版本、假设及精度说明。'),
'H03':('继续待补正式规则；自动可行性判断受限','仅保存条款原文和演示金额；不据此判断可提取额度、拒绝条件或终止条件。','保险公司提供适用最低金额、行政规则版本、两种处理的触发条件。'),
'H04':('处理方式已确认；按页脚参考代码使用','保持原名和原值，仅用于文档查找；不作为保单号、正式业务主键或自动合并依据。','当前归档用途无需补件；未来拟用作正式标识时再核实业务含义。'),
'H05':('双渲染显示核查完成；待提供方补清晰版本','PyMuPDF与本轮Poppler均显示重要事项框空白；隐藏文字不作可见披露证据，其余字段照常归档。','原件提供方重新导出清晰PDF；涉及正式披露时需保险公司确认有效版本。'),
'H06':('按需补件；当前仅引用演示值','只引用原表年度值并检查已列max公式；不开发或运行自定义提取及身故金额外推。','仅在启动自定义计算时，补调整后保费基准、归原现金提取累计、计算顺序和精度。')}
for i in D['human_issues']:
 i['previous_status']=i['status'];i['status'],i['handling'],i['question']=choices[i['id']];i['handling_authorized']=True;i['authorization']='用户：按照你的建议执行吧';i['decision_at']=now;i['underlying_issue_resolved']=False
 if i['id']=='H05':i['display_evidence']='page-01-poppler.png'
for f in D['dictionary']:
 f['use_policy']=[{'issue_id':i,'handling':choices[i][1]} for i in f['human_review_ids']]
 if f['human_review_ids']:
  f['review_bucket']='已核对·用途受限';f['status']='原件已核对；处理方式已确认，按所列用途限制使用'
D['decision_receipt']={'authorized_groups':['H01','H02','H03','H04','H05','H06'],'current_handling_confirmed':['H01','H02','H04'],'formal_rules_required':['H03'],'source_replacement_needed':['H05'],'conditional_future_material':['H06'],'external_messages_sent':False,'production_logic_changed':False,'numeric_values_changed':0,'human_business_acceptance':False,'timestamp':now}
D['checks']['business_review']=[i['id']+'：'+i['status'] for i in D['human_issues']]
for fn,obj in [('complete-facts.json',D),('field-dictionary.json',D['dictionary']),('human-confirmation.json',D['human_issues']),('decision-receipt.json',D['decision_receipt'])]:(O/fn).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
(O/'data.js').write_text('window.PDF_FACTS='+json.dumps(D,ensure_ascii=False)+';')
h=(O/'index.html').read_text().replace('逐页核查 V4','处理决策 V5').replace('待人工确认字段','用途受限字段').replace('需要你确认（6组）','处理决策与补件（6组）').replace('<option>待人工确认</option>','<option>已核对·用途受限</option>')
h=h.replace('20个字段：原文已核对，关联6组人工确认事项。','20个字段：原文已核对，处理方式已确认；相关用途限制保留。第1、2、4组按确认方式继续使用，第3组待规则，第5组待清晰原件，第6组按需补件。')
h=h.replace('<a href="../full-v3/index.html">','<a href="../full-v4/index.html">保留的V4核查</a> · <a href="supplement-request.txt" download>补资料清单（未发送）</a> · <a href="../full-v3/index.html">')
(O/'index.html').write_text(h)
s=(O/'view.js').read_text().replace("let view='dictionary'","let view='human'").replace("['待人工确认字段',20]","['用途受限字段',20]")
s=s.replace("'<p><b>需要确认：</b>'","'<p><b>后续补资料：</b>'")
s=s.replace("E(i.finding)+'</p><p><b>需要确认：</b>'","E(i.finding)+'</p><p><b>已确认的处理方式：</b>'+E(i.handling)+'</p>'+(i.display_evidence?'<a target=\"_blank\" href=\"'+E(i.display_evidence)+'\">查看第二渲染器证据</a>':'')+'<p><b>后续补资料：</b>'")
s=s.replace("E(f.visual_scope)+'</p><p class=", "E(f.visual_scope)+'</p><p>'+E(f.use_policy.map(x=>x.issue_id+'：'+x.handling).join('；'))+'</p><p class=")
(O/'view.js').write_text(s)
with (O/'字段字典.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','字段','值','原件核对状态','用途状态','处理限制','原文证据'])
 for x in D['dictionary']:w.writerow([x['id'],x['field'],x['value'],x['source_check'],x['review_bucket'],json.dumps(x['use_policy'],ensure_ascii=False),json.dumps(x['evidence'],ensure_ascii=False)])
request='补资料清单（内部草稿，尚未对外发送）\n适用样本：永明万年青星河尊享II，5年缴，2026-05-19编印。页脚参考代码仅用于定位文件，不认定为保单号。\n\n'
for i in D['human_issues']:request+=i['id']+' '+i['title']+'\n当前处理：'+i['handling']+'\n补件条件／内容：'+i['question']+'\nPDF页：'+str(i['pages'])+'\n\n'
(O/'supplement-request.txt').write_text(request)
c=sqlite3.connect(B/'data/library.sqlite3');bk=sqlite3.connect(O/'console-before.sqlite3');c.backup(bk);bk.close();sid='pdf-facts-trial-20261207';body=json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0]);(O/'console-record-before.json').write_text(json.dumps(body,ensure_ascii=False));url='http://127.0.0.1:8769/evidence/pdf-facts-20261207/full-v5/index.html'
body.update(title='PDF事实使用决策｜93字段·限制保留',summary='6组事项已落实处理方式；73字段无抽取问题，20字段用途限制保留。第1/2/4组按确认方式使用，最低金额待规则，显示问题待清晰原件，自定义计算按需补件。',source_url=url,evidence=str(O/'index.html'),decision_receipt=D['decision_receipt'],previous_report=str(V/'index.html'))
with c:
 c.execute('update skills set title=?,body=?,updated=? where id=?',(body['title'],json.dumps(body,ensure_ascii=False),now,sid));c.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(sid,'落实用户确认的六组处理方案',json.dumps(D['decision_receipt'],ensure_ascii=False),now))
assert json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0])['source_url']==url
assert [(r['id'],r['values']) for r in D['rows']]==[(r['id'],r['values']) for r in json.loads((V/'complete-facts.json').read_text())['rows']]
shutil.copy2(__file__,O/'apply_decisions.py');print('Saved V5; values unchanged; DB readback passed');print('Handling visible:', 'E(i.handling)' in s)
