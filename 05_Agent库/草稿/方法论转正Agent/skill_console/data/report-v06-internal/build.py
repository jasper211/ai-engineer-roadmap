import json
from pathlib import Path
def init(title,source,real=False):
 global d
 d=dict(mode='internal_sync',origin='document' if real else 'simulation',title=title,date='样本 2026.12.24' if real else '模拟专刊',audience='仅限内部管理层传阅',scope='据原报告节选 · 未核原声' if real else '教学案例 · 数据虚构',facts=[],actions=[],pages=[],sources=[dict(id=k,locator=v[0],anchor=v[1],disposition='include') for k,v in source.items()])
def f(id,name,v,unit='',status=None,**kw):
 d['facts'].append(dict(id=id,name=name,label=name,source=s,value=v,status=status or ('模拟' if d['origin']=='simulation' else '转述'),basis=name,**({'unit':unit} if type(v)!=str else {'kind':unit or 'term'}),**kw))
def action(id,owner,due,label,task,dependency,proof,status='拟议'):
 d['actions'].append(dict(id=id,source=s,owner=owner,due=due,task=task,proof=proof,dependency=dependency,status=status,label=label))
def page(title,lead,boundary,credit):
 global rows
 rows=[]
 d['pages'].append(dict(source=s,title=title,lead=lead,rows=rows,boundary=boundary,credit=credit))
def block(k,h,**kw):return dict(kind=k,heading=h,source=s,**kw)
def para(h,t):return block('paragraph',h,text=t)
def graph(h,t,ids,c,**kw):return block('graph',h,type=t,ids=ids.split(),caption=c,**kw)
def row(*cols):rows.append([col if isinstance(col,list) else [col] for col in cols])
def table(h,items,issue=False):
 fields=('question','impact','resolve') if issue else ('original','resolved','basis')
 return block('issues' if issue else 'corrections',h,items=[dict(zip(fields,line),source=s) for line in items])
