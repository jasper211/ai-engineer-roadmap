from pathlib import Path
import pymupdf as fitz,pdfplumber,json,re,hashlib,shutil,csv,datetime
B=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console')
O=B/'data/evidence/pdf-iii-20261208';O.mkdir(exist_ok=True)
S=Path('/Users/a112233/Downloads/官方产品资料')
specs=[('terms','永明_万年青星河尊享III_保单条款(5年缴-繁体版)_20261110.pdf'),('brochure','永明_万年青星河尊享III_产品小册子_20261127.pdf')]
D={'documents':[],'fields':[],'notes':[],'clauses':[],'blocks':[],'tables':[],'review':[],'mappings':[]}
def norm(s):return re.sub(r'\s+','',s)
for key,name in specs:
 out=O/key;out.mkdir(exist_ok=True);(out/'pages').mkdir(exist_ok=True)
 shutil.copy2(S/name,out/'source.pdf');doc=fitz.open(out/'source.pdf');pages=[]
 for i,p in enumerate(doc):
  raw=p.get_text('blocks',sort=True);blocks=[]
  for j,b in enumerate(raw):
   if b[6]!=0:continue
   t=b[4].strip();bid=f'{key}-P{i+1:02}-B{j+1:03}'
   block={'id':bid,'document':key,'page':i+1,'bbox':list(b[:4]),'text':t};blocks.append(block);D['blocks'].append(block)
  footer=[b['text'] for b in blocks if b['bbox'][1]>p.rect.height*.91]
  printed=re.findall(r'第\s*(\d+)\s*頁', '\n'.join(footer)) if key=='terms' else [s for s in footer if re.fullmatch(r'\d+',s)]
  p.get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(out/f'pages/{i+1:02}.png')
  text=p.get_text(sort=True);(out/'pages'/f'{i+1:02}.txt').write_text(text)
  pages.append({'page':i+1,'printed_pages':printed,'chars':len(text),'block_ids':[b['id'] for b in blocks],'image':f'{key}/pages/{i+1:02}.png','text':text,'visual_status':'版式缩略图检查；未逐字目检'})
  # Whole note paragraphs, including continuations; never link every note to every fact.
  if key=='brochure':
   in_notes=False;note=None
   for b in blocks:
    if b['text']=='注：':in_notes=True;continue
    if not in_notes:continue
    if b['text'] in printed:continue
    m=re.match(r'^(\d{1,2})\s+(.+)',b['text'],re.S)
    if m:
     note={'id':'N'+m[1].zfill(2),'number':int(m[1]),'document':key,'page':i+1,'text':b['text'],'block_ids':[b['id']],'status':'原文保留；关联待逐项复核'};D['notes'].append(note)
    elif note:note['text']+='\n'+b['text'];note['block_ids'].append(b['id'])
  if key=='terms' and i>0:
   # Numbered provision segments; retained with namespace and page continuation.
   part='I' if i<16 else 'II'
   current=None
   for b in blocks:
    if b['bbox'][1]<35 or b['bbox'][1]>p.rect.height*.93:continue
    for line in b['text'].splitlines():
     m=re.match(r'^\s*(\d+(?:\.\d+)+)\s+(.+)',line)
     if m:
      current={'id':f'T-{part}-{m[1]}-P{i+1}','document':key,'part':part,'number':m[1],'page':i+1,'text':line,'block_ids':[b['id']],'status':'机器分段；边界与跨页续文待复核'};D['clauses'].append(current)
     elif current:
      current['text']+='\n'+line
      if b['id'] not in current['block_ids']:current['block_ids'].append(b['id'])
 with pdfplumber.open(out/'source.pdf') as pdf:
  for i,p in enumerate(pdf.pages):
   for j,t in enumerate(p.find_tables()):
    D['tables'].append({'id':f'{key}-P{i+1}-T{j+1}','document':key,'page':i+1,'bbox':list(t.bbox),'rows':t.extract(),'status':'自动表格候选；合并单元格及行列关系待复核'})
 D['documents'].append({'id':key,'filename':name,'sha256':hashlib.sha256((out/'source.pdf').read_bytes()).hexdigest(),'pages':pages,'page_count':len(doc),'source':f'{key}/source.pdf','generation':'III','date_policy':'文件名日期仅作来源元数据；正文版本单列'})
