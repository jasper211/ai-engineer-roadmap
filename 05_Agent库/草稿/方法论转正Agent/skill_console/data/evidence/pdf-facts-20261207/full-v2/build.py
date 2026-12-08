from pathlib import Path
import re,json,csv,hashlib,shutil
import fitz,pdfplumber
B=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console')
E=B/'data/evidence/pdf-facts-20261207';O=E/'full-v2';O.mkdir(exist_ok=True)
def dump(n,v): (O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2))
def location(p):return dict(pdf_page=p,part=1 if p<=5 else 2 if p<=12 else 3,printed_page=p if p<=5 else p-5 if p<=12 else p-12)
def text(p):return (E/f'page-{p:02}-plumber.txt').read_text()
# Explicit printed column order; face values are never merged with cash values.
SC={
 'summary':('基本计划摘要',[2],['缴付保费总额','保证现金价值A','非保证归原红利现金B','非保证终期红利现金C','退保总额','保证身故金额D','非保证归原红利面值E','非保证终期红利面值F','身故分项合计G','身故保障总额']),
 'stress_cash':('悲观／乐观退保',[3],['缴付保费总额','保证现金价值A','悲观归原现金B','悲观终期现金C','悲观退保总额','乐观归原现金D','乐观终期现金E','乐观退保总额']),
 'stress_death':('悲观／乐观身故',[4],['缴付保费总额','保证现金价值A','保证身故金额B','悲观归原面值C','悲观终期面值D','悲观分项合计E','悲观身故总额','乐观归原面值F','乐观终期面值G','乐观分项合计H','乐观身故总额']),
 'base_cash':('不提取／退保',list(range(6,9)),['缴付保费总额','保证现金价值A','非保证归原红利现金B','非保证终期红利现金C','退保总额']),
 'base_death':('不提取／身故',list(range(9,12)),['缴付保费总额','保证现金价值A','保证身故金额B','非保证归原红利面值C','非保证终期红利面值D','身故分项合计E','身故保障总额']),
 'withdrawal':('提取／来源分项',list(range(13,16)),['保证提取A','非保证归原现金提取B','非保证终期现金提取C','提取总额']),
 'withdraw_cash':('提取后／退保',list(range(16,19)),['当年提取','累计提取A','保证现金价值B','非保证归原现金C','非保证终期现金D','退保总额E','累计提取加退保总额','提取后名义金额']),
 'withdraw_death':('提取后／身故',list(range(19,22)),['当年提取','累计提取','保证现金价值A','保证身故金额B','非保证归原面值C','非保证终期面值D','身故分项合计E','身故保障总额','提取后名义金额'])}
notes=[]
def note(p,label,raw,scope):
 nid=f'N{p:02}-{label}';notes.append(dict(id=nid,**location(p),label=label,original=raw,applies_to=scope,status='已逐条读取原文；业务适用及逐字视觉复核待人工'));return nid
# Full numbered notes, preserving all wrapped text.
for p,pat,end,scope in [(5,r'^\(([ivx]+)\) ', '7. 過往', ['summary','stress_cash','stress_death']),(12,r'^(\d+)\. ', '，', ['base_cash','base_death']),(22,r'^(\d+)\. ', '警告', ['withdrawal','withdraw_cash','withdraw_death'])]:
 lines=text(p).splitlines();current=None;buf=[]
 for line in lines:
  m=re.match(pat,line)
  if m:
   if current:note(p,current,'\n'.join(buf),scope)
   current=m[1];buf=[line]
  elif current:
   if line.startswith(end):note(p,current,'\n'.join(buf),scope);current=None;break
   buf.append(line)
 if current:note(p,current,'\n'.join(buf),scope)
# Symbol notes and inline table guidance.
for p in [1,2,4,8,11,15,18,21]:
 current=None;buf=[]
 for line in text(p).splitlines():
  m=re.match(r'^(\*\*|\*|~|#)(.*)',line)
  if m and len(line)>2:
   if current:note(p,current,'\n'.join(buf),[])
   current={'**':'double-star','*':'star','~':'tilde','#':'hash'}[m[1]];buf=[line]
  elif current:
   if line.startswith(('以上摘要','電話','版本','，','此乃')):
    note(p,current,'\n'.join(buf),[]);current=None
   else:buf.append(line)
 if current:note(p,current,'\n'.join(buf),[])
