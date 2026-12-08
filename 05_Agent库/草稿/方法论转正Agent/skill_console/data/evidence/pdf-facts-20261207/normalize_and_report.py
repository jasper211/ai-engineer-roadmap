from pathlib import Path
import json,re,csv,hashlib,html,sqlite3,datetime,shutil
base=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console')
e=base/'data/evidence/pdf-facts-20261207'
def txt(p):return (e/f'page-{p:02}-plumber.txt').read_text()
def loc(p):return {'pdf_page':p,'part':1 if p<=5 else 2 if p<=12 else 3,'printed_page':p if p<=5 else p-5 if p<=12 else p-12}
rows=[];duplicates=[]
for kind,pages,cols in [('withdrawal',range(13,16),['guaranteed','reversionary_non_guaranteed','terminal_non_guaranteed','total']),('after_withdrawal',range(16,19),['withdrawal','cumulative_withdrawal','guaranteed','reversionary_non_guaranteed','terminal_non_guaranteed','surrender_total','withdrawal_plus_surrender','nominal'])]:
 for p in pages:
  for line in txt(p).splitlines():
   m=re.fullmatch(r'(\d+)(歲?)\s+(\d+)歲\s+([\d, ]+)',line)
   if not m:continue
   nums=[int(x.replace(',','')) for x in m[4].split()]
   if len(nums)!=len(cols):continue
   row={'table':kind,**loc(p),'year':int(m[1]),'age':int(m[3]),'currency':'USD',**dict(zip(cols,nums)),'original':line,'note_pages':[22] if kind=='withdrawal' else [18,22], 'verification':'文本结构化；仅PDF13/16页选定行已视觉抽查，未逐行人工验收'}
   row['sum_delta']=sum(nums[:3])-nums[3] if kind=='withdrawal' else sum(nums[2:5])-nums[5]
   (duplicates if m[2] else rows).append(row)
for kind in ['withdrawal','after_withdrawal']:
 assert sorted(r['year'] for r in rows if r['table']==kind)==list(range(1,121))