# A field may preserve multiple blocks; key is a semantic dimension, never a raw block count.
def field(doc,page,title,needle,value=None,notes=(),status='文本定位通过；语义及适用条件待复核',scope='全文条件适用'):
 bs=[b for b in D['blocks'] if b['document']==doc and b['page']==page and norm(needle) in norm(b['text'])]
 if not bs:raise ValueError((doc,page,title,needle))
 f={'id':('T' if doc=='terms' else 'B')+f'{sum(x["document"]==doc for x in D["fields"])+1:03}','document':doc,'page':page,'field':title,'value':value if value is not None else bs[0]['text'],'quote':'\n'.join(b['text'] for b in bs),'evidence_ids':[b['id'] for b in bs],'notes':['N'+str(n).zfill(2) for n in notes],'note_relation':'明确列出的语义关联；不是全部页脚的默认关联','status':status,'scope':scope,'references':re.findall(r'第[一二]部分第[\d .及、]+條|第\d+(?:\.\d+)*條', '\n'.join(b['text'] for b in bs))}
 D['fields'].append(f);return f
# Full top-level contract dictionary from actual table of contents (40 sections), source page ranges retained.
terms=D['documents'][0];toc=terms['pages'][0]['text'];part='I';entries=[]
for line in toc.splitlines():
 if '第二部分' in line:part='II'
 m=re.match(r'^\s*(\d+)\.\s*(.*?)\.{3,}\s*(\d+)\s*$',line)
 if m:entries.append((part,m.group(1),m.group(2).strip(),int(m.group(3))))
for k,(part,n,title,start) in enumerate(entries):
 end=entries[k+1][3] if k+1<len(entries) else 27
 if k+1<len(entries) and entries[k+1][0]!=part:end=16
 ps=list(range(start,end+1));ids=[b['id'] for b in D['blocks'] if b['document']=='terms' and b['page'] in ps]
 D['fields'].append({'id':f'S-{part}-{n}','document':'terms','page':start,'pages':ps,'field':title,'value':'章节级完整原文索引；并非已完成的原子字段','quote':f'目录：{n}. {title}，第{start}頁','evidence_ids':ids,'notes':[],'status':'目录定位通过；章节边界及原子拆分待复核','scope':'含同页相邻条款，按条款号阅读','references':[],'level':'section'})
# Clause-specific semantic fields preserve complete paragraph quote.
for page,title,needle in [(2,'日常生活活动定义','「日常生活活動」'),(2,'指定受保人定义','「指定受保人」'),(3,'名义金额定义','「名義金額」'),(3,'最高豁免限额','「最高豁免限額」'),(3,'不能独立生活定义','「不能獨立生活」'),(4,'保费缴付期的依据','「保費繳付期」'),(5,'合约组成','2.1'),(6,'自杀期间与处理','5.1'),(10,'价值锁定申请及限制','18.1'),(10,'价值锁定利率属性','18.3'),(11,'尊尚入息申请及门槛','19.1'),(11,'尊尚入息批注内容','19.5'),(12,'自动终止条件','本保單於下述情況'),(12,'保费宽限期','25.1.3'),(13,'保费假期申请','25.2.1'),(13,'保费假期次数和年期','25.2.3'),(13,'现金提取行政限制','26.1.1'),(13,'提取延期权','26.1.2'),(13,'提取后零退保价值','26.1.4'),(13,'贷款利息','27.1.3'),(17,'身故保障适用选项','1.2'),(17,'身故保障公式引导','1.3'),(17,'身故支付默认选项','除非另行通知'),(23,'不受保项目','7.1'),(25,'部分支付后最低名义金额','8.2.2'),(26,'银禧奖赏前提','9.1'),(26,'银禧奖赏次数','9.2'),(27,'学术成就奖赏前提','10.1'),(27,'学术成就跨保单次数','10.3')]:field('terms',page,title,needle)
# All definitions become individual dictionary dimensions (not duplicate source paragraphs).
for b in D['blocks']:
 if b['document']=='terms' and 2<=b['page']<=5:
  m=re.match(r'^「([^」]+)」',b['text'])
  if m and not any(f['document']=='terms' and f['evidence_ids']==[b['id']] for f in D['fields']):field('terms',b['page'],'释义：'+m[1],b['text'])