# Warnings and scenario introductions as explicit text facts.
for p in [3,4,5,22]:
 lines=text(p).splitlines()
 for j,line in enumerate(lines):
  if line.startswith('●'):
   buf=[line];k=j+1
   while k<len(lines) and not lines[k].startswith(('●','重要提示','聲明','，')):
    buf.append(lines[k]);k+=1
   note(p,'warning-'+str(j),'\n'.join(buf),['all' if p==5 else 'withdrawal'])
 if p in [3,4]:
  start=next(i for i,x in enumerate(lines) if x.startswith('下表旨'));end=next(i for i,x in enumerate(lines) if re.match(r'[45]\. 基本',x));note(p,'scenario','\n'.join(lines[start:end]),['stress_cash' if p==3 else 'stress_death'])
refs={k:[n['id'] for n in notes if k in n['applies_to']] for k in SC}
for k,extra in {'summary':['N02-hash'],'stress_death':['N04-hash'],'base_death':['N11-hash'],'withdraw_cash':['N18-star'],'withdraw_death':['N21-star','N21-hash']}.items():refs[k]+=extra
ids={n['id'] for n in notes};assert all(x in ids for rr in refs.values() for x in rr)
rows=[];ledger=[];unparsed=[]
fdoc=fitz.open(E/'source.pdf')
with pdfplumber.open(E/'source.pdf') as pdf:
 for p,page in enumerate(pdf.pages,1):
  key=next((k for k,v in SC.items() if p in v[1]),None)
  for li,line in enumerate(page.extract_text_lines(),1):
   raw=line['text'];rid=f'P{p:02}-L{li:03}';bounds=[line['x0'],line['top'],line['x1'],line['bottom']]
   item=dict(id=rid,**location(p),original=raw,bbox=bounds,type='正文/表头/页眉页脚',status='原文留存；尚未逐字视觉验收')
   m=re.fullmatch(r'(\d+)(歲?)\s+(?:(\d+)歲\s+)?([\d, ]+)',raw) if key else None
   if m:
    vals=[int(x.replace(',','')) for x in m[4].split()]
    if len(vals)!=len(SC[key][2]):unparsed.append(item)
    else:
     # Compare same geometric row from a second parser, ignoring commas/whitespace only.
     baselines={round(page.height-c['matrix'][5],2) for c in line['chars']}
     chars=[c for block in fdoc[p-1].get_text('rawdict')['blocks'] if 'lines' in block for l in block['lines'] for sp in l['spans'] for c in sp['chars'] if any(abs(c['origin'][1]-baseline)<0.5 for baseline in baselines)]
     other=''.join(c['c'] for c in sorted(chars,key=lambda c:c['origin'][0]))
     norm=lambda s:re.sub(r'[\s,]','',s)
     same=norm(raw)==norm(other)
     item['type']='表格数据'
     row=dict(id=rid,**location(p),table=key,table_name=SC[key][0],axis='年龄摘要' if m[2] else '保单年度',period=int(m[1]),insured_age=int(m[3]) if m[3] else None,values=dict(zip(SC[key][2],vals)),currency='USD',original=raw,bbox=bounds,notes=refs[key],parser_check='双解析器数值序列一致' if same else '双解析器差异待复核',secondary_original=other,visual_status='待逐行人工视觉复核',issues=[])
     # Arithmetic checks preserve the printed total.
     formulas={'summary':[(1,2,3,4),(1,6,7,8)],'stress_cash':[(1,2,3,4),(1,5,6,7)],'stress_death':[(1,3,4,5),(1,7,8,9)],'base_cash':[(1,2,3,4)],'base_death':[(1,3,4,5)],'withdrawal':[(0,1,2,3)],'withdraw_cash':[(2,3,4,5)],'withdraw_death':[(2,4,5,6)]}
     for a,b,c,t in formulas[key]:
      delta=vals[a]+vals[b]+vals[c]-vals[t]
      if delta:row['issues'].append(f'{SC[key][2][t]}分项加总差{delta:+d}美元；原值不改，原因待复核')
     maxs={'summary':[(5,8,9)],'stress_death':[(2,5,6),(2,9,10)],'base_death':[(2,5,6)],'withdraw_death':[(3,6,7)]}
     for a,b,t in maxs.get(key,[]):
      if max(vals[a],vals[b])!=vals[t]:row['issues'].append('身故较高者公式不符')
     if key=='withdraw_cash' and vals[1]+vals[5]!=vals[6]:row['issues'].append('累计提取+退保总额不符')
     if not same:row['issues'].append('双解析器数值序列不同')
     rows.append(row)
   ledger.append(item)
