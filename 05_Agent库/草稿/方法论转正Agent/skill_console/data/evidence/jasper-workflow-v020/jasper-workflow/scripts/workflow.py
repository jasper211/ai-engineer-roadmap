"""Local run ledger. No dynamic command evaluation, network, or service credentials."""
import argparse,datetime,hashlib,json,os,re,sqlite3,sys,tempfile,uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'references/routes.json').read_text(encoding='utf8'))
ROUTES=CFG['routes']
def require(ok,msg):
    if not ok: raise ValueError(msg)
def clean(s):
    require(s and s.strip() and '\n' not in s and len(s)<1500,'请填写简短、脱敏的单行记录')
    return s.strip()
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def checksum(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def pin(s):
    p=Path(s).expanduser().resolve()
    require(p.is_file() and p.stat().st_size>0,'证据须为非空文件')
    return {'path':str(p),'sha256':checksum(p)}
def guard(a):
    for f in a:
        require(pin(f['path'])==f,'输入或证据已变化。停用旧结论并另开版本。')
def normalize(text):
    return re.sub(r'\s+','',text.lower()).replace('ｏｂ','ob')
def route(text):
    text=normalize(text)
    hits={k:[w for w in v[1].lower().split(',') if w in text] for k,v in ROUTES.items()}
    # Review is a modifier. An independent review of a report is still an audit.
    insurance=hits['ob'] or re.search('保险|港险|保单|计划书|保費|保费|投保|保險',text)
    if not insurance:
        hits['audit']+=hits['fact_review']
        hits['fact_review']=[]
    if insurance and re.search('复核|核查|核对',text) and re.search('已提取|已抽取|字段表|抽取结果|提取结果',text):
        hits['fact_review'].append('已提取结果')
    if insurance and re.search('复核.{0,6}(已抽取|字段表|金额|脚注)|核查.{0,4}字段表',text):
        hits['fact_review'].append('复核已有数据')
    if insurance and re.search('只(抽取|提取)(金额|脚注|字段|表格)|仅(抽取|提取)(金额|脚注|字段|表格)',text) and not re.search('入库|补录|主卡|ob知识库',text):
        hits['ob']=[]
    if hits['ob'] and not hits['facts'] and re.search('客户方案系统|只做ocr|只读原文|只要文字',text):
        hits['facts'].append('限定用途')
    if re.search('做成|转成|生成|制作|输出|出',text) and re.search('录音|逐字稿|plaud|转写',text) and 'ppt' in text and not hits['report']:
        hits['deck'].append('录音转演示')
    if re.search('修复.{0,8}pptx',text):hits['deck'].append('修复演示稿')
    found={k:v for k,v in hits.items() if v}
    if len(found)==1:return next(iter(found)),found
    if not (set(found)&{'build','improve','learn','handoff'}):
        if hits['course'] or ('课件' in text and insurance):
            if not (hits['report'] or re.search('做成ppt|出ppt|生成ppt|制作ppt',text)):
                return 'course',found
        if insurance and not (hits['deck'] or hits['report'] or hits['research']):
            if hits['fact_review']:
                return 'fact_review',found
            if re.search('只(做|读|要|提取|抽取|识别)(原文|文字|文本|ocr)|客户方案系统|不(走|用)ob',text) and hits['facts']:
                return 'facts',found
            if hits['ob']: return 'ob',found
        if hits['research'] and macro_topic(text) and set(found)<={'research','report','audit'}:
            return 'research',found
        if hits['deck'] and hits['report'] and set(found)=={'deck','report'}:
            if re.search('报告.{0,5}(做成|制作|转成|生成|做|转)ppt',text):return 'deck',found
            if re.search('(ppt|deck).{0,10}(整理成|转成|出|写|生成).{0,6}报告',text):return 'report',found
    if set(found)=={'improve','deck'} and re.search('修复.{0,8}pptx',text):return 'deck',found
    return 'clarify',found

def macro_topic(text):
    return re.search('汇率|宏观|大行观点|全景研究|全景简报|rw第一层',text) and not re.search('单一产品|客户推荐|仅排版|换肤',text)

def profile(task,k,seq):
    t=normalize(task)
    choices={
      'ob':('ob-insurance-course','按 OB 规范整理手册和保单条款，先查重、核版本，再形成库外候选。'),
      'course':('ob-insurance-course','按指定的 01 或 02 审核课件并回查原件。'),
      'facts':('pdf','沿用所在项目的 PDF 读取方式，按算例抽取并核对，保留原件。'),
      'fact_review':('pdf','独立对照原页，事实抽取试用包仅供辅助复核。'),
      'deck':('presentations','常规演示制作，沿用宿主演示工具。'),
      'research':('native','给定材料优先，按授权选用资料采集工具。'),
      'report':('report-trial','按读者组织书面报告，先核对试用包版本。')}
    aux=[]
    if k=='research' and macro_topic(t):
        seq[seq.index('study')]='macro'
        return 'rw-macro-research','按 RW 第一层标准制作或审查全景研究。',aux
    if k=='deck' and re.search('录音|逐字稿|plaud|转写|修复.{0,8}pptx',t):
        seq[seq.index('slides')]='recording'
        return 'deck','录音提案需完整逐字稿。修复现成 PPTX 直接核原稿。',aux
    if k in ('ob','facts','fact_review') and re.search('扫描|复杂表|图片表|跨页表|识别困难|ocr|文字层缺失',t) and not re.search('禁用oxr|不用oxr|不上传|禁止外传|仅本地|只用本地',t):
        aux.append('oxr-document-parser')
    if k=='fact_review':aux.append('insurance-pdf-extract-trial')
    primary,reason=choices.get(k,('native','按首个有效步骤及可用入口选择。'))
    return primary,reason,aux

def skills(names,a):
    roots=[Path(x).expanduser().resolve() for x in a.root] if a.root else [
        Path(os.getenv('CODEX_HOME',str(Path.home()/'.codex')))/'skills',Path.home()/'.agents/skills']
    result={k:{'local':[],'records':[]} for k in sorted(names)}
    def add(k,p):
        if p.is_file():
            file=pin(p)
            if file not in result[k]['local']:result[k]['local'].append(file)
    for k in result:
        for r in roots:
            add(k,r/k/'SKILL.md');add(k,r/'.system'/k/'SKILL.md')
    if a.catalog:
        c=sqlite3.connect(Path(a.catalog).expanduser().resolve().as_uri()+'?mode=ro',uri=True)
        try:
            c.execute('PRAGMA query_only=ON')
            for i,s,b in c.execute('select id,status,body from skills order by id'):
                obj=json.loads(b)
                path=(obj.get('installation_result') or {}).get('installed_path') or obj.get('skill_path') or ''
                k='report-trial' if i.startswith('report-trial-v') else i if i in result else Path(path).name
                if i=='insurance-illustration-facts-candidate':k='insurance-pdf-extract-trial'
                if i=='oxr-document-parser-trial-20261210':k='oxr-document-parser'
                if k in result:result[k]['records'].append([i,s,obj.get('revision','')])
        finally:c.close()
    return result
def plan(a):
    task=clean(a.task)
    auto,hits=route(task)
    k=a.route or auto
    if k=='clarify':
        return {'status':'clarify','options':{k:ROUTES[k][0] for k in hits or ROUTES},'hits':hits,'next':'先从用户目标判断最终交付物，再用 --route 选定。仍有歧义时只问决定流程的问题。'}
    seq=list(ROUTES[k][2])
    primary,reason,aux=profile(task,k,seq)
    if a.implement:
        require(not re.search('只(看|做|出|给|读).{0,6}(方案|设计|分析)|不(要)?(改|实施)|禁止实施|只读',task),'范围仅允许方案或只读，移除 --implement')
        require(a.limit and a.limit!='本地试用，只生成独立审阅材料，不写原项目或对外操作','用 --limit 明确获准实施的隔离范围')
        require(k in ('build','improve'),'实施选项仅适用于新建和优化')
        seq.insert(-1,'implement')
    steps=[]
    for key in seq:
        title,brief,out,names=CFG['steps'][key]
        if key in ('extract','read_pdf') and 'oxr-document-parser' in aux:
            names+=' oxr-document-parser'
            brief+=' 只在原页难以识别且授权允许时辅助识别。未经授权不上传。'
        steps.append(dict(id=key,title=title,brief=brief,output=out,options=names.split()))
    caps=skills({n for st in steps for n in st['options']},a)
    rec=dict(primary=primary,reason=reason,optional=aux,entries={name:caps[name] for name in [primary,*aux] if name in caps},execution='仅推荐，需由宿主核实并调用。默认不写库、不上传。')
    return dict(recommendation=rec,task=task,route=k,why=hits.get(k,[]),selected='explicit' if a.route else 'suggestion',
        title=ROUTES[k][0],steps=steps,capabilities=caps,
        version=CFG['version'],policy=clean(a.limit),inputs=[pin(x) for x in a.input],status='active',pos=0)
def timestamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def digest(x):return hashlib.sha256(encode(x)).hexdigest()
def current(s):
    if s['pos']<len(s['steps']):return s['steps'][s['pos']]
    return {'id':'review','title':'本人审阅','brief':'待本人决定是否接受这次内部成果。','output':'用户明确答复','options':[]}
def brief(s):
    if s['status']=='clarify':return s
    step=current(s)
    return {**{k:s[k] for k in ('status','task','route','policy','title','version','why','selected','inputs')},
        'recommendation':s.get('recommendation'),'run':s.get('run'),'seq':len(s.get('events',[])),'plan':[x['id'] for x in s['steps']],
        'next':None if s['status'] in ('accepted','rejected') else step,
        'candidates':{x:s['capabilities'][x] for x in step['options']},
        'gate':s.get('gate'),'receipts':[e['step'] for e in s.get('events',[]) if e['action']=='record']}
def event(s,action,**kw):
    s['events'].append(dict(action=action,step=current(s)['id'],at=timestamp(),**kw))
def gate(s,scope):
    s['status']='waiting'
    s['gate']=dict(id=digest(s),step=current(s)['id'],scope=scope)
def files(s):
    return s['inputs']+[f for e in s['events'] for f in e.get('files',[])]
def save(path,s):
    data=encode(s)
    fd,tmp=tempfile.mkstemp(dir=path,prefix='.pending-')
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data);f.flush();os.fsync(f.fileno())
        # A single complete revision wins even if concurrent writers used the same seq.
        os.link(tmp,path/('%06d.json'%len(s['events'])))
    finally:os.unlink(tmp)
