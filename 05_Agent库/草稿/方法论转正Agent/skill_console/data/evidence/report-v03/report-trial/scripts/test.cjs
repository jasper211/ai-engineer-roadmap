const check=require('./check.cjs'),assert=require('assert')
for(const x of ['filing','research'])check(require('../examples/'+x+'.json'))
for(const [fn,re] of [[p=>p.note='删并理由',/工作记录/],[p=>p.note='预计99万元',/未登记/],[p=>delete p.evidence,/缺证据/],[p=>delete p.blocks[1].decision,/决策模块/],[p=>p.note='海报免签批直出。海报暂缓例外',/权限冲突/]]){
const d=structuredClone(require('../examples/filing.json'));fn(d.pages[0]);assert.throws(()=>check(d),re);console.log('PASS',re)}