assert not unparsed,unparsed[:2]
for key in list(SC)[3:]:assert [r['period'] for r in rows if r['table']==key and r['axis']=='保单年度']==list(range(1,121)),key
# Keep page-1 fields and add every benefit attribute/metadata explicitly.
facts=json.loads((E/'selected-facts.json').read_text())
extra=[('保险公司','香港永明金融有限公司',1,'香港永明'),('公司注册地','百慕达',1,'香港永明'),('受保人性别','男',1,'性別:'),('受保人吸烟状况','非吸烟者',1,'吸煙狀況:'),('付款人保费豁免保费','免费',1,'付款人保費豁免保障~'),('付款人保费豁免保障期','5年',1,'付款人保費豁免保障~'),('付款人保费豁免索赔次数','一次',1,'~付款人'),('付款人跨保单豁免限额','USD200000',1,'豁免保障的產品'),('意外护理保障保费','免费',1,'500,000#'),('意外护理保障年龄','18至65岁',1,'至65歲'),('意外护理索赔次数','一次',1,'#意外'),('同一受保人跨保单终身限额','USD1250000',1,'單就同一受保人'),('国际紧急支援服务保费','免费',1,'國際緊急'),('版本','1.10',1,'版本'),('计划书编号','BB73ON00149450',1,'版本'),('首次建立及编印日期','2026-05-19',1,'首次建立'),('过往红利资料网址','www.sunlife.com.hk/dividendhistory_chi',5,'www.sunlife'),('签署状态','签署及日期栏空白；不据此证明已签署',5,'申請人姓名'),('演示IRR上限','6.50%（非保证收益）',22,'6.50%'),('最低名义金额数值','本计划书未给出具体行政最低数值',22,'10. 保單')]
for name,val,p,needle in extra:
 quote='\n'.join(l for l in text(p).splitlines() if needle in l)
 assert quote
 facts.append(dict(field=name,value=val,**location(p),original=quote,status='原文字段已读取；待人工逐字／业务复核'))
for i,f in enumerate(facts):
 f['id']=f'F{i+1:03}';f['notes']=[n['id'] for n in notes if n['pdf_page']==f['pdf_page']]
# Attach explicit scopes for symbolic footnotes and cross references.
for n in notes:
 if not n['applies_to']:n['applies_to']=[k for k,v in refs.items() if n['id'] in v] or ['第1页保障摘要相关符号字段']
 n['linked_rows']=[r['id'] for r in rows if n['id'] in r['notes']]
coverage=[]
for p in range(1,23):
 rr=[r for r in rows if r['pdf_page']==p];ll=[x for x in ledger if x['pdf_page']==p]
 coverage.append(dict(**location(p),text_lines=len(ll),table_rows=len(rr),numeric_cells=sum(len(r['values']) for r in rr),notes=sum(n['pdf_page']==p for n in notes),row_ids=[r['id'] for r in rr],visual_status='页面结构已视觉核对；未逐单元格人工验收'))
manifest=json.loads((E/'source-manifest.json').read_text());assert hashlib.sha256(Path(manifest['source']).read_bytes()).hexdigest()==manifest['sha256']
checks=dict(pages=22,table_groups=len(SC),physical_table_pages=18,rows=len(rows),annual_rows=sum(r['axis']=='保单年度' and r['table'] in list(SC)[3:] for r in rows),summary_rows=sum(r['axis']=='年龄摘要' for r in rows),numeric_cells=sum(len(r['values']) for r in rows),facts=len(facts),notes=len(notes),source_lines=len(ledger),parser_matched=sum(r['parser_check']=='双解析器数值序列一致' for r in rows),review_rows=sum(bool(r['issues']) for r in rows),source_sha256=manifest['sha256'],source_unchanged=True,unparsed_numeric_rows=0,human_accepted=False)
data=dict(checks=checks,schemas={k:{'title':v[0],'pages':v[1],'columns':v[2]} for k,v in SC.items()},facts=facts,rows=rows,notes=notes,ledger=ledger,coverage=coverage)
dump('complete-facts.json',data);dump('review-queue.json',[r for r in rows if r['issues']]);dump('coverage.json',coverage)
with (O/'完整数值字段.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['记录ID','PDF页序','部份','印刷页码','情景','时间轴类型','时间轴值','受保人年龄','字段','值','货币','原文','脚注ID','程序核对','视觉核对','差异'])
 for r in rows:
  for k,v in r['values'].items():w.writerow([r['id'],r['pdf_page'],r['part'],r['printed_page'],r['table_name'],r['axis'],r['period'],r['insured_age'],k,v,'USD',r['original'],';'.join(r['notes']),r['parser_check'],r['visual_status'],';'.join(r['issues'])])
(O/'data.js').write_text('window.PDF_FACTS='+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+';')
shutil.copy2('/tmp/full_pdf.py',O/'build.py')
print(json.dumps(checks,ensure_ascii=False))
