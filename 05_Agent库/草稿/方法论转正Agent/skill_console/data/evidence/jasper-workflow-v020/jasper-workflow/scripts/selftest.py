"""Offline workflow contract checks using generated data. Never uses a real skill or approval."""
import sys,tempfile,json,subprocess,sqlite3
from pathlib import Path
script=Path(__file__).with_name('workflow.py')
def invoke(*args,fail=False):
    p=subprocess.run([sys.executable,str(script),*map(str,args)],capture_output=True,text=True,encoding='utf8')
    if fail:
        assert p.returncode and '未推进' in p.stderr, p.stderr or p.stdout
        return
    assert p.returncode==0,p.stderr
    return p.stdout if args[0]=='handoff' else json.loads(p.stdout)
checks=[]
def good(msg):checks.append(msg);print('PASS',msg)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    skills=root/'fixtures'
    skills.mkdir()
    def file(k,data='模拟材料'):
        x=root/k;x.write_text(data,encoding='utf8');return x
    for name,s in [('improve','调整现有工作台交互'),('build','启动项目'),('research','调研市场'),('facts','抽取条款'),('report','会议转写编制简报'),('deck','制作PPT'),('audit','独立验证'),('learn','复盘工程经验'),('handoff','新开窗口')]:
        assert invoke('plan',s,'--root',skills)['route']==name
        good('流程识别 '+name)
    assert invoke('start',root/'skip','帮忙','--root',skills)['status']=='clarify' and not (root/'skip').exists()
    good('无匹配不建单')
    assert invoke('plan','评估报告','--root',skills)['status']=='clarify'
    good('交付物冲突提示')
    assert invoke('plan','评估报告','--root',skills,'--route','audit')['route']=='audit'
    good('显式指定优先')
    source=file('source.txt')
    fake=skills/'grilling';fake.mkdir();entry=file('fixtures/grilling/SKILL.md','fake')
    db=root/'library.sqlite3'
    c=sqlite3.connect(db)
    c.execute('create table skills(id,status,body)')
    c.execute("insert into skills values('grill-me','备选','{}')");c.commit();c.close()
    before=db.read_bytes()
    def new(r,*args):
        return invoke('start',r,'优化界面','--input',source,'--root',skills,'--catalog',db,*args)
    r=root/'run'
    a=new(r);assert a['candidates']['grill-me']=={'records':[['grill-me','备选','']],'local':[]} and db.read_bytes()==before
    good('只读目录与备选隔离')
    invoke('start',r,'评估','--root',skills,fail=True);good('旧运行不覆盖')
    def rec(r,n,step,via='native',f=None,bad=False):
        return invoke('record',r,'--seq',n,'--step',step,'--via',via,'--file',f or file(r.name+str(n)+'.txt',step),'--note','测试',*(['--entry',entry] if via!='native' else []),fail=bad)
    rec(r,1,'check',bad=True);good('阻断越步')
    rec(r,1,'scope','grill-me',bad=True);good('阻断不匹配的入口')
    rec(r,1,'scope',f=source,bad=True);good('禁止以输入充当证据')
    invoke('record',r,'--seq',1,'--step','scope','--via','native','--file',root/'absent','--note','测试',fail=True)
    good('证据缺失不推进')
    file('fixtures/grilling/SKILL.md','new')
    rec(r,1,'scope','grilling',bad=True);good('替换技能文件后禁用旧入口')
    file('fixtures/grilling/SKILL.md','fake')
    rec(r,1,'scope','grilling');good('匹配入口可登记模拟回执')
    rec(r,1,'scope',bad=True);good('旧序号不推进')
    b=invoke('pause',r,'--seq',2,'--reason','模拟授权')
    rec(r,3,'inspect',bad=True);good('待确认时锁定后续步骤')
    def decide(r,n,key,choice='approve',bad=False):
        return invoke('decide',r,'--seq',n,'--gate',key,'--choice',choice,'--by','测试角色','--ref','合成决定，不是用户批准',fail=bad)
    decide(r,3,'wrong',bad=True);good('错误决定对象无效')
    assert decide(r,3,b['gate']['id'])['next']['id']=='inspect'
    good('确认后停在原步骤')
    decide(r,4,b['gate']['id'],bad=True);good('决定不可重放')
    f=file('failure','failure')
    assert invoke('block',r,'--seq',4,'--reason','故障样例','--file',f)['status']=='blocked'
    rec(r,5,'inspect',bad=True);good('故障阻断')
    assert invoke('retry',r,'--seq',5,'--reason','模拟核准')['next']['id']=='inspect'
    good('重新尝试保留断点')
    rec(r,6,'inspect');rec(r,7,'design')
    b=rec(r,8,'check');assert b['status']=='waiting' and b['gate']['step']=='review'
    good('技术完成后等待人工审阅')
    assert 'failure' in invoke('handoff',r);good('交接保留故障记录')
    note=invoke('handoff',r,'--brief')
    assert 'failure' not in note and '优化界面' not in note and '模拟授权' not in note and b['gate']['id'] not in note and 'waiting' in note
    good('精简交接不输出原话、文件名、备注或确认码')
    file('source.txt','changed')
    decide(r,9,b['gate']['id'],bad=True)
    assert '停止沿用' in invoke('handoff',r)
    good('来源变化阻断旧决定')
    file('source.txt')
    file('run8.txt','modified')
    decide(r,9,b['gate']['id'],bad=True);good('产物变化阻断旧决定')
    file('run8.txt','check')
    assert decide(r,9,b['gate']['id'])['status']=='accepted';good('内部确认终态')
    invoke('pause',r,'--seq',10,'--reason','重开',fail=True);good('终态不可重开')
    r=root/'implementation'
    new(r,'--limit','仅隔离副本','--implement')
    rec(r,1,'scope');rec(r,2,'inspect');b=rec(r,3,'design')
    assert b['gate']['step']=='implement';good('副本实施前等待确认')
    assert decide(r,4,b['gate']['id'],'reject')['status']=='rejected'
    rec(r,5,'implement',bad=True);good('拒绝后不推进')
    invoke('plan','只读优化界面','--root',skills,'--implement','--limit','只读',fail=True)
    good('只读任务不加实施')
    (r/'000002.json').write_text('{}')
    invoke('status',r,fail=True);good('版本链缺损停止')
print('合计',len(checks),'项。只验证脚本行为，未运行外部模型。')