def read(path):
    prev=None
    for n,f in enumerate(sorted(path.glob('[0-9]'*6+'.json')),1):
        s=json.loads(f.read_text(encoding='utf8'))
        require(len(s['events'])==n==int(f.stem) and s['prior']==(digest(prev) if prev else None),'快照缺失或版本链不符')
        prev=s
    require(prev is not None,'未找到工作流记录')
    return prev
def handoff(s,warning=''):
    lines=['# '+s['title']+' · '+s['run'],'',s['task'],'','范围　'+s['policy'],
        '状态　'+s['status']+' · 序号 '+str(len(s['events']))+' · '+s['version'],'']
    if warning:lines+=['停止沿用　'+warning,'']
    for e in s['events']:
        lines+=['- '+e['at']+'　'+e['step']+' / '+e['action']+'　'+e.get('by','')+'　'+e.get('choice','')+'　'+e.get('note','')]
    lines+=['','## 证据索引']
    for f in files(s):lines+=['- '+Path(f['path']).name+'　'+f['sha256']]
    if s.get('gate') and not warning:lines+=['','待确认　'+s['gate']['scope']+'　'+s['gate']['id']]
    if s['status']=='active' and not warning:lines+=['','下一步　'+current(s)['brief']]
    return '\n'.join(lines+['','仅作内部交接。续接前复查原记录与实际权限。'])
