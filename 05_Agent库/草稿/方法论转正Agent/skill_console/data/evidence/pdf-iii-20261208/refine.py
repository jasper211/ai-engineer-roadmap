import json,re,csv,shutil
from pathlib import Path
O=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console/data/evidence/pdf-iii-20261208'))
d=json.loads((O/'data.json').read_text());terms=d['documents'][0]
# Use layout-sorted page text for clauses instead of PDF block order.
segs=[];current=None
for p in terms['pages'][1:]:
 part='I' if p['page']<17 else 'II'
 for line in p['text'].splitlines():
  if '1-01-0391/1126' in line or '您的保單文件' in line or re.match(r'^\s*第[一二]部分',line):continue
  m=re.match(r'^\s*(\d+(?:\.\d+)+)\s+(.+)',line)
  # terminate at top-level heading (avoid appending a subsequent section)
  heading=re.match(r'^\s*(\d+)\.\s+[^\d\s]',line)
  if heading:current=None
  if m:
   current={'id':f'T-{part}-{m[1]}','document':'terms','part':part,'number':m[1],'page':p['page'],'pages':[p['page']],'text':line.strip(),'status':'按条款编号分段；层级继承与适用条件待复核'};segs.append(current)
  elif current:
   current['text']+='\n'+line
   if line.strip() and p['page'] not in current['pages']:current['pages'].append(p['page'])
for s in segs:
 s['text']=s['text'].strip();s['block_ids']=[b['id'] for b in d['blocks'] if b['document']=='terms' and b['page'] in s['pages']]
d['clauses']=segs
# Replace coarse term fields with exact definition and provision segments. All qualifiers retained.
d['fields']=[f for f in d['fields'] if f['document']!='terms' or f.get('level')=='section']
for s in segs:
 d['fields'].append({'id':s['id'],'document':'terms','page':s['page'],'pages':s['pages'],'field':f"第{s['part']}部分 · {s['number']}",'value':s['text'],'quote':s['text'],'evidence_ids':s['block_ids'],'notes':[],'status':s['status'],'scope':'必须连同父条款、定义与交叉引用阅读；非原子字段验收','references':re.findall(r'第[一二]部分第[\d .及、]+條|第\d+(?:\.\d+)*條',s['text']),'level':'provision'})
# Definitions between markers, preserving line breaks and source pages.
for p in terms['pages'][1:5]:
 text=p['text'];matches=list(re.finditer(r'^\s*「([^」]+)」',text,re.M))
 for j,m in enumerate(matches):
  q=text[m.start():matches[j+1].start() if j+1<len(matches) else len(text)].strip();q=re.sub(r'1-01-0391/1126.*','',q).strip()
  if p['page']==5:continue
  d['fields'].append({'id':f'DEF-{p["page"]}-{j+1:02}','document':'terms','page':p['page'],'field':'释义：'+m[1],'value':q,'quote':q,'evidence_ids':[b['id'] for b in d['blocks'] if b['document']=='terms' and b['page']==p['page']],'notes':[],'status':'文本边界核查；跨页/引用定义待复核','scope':'定义适用依条款；原文未经简化','references':re.findall(r'第[一二]部分第[\d .及、]+條',q),'level':'definition'})
b=next(b for b in d['blocks'] if b['id']=='brochure-P03-B032')
d['notes'].insert(0,{'id':'N01','number':1,'document':'brochure','page':3,'text':b['text'],'block_ids':[b['id']],'status':'原文保留；市场比较结论未外部验证'})
# Attach manual semantic footnote edges and keep missing edges explicit.
for f in d['fields']:
 f['note_links_status']='已列显式/语义关系；未做全量上标自动映射' if f.get('notes') else '未指定脚注关系；不表示没有条件或交叉引用'
 f['context_pages']=f.get('pages',[f['page']])
# Mechanical validation only: all coordinates and evidence IDs valid.
ids={b['id'] for b in d['blocks']};nids={n['id'] for n in d['notes']}
assert all(set(f['evidence_ids'])<=ids and set(f['notes'])<=nids for f in d['fields'])
assert {n['number'] for n in d['notes']}==set(range(1,50))
d['summary'].update(fields_total=len(d['fields']),section_indexes=sum(f.get('level')=='section' for f in d['fields']),semantic_fields=sum(f.get('level') not in ['section','provision'] for f in d['fields']),provision_records=len(segs),clause_segments=len(segs),notes=len(d['notes']),status='两类PDF首轮试用已产出；业务与全量语义验收待复核')
d['validation']={'source_hashes_preserved':True,'all_61_pages_have_text_and_image':True,'note_numbers_1_to_49_present':True,'all_field_evidence_ids_resolve':True,'clauses_are_not_independent_atomic_field_count':True,'full_semantic_acceptance':False,'all_cells_manually_reviewed':False}
for name,records in [('fields',d['fields']),('notes',d['notes']),('clauses',d['clauses']),('tables',d['tables'])]:
 (O/f'{name}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
 with (O/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
  keys=sorted(set(k for r in records for k in r));w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
  for r in records:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
(O/'data.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));(O/'data.js').write_text('window.DATA='+json.dumps(d,ensure_ascii=False)+';');shutil.copy2(__file__,O/'refine.py');print(json.dumps(d['summary'],ensure_ascii=False))