# Brochure full topic dictionary: semantic grouping per content page; raw blocks retained separately.
features={5:'长期储蓄与红利',6:'价值锁定',7:'货币转换',8:'海外提取与保单分拆',9:'学术成就',11:'尊尚入息',12:'入息与海外转账',13:'银禧奖赏',14:'丧失行为能力定义',15:'失行为能力两类安排',16:'无行为能力金额与限制',17:'意外护理',18:'保费纾困',19:'豁免限制与等待期',21:'更改保障范围与受保人',22:'后补主权人与暂托人',23:'身故支付方式',24:'延续与丰裕延续奖赏',25:'延续保费豁免',26:'灵活支付与保证终身年金',27:'主要产品资料',28:'红利理念',29:'投资策略',30:'主要风险',31:'不受保与冷静期',34:'版本与条款优先声明'}
for page,title in features.items():
 bs=[b for b in D['blocks'] if b['document']=='brochure' and b['page']==page]
 D['fields'].append({'id':f'BS-{page:02}','document':'brochure','page':page,'field':title,'value':'主题级完整原文索引；细分字段见下','quote':'\n'.join(b['text'] for b in bs),'evidence_ids':[b['id'] for b in bs],'notes':[n['id'] for n in D['notes'] if n['page']==page],'note_relation':'同页背景关联，不能认定每条脚注适用于每个事实','status':'全文归档；原子拆分及条件关联待复核','scope':'手册介绍，不能代替合同与行政文件','references':[],'level':'section'})
for page,title,needle,ns in [(6,'锁定比例','10%至50%',[]),(6,'锁定开始时点','从第五个',[4]),(6,'年度锁定上限','每个保单年度',[4]),(6,'锁定不可撤回','不可撤回',[]),(9,'学术成就适用条件','为鼓励',[8,9]),(11,'入息开始时点','由第10个',[11,12]),(11,'每月入息确定方式','收取由我们',[13]),(13,'银禧年龄与年期','年满80',[14]),(13,'银禧只给一次','每份基本计划',[]),(17,'意外护理个人比例','若保单为个人人寿',[30,31,32]),(17,'意外护理联合比例','若保单为联合人寿',[30,31,32]),(17,'意外护理限额','最高终身限额',[32]),(17,'意外护理等待期','不设等候期',[]),(18,'保费纾困缴期适用','此等选项',[]),(18,'保费假期开始与条件','在第二个',[33]),(18,'保费假期累计期限','此选项最多',[]),(18,'保费豁免对象','若受保人',[34]),(18,'付款人豁免对象','若保单主权人',[35]),(26,'终身年金行政安排','47 灵活',[47]),(27,'缴费年期','保费缴付期',[]),(27,'最低年缴保费两列','最低年缴保费',[]),(27,'投保年龄两列','投保年龄',[]),(27,'货币','保单货币',[]),(27,'保费缴付模式','保费缴付模式',[]),(27,'保费结构','保费结构',[]),(31,'冷静期条件','21个历日',[]),(34,'冲突时条款优先','如果此小册子',[]),(34,'正文编印版本','2026年12月编印',[])]:field('brochure',page,title,needle,notes=ns)
# Complete notes are searchable as notes, not inflated into a count of business fields.
D['review']=[
 {'id':'R01','topic':'版本与适用范围','detail':'手册文件名20261127，正文PDF34写2026年12月编印；条款页脚1-01-0391/1126。手册同时列2/5年缴，条款样本按用户提供的5年缴文件处理。生效版本及个案适用仍需正式保单摘要/批注。','pages':{'brochure':[27,34],'terms':[1,4]},'action':'保留两类日期；不要把2年缴列或II代数据用于5年缴III代。'},
 {'id':'R02','topic':'手册双页与复杂阅读顺序','detail':'PDF2/3为跨页展开，后续PDF页序和印刷页码不一致；图表的纯文本排序会混列。','pages':{'brochure':[2,3,9,13,26,27]},'action':'使用页图与坐标；表格关系人工复核，禁止凭纯文本顺序赋值。'},
 {'id':'R03','topic':'行政安排的详细规则缺失','detail':'手册脚注11、47指向单张、指定表格及行政规则；条款I-19.5亦指向批注和届时费率。','pages':{'brochure':[11,26],'terms':[11]},'action':'补相关单张、表格、批注和费率；不能据“保证”一词推算终身年金金额。'},
 {'id':'R04','topic':'最低金额与贷款百分比','detail':'条款使用当时行政规则，当前两份文件不能给出所有操作门槛。最低年缴保费不等于操作后的最低名义金额。','pages':{'terms':[10,11,13,25],'brochure':[27]},'action':'保留未知值；不自动判定提取/锁定/分拆可行性。'},
 {'id':'R05','topic':'跨页条款及脚注关联','detail':'自动条款分段保留页内证据，但跨页续文、层级继承和跨页脚注引用不能只凭编号自动判定。','pages':{'terms':[17,18,23,24,25],'brochure':[9,14,15,16,17]},'action':'候选关系明确标待复核；每项业务使用前回看完整条款及引用定义。'},
 {'id':'R06','topic':'保证/非保证及示例','detail':'保证现金价值、归原红利面值/现金价值、终期红利、锁定利率和行政年金安排须分开。','pages':{'terms':[6,7,10,17],'brochure':[5,26,27,28]},'action':'不把宣传数值或未取得批注的安排当作已承诺收益。'}]