def run(a):
    if a.cmd in ('plan','start'):
        s=plan(a)
        if a.cmd=='plan' or s['status']=='clarify':
            if s['status']=='active':s['status']='preview'
            return brief(s)
        path=a.run.resolve()
        path.mkdir(mode=0o700,parents=True,exist_ok=False)
        s.update(run=uuid.uuid4().hex,events=[],prior=None)
        event(s,'start',note=s['title'])
        save(path,s)
        return brief(s)
    path=a.run.resolve();s=read(path)
    if a.cmd=='handoff' and a.brief:
        ok=True
        try:guard(files(s))
        except (OSError,ValueError):ok=False
        lines=['# 交接摘要 · '+s['title'],'运行号　'+s['run'],'状态　'+s['status']+' · 序号 '+str(len(s['events'])),
               '已记录　'+' → '.join(e['step'] for e in s['events'] if e['action']=='record'),
               '证据项数　'+str(len(files(s)))]
        if not ok:lines.append('证据缺失或已变化，停止沿用。')
        elif s['status'] not in ('accepted','rejected'):
            lines.append('断点　'+current(s)['title']+'，'+{'waiting':'先核实人工决定','blocked':'先核实异常原因','active':'按已授权范围继续'}[s['status']])
        return '\n\n'.join(lines+['原话、路径、文件名、决策内容和备注已省略。返回私有目录核对版本、证据和授权。'])
    if a.cmd=='handoff':
        try:guard(files(s))
        except (OSError,ValueError) as ex:return handoff(s,str(ex))
        return handoff(s)
    guard(files(s))
    if a.cmd=='status':return brief(s)
    require(a.seq==len(s['events']),'记录已变化，先重新查看 status')
    s['prior']=digest(s);step=current(s)
    if a.cmd=='retry':
        require(s['status']=='blocked','只有阻塞状态可登记重新尝试')
        event(s,'retry',note=clean(a.reason))
        s['status']='active'
    elif a.cmd=='decide':
        g=s.get('gate')
        require(s['status']=='waiting' and g and g['id']==a.gate,'确认已失效或不属于当前对象')
        event(s,'decision',by=clean(a.by),note=clean(a.ref),choice=a.choice,gate=g)
        s.pop('gate')
        if a.choice=='reject':s['status']='rejected'
        elif step['id']=='review':s['status']='accepted'
        else:s['status']='active'
    else:
        require(s['status']=='active','当前不可推进，检查人工确认或终态')
        if a.cmd=='block':
            event(s,'block',note=clean(a.reason),files=[pin(a.file)])
            s['status']='blocked'
        elif a.cmd=='pause':
            event(s,'pause',note=clean(a.reason));gate(s,a.reason)
        elif a.cmd=='record':
            require(step['id']==a.step,'步骤不匹配，不得跳步')
            fs=[pin(x) for x in a.file]
            require(len({x['path'] for x in fs})==len(fs),'证据重复')
            require(not {x['path'] for x in fs}.intersection(f['path'] for f in files(s)),'请另存本步独立证据，不复用已有文件')
            if a.via not in ('native','manual'):
                require(a.via in step['options'],'此能力不在本步候选中')
                require(a.entry is not None,'提供实际使用的 SKILL.md')
                entry=pin(a.entry)
                require(entry in s['capabilities'][a.via]['local'],'入口不在冻结清单内或已变更')
                fs.append(entry)
            else:require(not a.entry,'原生或人工路线不登记外部 Skill')
            event(s,'record',by=a.via,files=fs,note=clean(a.note))
            s['pos']+=1
            if s['pos']==len(s['steps']):gate(s,'仅确认本次内部成果，不含发送、安装、部署和发布')
            elif current(s)['id']=='implement':gate(s,'仅确认在约定副本实施本次方案，不含生产切换')
    save(path,s)
    return brief(s)
