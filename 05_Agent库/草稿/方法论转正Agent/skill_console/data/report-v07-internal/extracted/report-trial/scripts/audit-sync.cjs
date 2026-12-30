// 输出仅供内部核查，不能作为读者版附件。
const fs=require('fs')
const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),pages=[]
require('./sync.cjs')(d,pages)
const audit={
 origin:d.origin,scope:d.scope,
 pages:pages.map((p,i)=>({page:i+1,anchors:d.sources.filter(s=>p.sources.has(s.id)),facts:d.facts?.filter(f=>p.facts.has(f.id)),actions:d.actions?.filter(a=>p.actions.has(a.id))})),
 excludedOrPending:d.sources.filter(s=>s.disposition!=='include'),
 humanReview:'未自动核实材料、主体、时码真实性或实际交付'
}
fs.writeFileSync(process.argv[3],JSON.stringify(audit,null,2),{flag:'wx'})
