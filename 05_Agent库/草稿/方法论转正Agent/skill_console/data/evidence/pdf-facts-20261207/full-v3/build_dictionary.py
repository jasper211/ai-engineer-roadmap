from pathlib import Path
import json,re,shutil,hashlib,csv,collections
B=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console'))
E=B/'data/evidence/pdf-facts-20261207'; V=E/'full-v2'; O=E/'full-v3';O.mkdir(exist_ok=True)
D=json.loads((V/'complete-facts.json').read_text()); N={n['id']:n for n in D['notes']}; fields=[]
def norm(s):return re.sub(r'\s+','',str(s))
def loc(p):return dict(pdf_page=p,part=1 if p<=5 else 2 if p<=12 else 3,printed_page=p if p<=5 else p-5 if p<=12 else p-12)
def ev(p,q,notes=(),relation='直接说明'):
 text=(E/f'page-{p:02}-plumber.txt').read_text()
 assert norm(q) in norm(text),(p,q)
 return dict(**loc(p),original=q,notes=list(notes),note_relation=relation,text_check='已核对：原文可在该页文本层定位',visual_check='页面结构已核对；逐字人工复核待完成')
def add(name,value,definition,category,evidence,unit='文本',scope='本份计划书',kind='原文事实'):
 f=dict(id=f'D{len(fields)+1:03}',field=name,value=value,definition=definition,category=category,evidence=evidence,unit=unit,scope=scope,kind=kind,counted=True,status='原文定位已核对；业务／人工验收待复核',human_accepted=False)
 fields.append(f);return f
for x in D['facts']:
 if x['id'] in ['F017','F037']:continue
 splits={'F002':[('主权人姓名','VIP先生'),('主权人年龄',30),('主权人性别','男'),('主权人吸烟状况','非吸烟者')], 'F014':[('基本计划缴费期',5),('基本计划保障期','终身')], 'F033':[('首次建立日期','2026-05-19'),('编印日期','2026-05-19')]}
 cat='主体与产品' if x['id'] in ['F001','F002','F003','F004','F005','F018','F019','F020','F021'] else '保费与保障' if x['pdf_page']==1 and x['id'] not in ['F031','F032','F033'] else '文档与披露'
 for name,value in splits.get(x['id'],[(x['field'],x['value'])]):
  q=x['original'].replace('\\n','\n')
  f=add(name,value,'记录'+name+'；仅适用于本样本，不推定为正式合同承诺。',cat,[ev(x['pdf_page'],q,x.get('notes',[]))])
  f['previous_field_id']=x['id'];f['prior_check']=x['status']
  if name in ['主权人年龄','受保人年龄','基本计划缴费期']:f['unit']='岁' if '年龄'in name else '年'
  elif isinstance(value,(int,float)):f['unit']='USD'
  if x['id']=='F032':f['status']='代码原文已核对；代码业务含义待确认'
  if x['id']=='F036':f['definition']='演示总退保价值对应的年度总内部回报率上限；不是保证收益率。';f['unit']='%/年'
# Canonical measures: letters, scenario and year are dimensions, never new field IDs.
measure_defs=[
('累计缴付保费','截至该期表内列示的累计保费；不含征费。'),
('保证现金价值','对应年度及情景的保证现金价值。'),
('归原红利现金价值','表内非保证累积归原红利现金价值；与面值分别记录。'),
('终期红利现金价值','表内非保证终期红利现金价值。'),
('退保价值总额','表内列示的退保总额，保留印刷值；不以分项重算覆盖。'),
('保证身故保障金额','按保证身故公式确定的金额；不同于保证现金价值。'),
('归原红利面值','用于身故计算的非保证累积归原红利面值。'),
('终期红利面值','用于身故计算的非保证终期红利面值。'),
('身故分项合计','原表列示的保证现金价值与两项红利面值之和，不同于最终身故保障。'),
('身故保障总额','原表列示的最终身故保障总额；保留与分项合计的区别。'),
('保证现金提取金额','当年提取中来自保证现金价值的部分。'),
('归原红利现金提取金额','当年提取中来自归原红利现金价值的部分。'),
('终期红利现金提取金额','当年提取中来自终期红利现金价值的部分。'),
('当年现金提取总额','当年提取总额；来源表的提取总额与后续表的当年提取使用同一字段。'),
('累计现金提取金额','截至该期累计提取金额。'),
('累计提取加退保总额','原表列示的累计提取与当期退保总额之和，不能再与累计提取重复相加。'),
('提取后名义金额','提取情景下各期剩余名义金额；不同于投保时初始名义金额。')]
def canonical(c):
 if c=='缴付保费总额':return 0
 if c.startswith('保证现金价值'):return 1
 if '归原' in c and '现金提取' in c:return 11
 if '终期' in c and '现金提取' in c:return 12
 if c.startswith('保证提取'):return 10
 if '归原' in c and '现金' in c:return 2
 if '终期' in c and '现金' in c:return 3
 if '累计提取加退保' in c:return 15
 if '退保总额' in c:return 4
 if c.startswith('保证身故'):return 5
 if '归原' in c and '面值' in c:return 6
 if '终期' in c and '面值' in c:return 7
 if '分项合计' in c:return 8
 if '身故' in c and '总额' in c:return 9
 if c in ['当年提取','提取总额']:return 13
 if c.startswith('累计提取'):return 14
 if c=='提取后名义金额':return 16
 raise ValueError(c)