def write(path):Path(path).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
init('维修中心　 /　 服务试点复盘',{'a':['模拟访谈 · 接待','预约与返厂单混计，预约八十，实际到店六十，参考七十。'],'b':['模拟测算 · 成本','物料二十、工时十、回收十二，单位千元。'],'c':['模拟观察 · 接待','接待未问机型，资料齐备率四成，团队建议以八成为参考。'],'d':['模拟分工 · 排期','接待组周一复核，维修组周三试用，质检组周五抽查。']})
s='a'
for key,name,v in [('book','预约客户',80),('seen','到店客户',60),('goal','到店参考',70)]:f(key,name,v,'人')
page('先核清到店人数，再安排维修工位','本期预约有 **{book}**，实际到店 **{seen}**。如果按预约人数排满工位，临时上门的客户反而要等。建议先把预约和实际到店分开记录。','本期只比较同批客户的预约和到店情况。工单数量单列，不参与人数比较。','模拟接待记录')
row(table('接待表里有两个容易看错的词',[('进店','前台确认到店','接待登记簿'),('返厂','机器送修','以工单登记'),('客户数','按客户去重','同人多单算一人')]),graph('实际到店低于参考人数','bar','book seen','红线为排班参考。预约和到店有重合，不能相加。',reference='goal'))
row(para('同一个客户，可能留下多张工单','客户带了手机和电脑，前台分别开单。排接待岗时按客户计，排维修岗时要再看每张工单需要多久。原记录没有维修时长，暂时不能据此推算工位缺口。'))
row(table('还要回查哪些记录',[('取消后又改期','跨期会重复计算','按到店日期合并预约记录'),('临时到店','不在预约样本内','单列接待量，另算等待时间')],True))
s='b'
for key,name,v in [('parts','物料',20),('hours','人工',10),('refund','回收抵扣',-12)]:f(key,name,v,'千元')
f('net','净支出',18,'千元','推算',formula='parts+hours+refund')
page('回收款到账后，试点仍需承担{net}','维修物料和工时都要先付，回收款能抵掉部分支出。决定是否继续之前，先确认回收价格和付款时间。','这笔账只说明试点支出。还缺维修改善前后的返修率和等待时间，不能据此判断是否值得扩点。','模拟试算表')
row(block('model','款项如何进出',mechanism='物料{parts}和人工{hours}计入成本，回收抵扣按负数计。',condition='全部旧件符合回收标准，并按约定价格结算。',limit='缺少旧流程的同期成本，无法推断节省幅度。'),graph('回收抵扣后的支出','waterfall','parts hours refund','横向色块表示从上笔余额到本笔余额的变化。灰色为抵扣，红色为净额。',total='net'))
row(para('客户等得久，也可能是前台估时过早','例如客户报修屏幕时，前台只按换屏工时报了取机时间。拆机后才发现配件缺货。客户已经请假来取机，即使最终费用不变，也要额外跑一趟。'))
row(block('lesson','先核实库存，再承诺取机时间',text='前台接单时先核对型号，再查可用配件。缺件时只说预计回电时间。',condition='适用于需要更换配件的预约。纯检测业务另行估时。',test='抽查新旧记录，对照承诺时间和实际取机时间，并记录延期原因。'))
s='c'
for k,v in [('miss','遗漏'),('effect','后果'),('change','改法')]:f(k,v,v)
f('rate','资料齐备率',40,'%');f('target','试行参考',80,'%','建议')
page('试行前先把机型和故障记录完整','抽查发现，客户常要在到店后再讲一遍故障。接待人员可以在预约时复述机型，请客户确认后，再把记录交给维修人员。','只有在同一批工单上复查后，才能评价新做法。资料齐备率不能代替维修质量。','模拟观察笔记')
row(graph('漏问机型如何影响取机','steps','miss effect change','从个案提出的解释，还需复验。',details=['只记了屏幕损坏。','工程师到场才发现缺件。','接待时核对型号及库存。']),graph('接待记录有多少能直接使用','scale','rate','以抽查工单为分母。红线是团队讨论的目标，尚未作为考核要求。',reference='target'))
row(block('case','复盘一次提前报时的接待',failure='前台答应当天取机，工程师接单后才发现没有适配的屏幕。',reason='预约表没有机型，前台按常见型号估时。还需要排查库存登记是否及时。',better='先问具体机型和故障，查到现货再约取机时间。拿不准时约定回电。',test='质检抽取同类工单，看前台能否复述客户需求，并比对出库单与承诺时间。'))
row(para('什么情况下暂缓推广','如果前台能填好机型，系统库存却仍与实物不符，就先查出库登记。此时增加接待培训解决不了缺件问题。'))
s='d'
for k,v in [('desk','接待组'),('repair','维修组'),('qa','质检组')]:f(k,v+'岗位',v,'person')
for k,v in [('mon','周一'),('wed','周三'),('fri','周五')]:f(k,v+'排期',v,'date')
action('a','desk','mon','核记录','核对机型','先取得接待登记','去重清单')
action('b','repair','wed','试接单','按新表接单','清单核完再试','库存核对单')
action('c','qa','fri','查偏差','抽查承诺时间','试单后复核','延期原因表')
page('先试用一轮，再决定是否扩到其他门店','建议先用现有表格记录，待质检人员复盘后再讨论系统改造。以下排期供团队确认。','分工和排期均为提议。试单结果与后续预算需要另行确认。','模拟排期记录')
row(graph('各组分别核对什么','roles','desk repair qa','由接待发起，维修核实，质检独立复查。',root='试点门店',details=['客户和设备','库存和交付','偏差和原因']))
row(graph('本轮拟议进度','timeline','a b c','排期与下表使用同一份任务记录。'))
row(block('actions','例会要带回哪些材料',ids=['a','b','c']))
row(table('推广前还缺什么',[('由谁决定扩点','目前仅试行','请门店负责人确认审批范围')],True))
d['pages'][2]['rows'].append(d['pages'][3]['rows'].pop())
write('examples/sync.json')
init('富强财富　 /　 存量客户服务与顾问训练',{'a':['原报告第1页，纠偏表及图A','首块外部新标的、全量逐字稿关键误转核定及音频清洗表'],'b':['原报告第2页，图B及参数表','单块牌照190万收购、40万九个月运营损耗、加价10%即209万转手'],'c':['原报告第2页败单表及第3页图C、图D','收2%手续费 / 两成换汇点差 / 每10至20通线上聊天仅出现1通'],'d':['原报告第4页图E、图F、分派表','尽调组/Carrie、连量晴/Dora、Mark/数据组、保险业务负责人（待配）']},True)
d['sources'].append(dict(id='tail',locator='原报告第1页 01:36:55 后',anchor='末尾拼接剥离',disposition='exclude',reason='报告标为异场，未取得音轨，不自行判断剪切位置'))
s='a'
for key,name,v in [('all','初筛客户',1193),('multi','其中多单客户',214),('ref','会谈所称交易参考',300)]:f(key,name,v,'人')
f('pol','续缴保单',350,'张');f('other','另一合作主体','富强天一','entity')
page('先查清客户归属，再谈收购和后续服务','会谈讨论了收购带有存量客户的经纪牌照，并让顾问接手后续服务。**首个外部标的仍在初筛。** 现有数字无法回答有多少客户愿意继续接受服务，也没有证明这笔交易能省钱。','传阅边界　只供团队讨论。文中业务安排来自会谈报告，未经交易原件、客户授权文件或监管材料独立核实。','原稿首页')
row(table('先分清哪条合作线',[('富强牌照','富强财富','原稿指莫总合作线'),('另一合作线','{other}','账户与客户分开'),('旧富通牌','拟购外部标的','与既有客户分开')]),graph('有多张保单的客户已计入总数','bar','all multi','红线来自会谈对市场的描述，不能据此判断成交难度。续缴保单另计{pol}，不与人数相加。',reference='ref'))
row(para('为什么要先看服务记录','原报告认为，有些买家只想买到能开展新业务的牌照，不愿接手存量客户的日常服务。团队认为自己能承接这些服务。要判断实际工作量，尽调还须查续佣、投诉和未办结事项。'))
row(table('开始接手前，还缺哪些依据',[('客户清单是否去重','当前仅能描述账面规模','核对保单持有人、权属与续缴状态'),('可联系和可承接的客户有多少','不能用初筛人数推算转化','逐户核验服务范围和授权记录')],True))
s='b'
for key,name,v in [('price','买入支出',190),('cost','运营支出',40),('sale','转让回款',-209)]:f(key,name,v,'万港元','假设')
f('net','净支出',21,'万港元','推算',formula='price+cost+sale')
f('months','持有期',9,'个月','假设')
page('按原稿假设，转手后仍有{net}支出','原稿设想由双方共同出资，持有牌照期间提供服务，再把牌照转手收回资金。**能否按期成交和留下多少客户**，决定这笔账有没有比较价值。','暂不能说比直接获客便宜。只有补齐同口径的获客费用、获客人数和后续服务成本，才能比较。','原稿第二页')
row(block('model','哪些条件决定这笔账',mechanism='按持有{months}测算，买入{price}，运营{cost}，转让回款从支出中扣除。',condition='有买方按设想的价格接手，期间没有超预算的额外支出。',limit='没有真实成交款及实际留存客户数，无法计算每位客户的成本。'),graph('假设回款后还剩多少支出','waterfall','price cost sale','灰色为抵减支出的回款。红色表示净额，未计入未披露的其他费用。',total='net'))
row(para('等回款期间，谁承担客户服务','原报告设想先由持牌方提供保单检视和日常服务。团队还需要核对客户是否授权、由谁接手以及转手后谁继续服务。对方同意了解服务，不能直接记成同意购买产品。'))
row(table('下一轮测算请补两项材料',[('退出价格有无依据','决定回款能否覆盖买入支出','查看买方书面条件及付款安排'),('服务投入是否算全','可能低估持有成本','列出人力、投诉处理和过渡费用')],True))
s='c'
for k,v in [('miss','现象'),('effect','可能原因'),('change','先试什么')]:f(k,v,v)
f('fee','正文手续费',2,'%','待核');f('spread','图示点差折算',20,'%','待核');d['facts'][-1]['basis']='图C原词两成，折算为20%，不认定为实际报价'
f('lo','对话可用比例下限',5,'%');f('hi','对话可用比例上限',10,'%')
page('先训练顾问听懂需求，再评价方案','报告复盘了一次家庭咨询。顾问把孩子各自的预算听成母亲本人的预算，随后给出拆单建议。**如果投保对象都弄错了，后面的比较就没有用。**','费率冲突未解决。培训材料只保留“先查服务范围和书面收费依据”的做法，不引用任何报价。','原稿第二、三页')
row(graph('把需求确认和方案评估分开','steps','miss effect change','个案只支持提出假设。',details=['顾问弄错了投保对象。','没查看资料就开始推荐。','先复述，确认后再做比较。']),para('训练材料还差什么','按原稿口述，线上对话中约{lo}至{hi}值得深入标注。线下追问和小册子资料仍需补齐。对话可用比例与顾问答题准确率含义不同，不能放在一起评分。'))
row(block('case','换个接法，怎么知道有没有用',failure='客户问起另一家公司的产品，顾问直接否定，客户仍不知道两份方案的条件有何不同。',reason='可能缺少中立比较的方法，也可能没有拿到可比较的资料。',better='先请客户确认每个孩子的预算，再列出两种安排的适用条件和限制。缺资料时说明还需查什么。',test='取同一批经授权的案例，隐去版本，请专家分别判断需求复述是否准确、方案比较是否有依据。'))
row(table('有一处数字不能照抄',[('正文手续费为{fee}，图中点差折算为{spread}','收费项目和数值均不一致，暂不引用','调取授权录音、书面报价和计费基数')],True))
s='d'
for k,v in [('group','尽调组与 Carrie'),('product','连量晴与 Dora'),('data','Mark 与数据组'),('ops','运营团队'),('head','保险业务负责人'),('tech','科技团队')]:f(k,v+'分工',v,'person')
for k,v in [('jan','一月上旬'),('after','一月四日后')]:f(k,v+'计划',v,'date')
action('a','group','jan','核对标的','查权属及投诉','先取原件','差异清单')
action('b','product','jan','产品集训','演练方案比较','取得培训资料','批注样例')
action('c','data','after','补充案例','提取现场追问','先核使用授权','脱敏问题表')
page('尽调和训练可分别准备，业务负责人仍待选','建议先收回核查清单和训练样例，分别判断是否继续交易评估、是否扩大训练。以下摘取原报告中与这两件事有关的安排，验收材料为建议，进度待核。','节选不代替完整任务表。基金、转介、选聘等事项仍应回查原稿。没有回执前，不认定已完成。','原稿第四页')
row(graph('原稿设想的责任分工','roles','tech ops head','拟由牌照端承担业务结果。人选与正式授权仍待确认。',root='客户服务协作',details=['维护对话记录','复盘咨询问题','拟负责业务结果']))
row(graph('会后计划节选','timeline','a b c','原稿把这些任务排在次年年初，实际进度待核。'))
row(block('actions','建议拿什么回来复核',ids=['a','b','c']))
write('../private/case.json')
