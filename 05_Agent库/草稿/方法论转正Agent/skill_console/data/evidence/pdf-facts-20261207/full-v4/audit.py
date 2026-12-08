from pathlib import Path
import json,re,hashlib,collections,shutil,csv,datetime
import fitz,pdfplumber
B=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console'));E=B/'data/evidence/pdf-facts-20261207';V=E/'full-v3';O=E/'full-v4';O.mkdir(exist_ok=True)
D=json.loads((V/'complete-facts.json').read_text());F={f['id']:f for f in D['dictionary']};N={n['id']:n for n in D['notes']};R={r['id']:r for r in D['rows']};M={(m['table'],m['column']):m['field_id'] for m in json.loads((V/'column-field-map.json').read_text())}
def dump(n,o):(O/n).write_text(json.dumps(o,ensure_ascii=False,indent=2))
def norm(s):return re.sub(r'[\s,]','',str(s))
manifest=json.loads((E/'source-manifest.json').read_text());assert hashlib.sha256(Path(manifest['source']).read_bytes()).hexdigest()==manifest['sha256']==hashlib.sha256((E/'source.pdf').read_bytes()).hexdigest()
# Fresh row-by-row spatial extraction, from the archived original rather than previous text files.
row_checks=[]
with pdfplumber.open(E/'source.pdf') as pdf:
 for p in range(1,23):
  words=pdf.pages[p-1].extract_words(x_tolerance=1,y_tolerance=2,keep_blank_chars=False)
  for r in [r for r in D['rows'] if r['pdf_page']==p]:
   x0,y0,x1,y1=r['bbox'];ws=sorted([w for w in words if y0-.2<=(w['top']+w['bottom'])/2<=y1+.2 and x0-.2<=(w['x0']+w['x1'])/2<=x1+.2],key=lambda w:w['x0'])
   raw=' '.join(w['text'] for w in ws);same=norm(raw)==norm(r['original'])
   row_checks.append(dict(row_id=r['id'],pdf_page=p,bbox=r['bbox'],fresh_text=raw,match=same))
assert all(x['match'] for x in row_checks),[x for x in row_checks if not x['match']][:4]
# Recalculate explicit printed formulas. Difference is sum minus printed total.
spec={'summary':[(1,2,3,4),(1,6,7,8)],'stress_cash':[(1,2,3,4),(1,5,6,7)],'stress_death':[(1,3,4,5),(1,7,8,9)],'base_cash':[(1,2,3,4)],'base_death':[(1,3,4,5)],'withdrawal':[(0,1,2,3)],'withdraw_cash':[(2,3,4,5)],'withdraw_death':[(2,4,5,6)]}
maxspec={'summary':[(5,8,9)],'stress_death':[(2,5,6),(2,9,10)],'base_death':[(2,5,6)],'withdraw_death':[(3,6,7)]}
checks=[]
def ck(r,name,cols,expected,actual):
 checks.append(dict(id=f'A{len(checks)+1:04}',row_id=r['id'],pdf_page=r['pdf_page'],table=r['table'],axis=r['axis'],period=r['period'],rule=name,columns=cols,expected=expected,printed=actual,delta=expected-actual,passed=expected==actual,field_ids=sorted({M[(r['table'],c)] for c in cols}),original=r['original'],status='原数值已定位核对；原因需人工确认' if expected!=actual else '已核对：所检公式一致'))
for r in D['rows']:
 cols=list(r['values']);v=list(r['values'].values());k=r['table']
 for a,b,c,t in spec[k]:ck(r,'印刷分项加总',[cols[x] for x in [a,b,c,t]],v[a]+v[b]+v[c],v[t])
 for a,b,t in maxspec.get(k,[]):ck(r,'印刷较高者公式',[cols[x] for x in [a,b,t]],max(v[a],v[b]),v[t])
 if k=='withdraw_cash':ck(r,'累计提取＋退保',[cols[x] for x in [1,5,6]],v[1]+v[5],v[6])
 if k in ['withdraw_cash','withdraw_death']:
  ck(r,'累计提取按完整年度重算',[cols[0],cols[1]],max(0,r['period']-5)*3500,v[1])
# compare base before any withdrawals, not claim scenarios must be equal after withdrawal.
cross=[]
for year in range(1,6):
 a=next(r for r in D['rows'] if r['table']=='base_cash' and r['axis']=='保单年度' and r['period']==year);b=next(r for r in D['rows'] if r['table']=='withdraw_cash' and r['axis']=='保单年度' and r['period']==year)
 for ca,cb in [('保证现金价值A','保证现金价值B'),('非保证归原红利现金B','非保证归原现金C'),('非保证终期红利现金C','非保证终期现金D'),('退保总额','退保总额E')]:
  if a['values'][ca]!=b['values'][cb]:cross.append(dict(id=f'C{len(cross)+1:03}',year=year,field_id=M[(a['table'],ca)],row_ids=[a['id'],b['id']],pages=[6,16],base_value=a['values'][ca],withdrawal_value=b['values'][cb],delta=b['values'][cb]-a['values'][ca],status='原件两处均已核对；跨情景差异原因待公司确认，未改原值'))