column_map=[]
for idx,(name,definition) in enumerate(measure_defs):
 refs=[]; evid=[];seen=set()
 for r in D['rows']:
  for col,val in r['values'].items():
   if canonical(col)!=idx:continue
   refs.append(dict(row_id=r['id'],column=col,value=val,pdf_page=r['pdf_page'],axis=r['axis'],period=r['period'],table=r['table'],scenario='悲观' if col.startswith('悲观') else '乐观' if col.startswith('乐观') else '原表基准',notes=r['notes'],issues=r['issues']))
   if r['pdf_page'] not in seen:
    evid.append(ev(r['pdf_page'],r['original'],r['notes'],'表格范围说明；非逐格直接脚注'));seen.add(r['pdf_page'])
 f=add(name,f'{len(refs)}个原表取值，见明细；年度及情景不重复计字段',definition,'年度价值指标',evid,'USD','按表格情景＋年度／年龄摘要区分',kind='时序指标')
 f['observations']=refs;f['status']='数值序列双解析器一致；加总差异保留；逐格人工验收待完成'
 for t,s in D['schemas'].items():
  for c in s['columns']:
   if canonical(c)==idx:column_map.append(dict(table=t,column=c,field_id=f['id']))
# Explicit rule parameters. Each has a distinct business purpose, no repeated note counted twice.
rules=[
('名义金额用途','计算保费及相关保单价值；不等于身故保障','N01-star'),
('征费适用费率基准日','保单日期或保单周年日','N01-double-star'),
('征费金额汇率敏感性','可能随汇率变化；所列金额仅供参考','N01-double-star'),
('演示附加保障纳入范围','基本利益演示不计入附加保障','N12-2'),
('红利分配比例假设','现行归原及终期红利分配比例维持不变','N12-3'),
('保单借贷假设','没有保单贷款或预支金额','N12-3'),
('基准情景提取假设','不提取任何款项','N12-3'),
('价值锁定假设','没有行使价值锁定选项','N12-3'),
('保费支付假设','全数支付应缴保费','N12-3'),
('提取发生时点','保单年度终结时','N22-3'),
('归原红利现金与面值关系','现金价值等于面值','N05-iii'),
('终期红利现金与面值关系','现金价值与面值未必相等','N05-iii'),
('已派发归原红利保证属性','一经派发，面值及现金价值成为保证金额','N05-iv'),
('红利结算价值类型','身故适用面值并受比较公式约束；退保、非身故终止或丧失行为能力给付适用现金价值','N05-iii'),
('未保证利益调整范围','实际金额可能较高、较低，某些情况下为零','N05-v'),
('悲观投资假设变动幅度','较现时假设投资回报每年下跌约1.80%；不是客户收益率','N05-vi'),
('乐观投资假设变动幅度','较现时假设投资回报每年上升约1.60%；不是客户收益率','N05-vi'),
('压力情景其他因素假设','索偿、开支、续保率等维持不变','N03-scenario'),
('压力情景边界含义','不代表实际投资回报的上限和下限','N03-scenario'),
('保证身故保障计算规则','max(基本计划到期及已缴保费×105%−已提取归原红利现金，保证现金价值)','N02-hash'),
('最终身故保障计算规则','max(保费基准×105%−已提取归原现金，保证现金＋归原面值＋终期面值)＋锁定户口款项−贷款与利息','N12-6'),
('退保总额计算规则','保证现金＋归原现金＋终期现金＋锁定户口款项−贷款与利息','N12-5'),
('红利推算经验因素','投资回报（含资产拖欠及投资开支）、索偿、保单开支、税项、续保率','N12-4'),
('归原红利提取对后续价值的影响','相应减少归原红利现金及面值，降低长期价值','N12-8'),
('超出归原余额的提取资金来源','从保证现金价值及终期红利现金价值扣除','N22-9'),
('超额提取的保单处理性质','名义金额减少并视为部分退保','N22-9'),
('部分退保后的计算基准调整','保证现金、未来红利及身故计算所用已缴保费根据减少后的名义金额调整','N22-9'),
('最低名义金额提取限制','若提取导致低于最低要求则不可提取；具体数值未披露','N22-10'),
('分拆与货币转换的最低金额要求','分拆后及货币转换后的新保单必须满足最低名义金额','N22-10'),
('行政最低金额终止条款','低于行政最低名义金额时视为完全退保并终止；与不可提取条款适用关系待复核','N22-warning-28'),
('征费在演示计算中的口径','不构成保费且不计入演示计算','N22-12'),
('提早终止或停缴风险','可能蒙受重大损失','N05-warning-26'),
('货币转换对保费与价值的影响','缴费期内转换调整未来保费；保单价值可能显著增加或减少','N05-warning-27'),
('港元收付及汇率决定权','可用港元收付；汇率由公司全权决定且可升可跌','N05-warning-30'),
('通胀风险披露','未来生活成本可能因通胀上升','N12-10'),
('保费总额整数调整披露','保费总额可能因整数调整与实际应缴保费略异；不据此解释所有加总差异','N05-ii')]
for name,value,nid in rules:
 n=N[nid];add(name,value,'原文明确的独立规则／参数：'+name+'。与金额字段分开，规则不表示已触发或已获客户确认。','条款、假设与风险',[ev(n['pdf_page'],n['original'],[nid])],'规则／参数',scope='限对应脚注适用表格／保障')
