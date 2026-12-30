const check=require('./check.cjs'),assert=require('assert')
for(const x of ['filing','research'])check(require('../examples/'+x+'.json'))
for(const [fn,re] of [[p=>p.note='删并理由',/工作记录/],[p=>p.note='预计99万元',/未登记/],[p=>delete p.evidence,/缺证据/],[p=>delete p.blocks[1].decision,/决策模块/],[p=>p.note='海报免签批直出。海报暂缓例外',/权限冲突/]]){
const d=structuredClone(require('../examples/filing.json'));fn(d.pages[0]);assert.throws(()=>check(d),re);console.log('PASS',re)}
for(const [fn,re] of [
 [d=>d.pages[0].note='证实其规则逻辑可解耦移植',/结论过强/],
 [d=>delete d.appendix,/缺专业附录/],
 [d=>d.inventory.push('遗漏项'),/缺模块/],
 [d=>delete d.pages[0].blocks[1].decision.cap,/资源上限/],
 [d=>d.appendix[0].blocks[1].graph.upper='这里是一个肯定会过长的图形标签',/标签/],
 [d=>d.pages[0].evidence[0].tested=true,/测试范围/],
 [d=>d.pages[0].evidence[0].regulatory=true,/监管定位/],
 [d=>d.pages[0].evidence[0].status='推算',/公式/],
 [d=>d.appendix[0].evidence[0].anchor='不存在的句子',/锚点/]
]){const d=structuredClone(require('../examples/filing.json'));fn(d);assert.throws(()=>check(d),re);console.log('PASS',re)}
for(const [fn,re] of [
 [d=>delete d.intent,/先区分/],
 [d=>delete d.pages[0].blocks[0].scene,/缺业务场景/],
 [d=>delete d.pages[0].blocks[0].scene.after,/场景信息不全/],
 [d=>d.pages[0].lead='提请批准此申请',/审批请求/],
 [d=>d.pages[0].note='管理层正文收束于此',/工作记录/],
 [d=>d.appendix[0].note='首列逐字对应',/工作记录/],
 [d=>{d.intent='approval';d.appendix[0].blocks[0].decision=d.pages[0].blocks[1].decision;delete d.pages[0].blocks[1].decision},/审批正文缺决策模块/]
]){const d=structuredClone(require('../examples/filing.json'));fn(d);assert.throws(()=>check(d),re);console.log('PASS',re)}
const approval=structuredClone(require('../examples/filing.json'));approval.intent='approval';check(approval)
const q=require('./readability.cjs');approval.pages[0].lead='签封门禁'.repeat(40);assert(q(approval)[0].notes.length>=3)
require('./test-sync.cjs')
require('./test-press.cjs')