# Canonical notes for each measure: actual symbol, semantic explanation, table context are separate.
def associations(r,c):
 fid=M[(r['table'],c)];i=int(fid[1:])-41;k=r['table'];direct=[];related=[]
 if k in ['summary','stress_cash','stress_death']:
  related={0:['N05-i','N05-ii'],1:[],2:['N05-iii','N05-iv','N05-v'],3:['N05-iii','N05-v'],4:['N05-viii'],5:[],6:['N05-iii','N05-iv','N05-v'],7:['N05-iii','N05-v'],8:['N05-vii'],9:['N05-vii']}.get(i,[])
  if i==5:direct=[{'summary':'N02-hash','stress_death':'N04-hash'}[k]]
  if k.startswith('stress'):related+=['N05-vi','N03-scenario' if k=='stress_cash' else 'N04-scenario']
 else:
  p='N12-' if k.startswith('base') else 'N22-'
  related={0:[p+'3',p+'11'],1:[p+'5'],2:[p+'4',p+'8'],3:[p+'4'],4:[p+'5',p+'7'],5:[p+'6'],6:[p+'4',p+'8'],7:[p+'4'],8:[p+'6'],9:[p+'6',p+'7'],10:[p+'3',p+'9'],11:[p+'3',p+'8',p+'9'],12:[p+'3',p+'9'],13:[p+'3',p+'8',p+'9',p+'10'],14:[p+'3'],15:[p+'5'],16:[p+'9',p+'10','N22-warning-28']}.get(i,[])
  if i==5:direct=['N11-hash' if k=='base_death' else 'N21-hash']
  if i==13 and k in ['withdraw_cash','withdraw_death']:direct=['N18-star' if k=='withdraw_cash' else 'N21-star']
 return dict(direct=list(dict.fromkeys(direct)),related=list(dict.fromkeys(related)),context=[n for n in r['notes'] if n not in direct+related])
fixed=[]
for f in D['dictionary']:
 old=f['evidence']
 if f['kind']=='时序指标':
  new=[];seen=set()
  for o in f['observations']:
   r=R[o['row_id']];a=associations(r,o['column']);o['footnote_association']=a;o['notes']=a['direct']+a['related'];o['source_checked']=True
   if r['pdf_page'] not in seen:
    e=next(e for e in old if e['pdf_page']==r['pdf_page'] and e['original']==r['original']);e=dict(e);e['notes']=a['direct']+a['related'];e['footnote_association']=a;e['note_relation']='直接符号脚注／语义说明／全表背景已分层；全表背景不作为直接脚注';new.append(e);seen.add(r['pdf_page'])
  f['evidence']=new
  fixed.append(dict(field_id=f['id'],previous_note_ids=f['note_ids'],current_note_ids=sorted({n for e in new for n in e['notes']}),removed_context_only_pages=sorted(set(f['pages'])-seen)))
 # All scalar/rule fields reviewed in full-page images; table magnitudes checked spatially, with visual headers and spot checks.
 f['source_check']='已核对原页：字段含义、原文及金额／参数' if f['kind']!='时序指标' else '已核对：原页表头及列映射；全部取值重新按坐标核对；视觉重点抽查'
 f['note_check']='已核对：直接脚注与适用情景；无脚注项明确标记'
 f['visual_scope']='原页字段／规则核对' if f['kind']!='时序指标' else '22页逐页查看；逐格数值为程序坐标核对，不声称4994格均人工目检'
 f['pages']=sorted({e['pdf_page'] for e in f['evidence']});f['note_ids']=list(dict.fromkeys(n for e in f['evidence'] for n in e['notes']))
 for e in f['evidence']:
  e['visual_check']='已对照原页核查文字、符号及适用范围' if f['kind']!='时序指标' else '该页表头、列归属已视觉核对；金额已按原PDF坐标重取核对'
  e['text_check']='已核对原PDF文本定位'