(e/'annual-facts.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(e/'duplicate-age-summary.json').write_text(json.dumps(duplicates,ensure_ascii=False,indent=2))
for kind in ['withdrawal','after_withdrawal']:
 rr=[r for r in rows if r['table']==kind]
 with (e/f'{kind}.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
facts=[]
def fact(name,value,p,needle,notes=[],status='已视觉核对字段；业务解释待确认'):
 quote=next(x for x in txt(p).splitlines() if needle in x)
 facts.append({'field':name,'value':value,**loc(p),'original':quote,'note_pages':notes,'status':status})
for a in [('产品','萬年青•星河尊享保險計劃 II - 5 年繳','建議書摘要'),('主权人','VIP先生，30岁，男，非吸烟者','保單主權人姓名'),('受保人姓名','VIP小弟弟','受保人姓名'),('受保人年龄',0,'上次生辰年齡'),('货币','USD','保單貨幣'),('初始名义金额',50000,'投保時名義'),('签发时退保价值',300,'保單繕發'),('基本年缴保费',10000,'投保時每年保費總額'),('年缴征费',10,'(2):'),('年缴含征费总额',10010,'(1) + (2)'),('月缴保费',883.33,'(3):'),('月缴征费',0.88,'(4):'),('月缴含征费总额',884.21,'(3) + (4)'),('缴费期及保障期','5年／终身','50,000 不適用 10,000.00'),('意外护理保障',500000,'500,000#')]:fact(a[0],a[1],1,a[2],[1])
fact('说明书有效期','2026-06-18',16,'有效期',[], '原文提取；非现行报价')
facts.append({'field':'提取额占计划总保费比例','value':0.07,'derived':True,'formula':'3500/(10000*5)','pdf_page':13,'support_pages':[1,13],'status':'计算值，不是原文承诺、收益率或IRR；含非保证价值及可能部分退保'})
(e/'selected-facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2))
notes={str(p):{'location':loc(p),'text':txt(p),'scope':'完整页面原文；未自动拆分所有脚注指向'} for p in [1,5,12,15,18,21,22]}
(e/'notes-verbatim.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2))
manifest=json.loads((e/'source-manifest.json').read_text());assert hashlib.sha256(Path(manifest['source']).read_bytes()).hexdigest()==manifest['sha256']==hashlib.sha256((e/'source.pdf').read_bytes()).hexdigest()
deltas=[r for r in rows if r['sum_delta']]
checks={'pages':22,'annual_rows':len(rows),'duplicate_summary_rows_excluded':len(duplicates),'sum_discrepancies':len(deltas),'by_table':{k:sum(r['table']==k for r in deltas) for k in ['withdrawal','after_withdrawal']},'source_copy_hash_matches':True,'visual_pages':[1,13,16,22],'scope':'双解析器原文留存；120年两组数据结构检查；视觉抽样，非逐行人工验收','sha256':manifest['sha256']}
(e/'checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
(e/'review-queue.json').write_text(json.dumps(deltas,ensure_ascii=False,indent=2))
shutil.copy2('/tmp/pdf_fact_trial.py',e/'extract_evidence.py')
shutil.copy2('/tmp/finish_pdf_facts.py',e/'normalize_and_report.py')
esc=html.escape
parts=['<!doctype html><meta charset="utf-8"><title>计划书事实抽取验证</title><style>body{max-width:1100px;margin:40px auto;padding:0 24px;font:16px/1.7 system-ui;color:#18332e;background:#f7f7f1}table{border-collapse:collapse;width:100%;background:white}td,th{padding:10px;border:1px solid #ccd5cf;text-align:left}code{overflow-wrap:anywhere}a{color:#12655c}h1,h2{line-height:1.3}.warn{padding:20px;background:#fff0cf}</style><h1>永明计划书 · 底层事实抽取验证</h1><p>2026-12-07｜独立本机验证｜未修改U20/U071运行逻辑｜未上传原文到外部模型</p>',f'<p>22页原件完整归档，SHA-256一致。结构化两组各120年数据，共{len(rows)}行；另隔离{len(duplicates)}条年龄摘要重复行。没有宣称全量事实准确率。</p>','<p><a href="source.pdf">原始PDF副本</a> · <a href="selected-facts.json">基础事实JSON</a> · <a href="annual-facts.json">年度数据JSON</a> · <a href="withdrawal.csv">提取分项CSV</a> · <a href="after_withdrawal.csv">提取后价值CSV</a> · <a href="notes-verbatim.json">脚注原文</a> · <a href="checks.json">检查结果</a> · <a href="review-queue.json">加总差异队列</a></p>','<h2>可以提取到哪一步</h2><p>文字型PDF能够保留原文、双页码、逐页图像与坐标；基础字段已抽样视觉核对，提取分项和提取后退保价值已结构化。其余身故保障／悲观乐观情景表保留原始解析结果，尚未完成字段标准化及逐行校验。18个原始表格见pages.json。</p>','<h2>需要人工复核的重点</h2><div class="warn"><ul><li>主权人30岁、受保人0岁，不可混为客户年龄。</li><li>每年提取3500美元含非保证红利，并非保证收益。7%为3500÷50000的计算比例，不是IRR。</li><li>PDF第13页第8年分项1460+1473+568=3501，原文总额3500。原文保留不修正。</li>',f'<li>两组240行有{len(deltas)}行分项加总与印刷总额不一致。可能与整数舍入有关，但不能据此全部认定无误。</li>','<li>基本情景与提取情景不可混表：第5年退保总额分别15581与15580。原文差异保留，原因需复核。</li><li>第22页说明8–10及末尾警告：超过红利余额会减少名义金额并涉及部分退保；低于最低名义金额的处理表述需核对正式条款。</li><li>6.50%为说明书所述演示上限，非保证回报；年缴/月缴、保费/征费、单项保障/跨保单上限均须分开。</li><li>本次未验证扫描PDF OCR、跨产品适配，也未作产品适合性判断。</li></ul></div>','<h2>基础事实与原文</h2><table><tr><th>字段</th><th>值</th><th>页序／原文</th></tr>']
for f in facts:parts.append(f'<tr><td>{esc(f["field"])}</td><td>{esc(str(f["value"]))}</td><td>PDF {f["pdf_page"]}<br>{esc(f.get("original",f.get("formula","")))}</td></tr>')
parts+=['</table><h2>页码与脚注追溯</h2><p>PDF1–5为第1部份1–5页；PDF6–12为第2部份1–7页；PDF13–22为第3部份1–10页。提取方案表共同关联PDF22说明（二）；PDF18、21另有表下脚注。PDF1保留*、**、~、#四类注释。原文保留不代表全部语义关系已人工确认。</p><ul>']
for p in range(1,23):parts.append(f'<li>PDF{p}／第{loc(p)["part"]}部份第{loc(p)["printed_page"]}页：<a href="page-{p:02}.png">页面图像</a> · <a href="page-{p:02}-plumber.txt">文本A</a> · <a href="page-{p:02}.txt">文本B</a></li>')
parts+=['</ul><h2>验收边界</h2><p>完成：原件哈希核验、全22页文本与图像留存、双解析器证据、两组120年连续性检查、重复摘要隔离、加总差异检测、PDF1/13/16/22视觉抽查。未完成：全部表格逐行视觉验收、条款业务确认、普适PDF事实抽取Skill封装。证据只代表本样本技术验证。</p>',f'<p>SHA-256：<code>{manifest["sha256"]}</code></p>']
(e/'验证报告.html').write_text(''.join(parts))
print(json.dumps(checks,ensure_ascii=False))