# Duplicate note coverage is attached as evidence, not extra fields.
equivalents={'N12-2':['N22-2','N05-i'],'N12-3':['N22-3'],'N12-4':['N22-4'],'N12-5':['N22-5'],'N12-6':['N22-6','N05-vii'],'N12-8':['N22-8'],'N12-10':['N22-11','N05-ix'],'N22-12':['N12-11'],'N02-hash':['N04-hash','N11-hash','N21-hash'],'N03-scenario':['N04-scenario']}
for f in fields:
 ids=[n for e in f['evidence'] for n in e['notes']]
 for nid in list(ids):
  for alt in equivalents.get(nid,[]):
   if alt in ids:continue
   # No-withdrawal assumption must not be attributed to withdrawal scenario.
   if nid=='N12-3' and f['field']=='基准情景提取假设':continue
   n=N[alt];f['evidence'].append(ev(n['pdf_page'],n['original'],[alt],'对照说明，适用情景以原文为准'));ids.append(alt)
for f in fields:
 f['pages']=sorted({e['pdf_page'] for e in f['evidence']})
 f['note_ids']=list(dict.fromkeys(n for e in f['evidence'] for n in e['notes']))
 f['note_status']='已保留关联脚注及适用范围' if f['note_ids'] else '该原文未标直接脚注；不强行关联'
excluded=[dict(id='X001',field='最低名义金额数值',value=None,reason='原件未披露具体金额；不计入有效字段',evidence=[ev(22,N['N22-10']['original'],['N22-10','N22-warning-28'])]),dict(id='X002',field='提取占计划总保费比例',value='7%',reason='3500/(10000×5)计算所得，非独立原文披露字段；不计数，非收益率',support_pages=[1,13])]
coverage=[]
for c in D['coverage']:
 p=c['pdf_page'];ids=[f['id'] for f in fields if p in f['pages']]
 coverage.append(dict(**c,field_ids=ids,field_count=len(ids),page_check='已检查该页文本、表格字段映射和脚注定位；逐字／逐格人工验收未完成'))
assert len(fields)>=66 and len({f['field'] for f in fields})==len(fields)
assert all(c['field_ids'] for c in coverage)
assert len(column_map)==sum(len(s['columns']) for s in D['schemas'].values())
assert sum(len(f.get('observations',[])) for f in fields)==D['checks']['numeric_cells']
report=dict(independent_fields=len(fields),categories=dict(collections.Counter(f['category'] for f in fields)),excluded_fields=len(excluded),pages=22,mapped_columns=len(column_map),mapped_values=4994,source_sha256=hashlib.sha256((E/'source.pdf').read_bytes()).hexdigest(),all_quotes_located=True,all_pages_mapped=True,duplicate_field_names=0,human_accepted=False,production_logic_changed=False,counting_policy='独立主体属性、保障属性、价值指标及业务规则各计一次；年度、年龄摘要、情景、列字母、重复脚注不增计；缺失数值及计算派生项不计。')
for filename,obj in [('field-dictionary.json',fields),('field-page-coverage.json',coverage),('column-field-map.json',column_map),('excluded-fields.json',excluded),('validation-receipt.json',report)]:
 (O/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2))
with (O/'字段字典.csv').open('w',encoding='utf-8-sig',newline='') as s:
 w=csv.writer(s);w.writerow(['字段ID','类别','字段名','定义','取值','单位','适用范围','PDF页','原文及页码','脚注','核对状态'])
 for f in fields:w.writerow([f['id'],f['category'],f['field'],f['definition'],f['value'],f['unit'],f['scope'],str(f['pages']),json.dumps(f['evidence'],ensure_ascii=False),'、'.join(f['note_ids']),f['status']])
D['dictionary']=fields;D['dictionary_report']=report;D['dictionary_excluded']=excluded;D['coverage']=coverage
(O/'complete-facts.json').write_text(json.dumps(D,ensure_ascii=False,indent=2));(O/'data.js').write_text('window.PDF_FACTS='+json.dumps(D,ensure_ascii=False)+';')
for n in ['index.html','view.css','view.js','完整数值字段.csv']:shutil.copy2(V/n,O/n)
shutil.copy2(__file__,O/'build_dictionary.py')
print(json.dumps(report,ensure_ascii=False,indent=2))