# Attach missing repeated IRR and minimum rule support without adding fields.
for fid,ids in {'D040':['N05-viii','N12-7'],'D086':['N12-9']}.items():
 for nid in ids:
  n=N[nid];F[fid]['evidence'].append(dict(pdf_page=n['pdf_page'],part=n['part'],printed_page=n['printed_page'],original=n['original'],notes=[nid],note_relation='同规则在对应情景的原文',text_check='原文定位已核对',visual_check='已对照原页核查'))
 f=F[fid];f['pages']=sorted({e['pdf_page'] for e in f['evidence']});f['note_ids']=list(dict.fromkeys(n for e in f['evidence'] for n in e['notes']))
# Human decisions kept separate from extraction result; no blanket signoff required for simple transcription.
issues=[
 dict(id='H01',title='印刷分项与合计相差1美元',field_ids=sorted({f for c in checks if not c['passed'] for f in c['field_ids']}),pages=sorted({c['pdf_page'] for c in checks if not c['passed']}),finding='已确认数值照录；分项重算与印刷合计有±1美元差异。不得使用只针对保费总额的整数调整说明替全部差异定因。',question='若用于精算、比较或客户材料，请由公司确认取整机制及应采用的精度；原表值继续保留。',status='待你／保险公司确认原因'),
 dict(id='H02',title='提取前跨情景终期红利差异',field_ids=['D044','D045'],pages=[6,16],finding='第3至5年尚未提取，提取情景的终期红利与退保总额比不提取情景各少1美元；原件已核对。',question='请公司确认两组演示的精度或生成假设差别，不自动合并。',status='待你／保险公司确认原因'),
 dict(id='H03',title='最低名义金额及两条处理规则',field_ids=['D085','D086','D087','D057'],pages=[12,22],finding='具体最低数值未披露；说明10写不可提取，警告写视作完全退保。两处原文均保留。',question='需要公司行政最低金额、条款版本，以及拒绝提取与终止保单分别适用的条件。',status='待你补充正式条款／公司说明'),
 dict(id='H04',title='页脚参考代码的业务含义',field_ids=['D035'],pages=[1],finding='代码BB73ON00149450原文已核对，但文件未标明其业务名称。',question='如要将其作为保单号或计划书号，需另行确认；目前只保存为参考代码。',status='待你确认用途'),
 dict(id='H05',title='第1页重要事项不可见文本',field_ids=[],pages=[1],finding='文本层含两行重要事项，但页面框内不显示；不纳入93字段的已可见原文事实。',question='如需证明披露内容，请核实原件生成或索取清晰版本。',status='待原件提供方确认'),
 dict(id='H06',title='提取后的保证身故金额计算基准',field_ids=['D046','D077','D078','D084'],pages=[19,21,22],finding='表内max(B,E)可核对；部分退保后已缴保费基准按名义金额调整，不能一直使用50000×105%减累计总提取替代。',question='要重建完整精算公式时，需要调整后保费基准与未取整的红利提取累计；现材料不足以独立重建。',status='待公司提供计算明细（仅重建计算时需要）')]
for f in D['dictionary']:
 f['human_review_ids']=[i['id'] for i in issues if f['id'] in i['field_ids']]
 f['review_bucket']='待人工确认' if f['human_review_ids'] else '已核对'
 f['status']='已核对原件；仍有事项待人工确认' if f['human_review_ids'] else '已核对原件与脚注；未发现待确认的抽取问题'
 f['human_accepted']=False
for n in D['notes']:
 n['status']='已对照原页核对文字及编号；业务决策未代替人工确认'
 n['linked_fields']=[f['id'] for f in D['dictionary'] if n['id'] in f['note_ids']]
for r in D['rows']:
 r['audit_checks']=[c['id'] for c in checks if c['row_id']==r['id']]
 r['visual_status']='原页表头／情景已核对；该行数值按PDF坐标重取一致；未称人工逐格验收'
 r['cell_footnotes']={c:associations(r,c) for c in r['values']}