def parser():
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='cmd',required=True)
    for k in ('plan','start','status','record','pause','decide','handoff','block','retry'):
        q=commands.add_parser(k)
        if k!='plan':q.add_argument('run',type=Path)
        if k in ('plan','start'):
            q.add_argument('task');q.add_argument('--input',action='append',default=[])
            q.add_argument('--limit',default='本地试用，只生成独立审阅材料，不写原项目或对外操作')
            q.add_argument('--route',choices=ROUTES);q.add_argument('--implement',action='store_true')
            q.add_argument('--catalog');q.add_argument('--root',action='append',default=[])
        if k in ('record','pause','decide','block','retry'):q.add_argument('--seq',required=True,type=int)
        if k=='handoff':q.add_argument('--brief',action='store_true')
        if k=='record':
            q.add_argument('--step',required=True);q.add_argument('--via',required=True);q.add_argument('--entry')
            q.add_argument('--file',action='append',required=True);q.add_argument('--note',required=True)
        if k=='block':q.add_argument('--file',required=True)
        if k in ('pause','block','retry'):q.add_argument('--reason',required=True)
        if k=='decide':
            q.add_argument('--gate',required=True);q.add_argument('--choice',choices=['approve','reject'],required=True)
            q.add_argument('--by',required=True);q.add_argument('--ref',required=True)
    return p
if __name__=='__main__':
    try:
        value=run(parser().parse_args())
        print(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2))
    except (OSError,ValueError,sqlite3.Error,KeyError,TypeError) as e:
        sys.exit('未推进。'+str(e))