D['mappings']=[{'topic':topic,'brochure_pages':bp,'terms_pages':tp,'assessment':a,'status':'主题对应已定位；不代表逐条一致性验收'} for topic,bp,tp,a in [
 ('价值锁定',[6],[10],'共同出现第5周年、10%–50%及年度50%上限；需连同批准及最低金额条件使用。'),('尊尚入息',[11,12],[11],'共同出现第10周年；手册脚注11和条款批注机制须一并保留。'),('保费假期',[18,19],[13],'第2周年后申请、最多累计2年；手册仅适用于5年缴。'),('身故保障',[23,24,26,27],[17,18,19],'须区分延续、灵活及一次过；公式不能默认适用于延续选项。'),('银禧奖赏',[13],[26],'同名义金额分档及1,688/3,688/6,688美元档；年龄、10年时点及证明条件同时适用。'),('学术成就',[9],[27],'金额表、180日索赔期限及不同类别/跨保单次数应联合核查。'),('意外护理',[17],[22,23],'个人/联合比例、年龄、终身限额和六个月索赔通知要求须合并阅读。'),('无行为能力',[14,15,16],[23,24,25],'百分比、领款人顺位、365日期限及100%导致终止不能省略。'),('条款优先',[31,34],[5],'手册明确仅供参考及冲突以保单文件为准；本样本不含个案保单摘要。')]]
D['summary']={'documents':2,'pdf_pages':61,'fields_total':len(D['fields']),'section_indexes':sum(f.get('level')=='section' for f in D['fields']),'semantic_fields':sum(f.get('level')!='section' for f in D['fields']),'blocks':len(D['blocks']),'clause_segments':len(D['clauses']),'notes':len(D['notes']),'table_candidates':len(D['tables']),'status':'扩展试用完成首轮抽取；全量语义/脚注/表格验收待复核','installed':False,'project_logic_changed':False,'generation_II_reused':False,'raw_text_complete':'61页文本层与块坐标已归档；不代表图形语义已完整抽取'}
(O/'data.json').write_text(json.dumps(D,ensure_ascii=False,indent=2));(O/'data.js').write_text('window.DATA='+json.dumps(D,ensure_ascii=False)+';')
for name,records in [('fields',D['fields']),('notes',D['notes']),('clauses',D['clauses']),('tables',D['tables'])]:
 (O/f'{name}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
 with (O/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
  keys=sorted(set(k for r in records for k in r));w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
  for r in records:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
print(json.dumps(D['summary'],ensure_ascii=False));print('notes', [n['number'] for n in D['notes']]);shutil.copy2(__file__,O/'build.py')