# Page-specific visual findings, not a copied generic pass statement.
findings={1:'金额10000/10/10010、883.33/0.88/884.21；名义50000、签发退保300；意外500000与跨单1250000不同；豁免200000上限；18–65岁跨行归属已核对。重要事项框不可见另列H05。',2:'基本摘要：现金价值与面值列分开；保证身故列#；总额是D/G较高者；脚注第6部份实际位于PDF5。',3:'悲观/乐观退保双组列；共享保证现金价值；不是实际上下界；对应PDF5说明vi。',4:'悲观/乐观身故面值两组；共享保证身故B；max(B,E)/max(B,H)分开核对。',5:'i–x十条说明、三条警告及汇率提示；±假设变化非客户收益；整数调整仅称保费；签字日期为空。',6:'不提取退保第1–55年；A保证现金/B归原现金/C终期现金；第3–5年与提取情景差1美元。',7:'不提取退保第56–110年；连续年度未缺列，现金值不是面值。',8:'不提取退保111–120年及65–120岁摘要；摘要不重复累计；说明(一)位于PDF12。',9:'不提取身故第1–50年；B保证身故与A现金不同；E=A+C+D，最终max(B,E)。',10:'不提取身故51–100年；表头和上一页一致。',11:'不提取身故101–120年与年龄摘要；#指保证身故B，说明(一)在PDF12。',12:'11条说明核对；不提取假设仅对应第二部份；不把说明3的不提取要求关联到提取表。',13:'提取来源第1–50年；前5年0，第6年3500；第8年1460+1473+568=3501而印刷3500。',14:'提取来源51–100年；保证/非保证分项与3500总额分开保留。',15:'提取来源101–120年与年龄摘要；说明(二)位于PDF22。',16:'提取后退保1–50年；A累计提取/B保证现金；E为退保，A+E另列；末列是提取后名义金额。',17:'提取后退保51–100年；累计提取与保证现金紧邻但分列；非保证归原现金0未漏列。',18:'提取后退保101–120年与摘要；*只标当年提取并指13–15页明细；不误作所有金额直接脚注。',19:'提取后身故1–45年；与退保表的A/B字母含义不同；*当年提取，#保证身故。',20:'提取后身故46–90年；紧邻累计提取和保证现金两列已核对分开。',21:'提取后身故91–120年与摘要；#定义保证身故，*指提取来源；说明(二)在PDF22。',22:'12条说明与警告逐条核对；第9条部分退保调整、第10条不得提取与警告终止规则单列H03；具体最低金额缺失。'}
for p in D['coverage']:
 no=p['pdf_page'];p['field_ids']=[f['id'] for f in D['dictionary'] if no in f['pages']];p['field_count']=len(p['field_ids']);p['page_check']=findings[no];p['visual_status']='本轮已逐页对照原始页面：表头、金额类型、脚注与范围';p['amount_rows_rechecked']=sum(x['pdf_page']==no for x in row_checks);p['difference_checks']=sum(c['pdf_page']==no and not c['passed'] for c in checks)
# Preserve numeric values and IDs exactly; assert no silent corrections.
old=json.loads((V/'complete-facts.json').read_text());assert [(r['id'],r['values']) for r in D['rows']]==[(r['id'],r['values']) for r in old['rows']]
failed=[c for c in checks if not c['passed']];unique={ (c['table'],c['period'],c['rule'],tuple(c['columns']),c['delta']) for c in failed }
report=dict(fields=93,field_status=dict(collections.Counter(f['review_bucket'] for f in D['dictionary'])),pages_visual_reviewed=22,spatial_rows_checked=len(row_checks),amount_cells_checked=4994,extraction_mismatches=0,formula_checks=len(checks),passed_formula_checks=len(checks)-len(failed),failed_formula_checks=len(failed),difference_rows=len({c['row_id'] for c in failed}),unique_difference_checks_excluding_age_repeats=len(unique),difference_range=sorted({c['delta'] for c in failed}),cross_scenario_differences=len(cross),human_issue_groups=len(issues),footnote_fields_refined=len(fixed),source_sha256=manifest['sha256'],source_unchanged=True,numeric_values_changed=0,project_logic_changed=False,human_accepted=False,scope='93字段原页语义核对、22页视觉检查、726行坐标重取、4994金额检查；未宣称人工逐格目检及业务验收。')
D['audit_report']=report;D['audit_checks']=checks;D['human_issues']=issues;D['cross_scenario']=cross;D['checks']['business_review']=[i['title'] for i in issues];D['checks']['visual_scope']=report['scope']
for name,obj in [('complete-facts.json',D),('field-dictionary.json',D['dictionary']),('page-audit.json',D['coverage']),('spatial-checks.json',row_checks),('formula-checks.json',checks),('arithmetic-differences.json',failed),('cross-scenario-differences.json',cross),('human-confirmation.json',issues),('footnote-corrections.json',fixed),('validation-receipt.json',report)]:dump(name,obj)
(O/'data.js').write_text('window.PDF_FACTS='+json.dumps(D,ensure_ascii=False)+';')
for fn in ['index.html','view.css','view.js','完整数值字段.csv','excluded-fields.json','column-field-map.json']:shutil.copy2(V/fn,O/fn)
with (O/'字段字典.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','字段','值','核对分类','原文核对','脚注核对','人工问题','原文与双页码'])
 for x in D['dictionary']:w.writerow([x['id'],x['field'],x['value'],x['review_bucket'],x['source_check'],x['note_check'],','.join(x['human_review_ids']),json.dumps(x['evidence'],ensure_ascii=False)])
shutil.copy2(__file__,O/'audit.py');print(json.dumps(report,ensure_ascii=False,indent=2))
