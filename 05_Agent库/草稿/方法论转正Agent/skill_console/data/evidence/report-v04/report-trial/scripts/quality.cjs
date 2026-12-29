module.exports=d=>{
 const need=(x,msg)=>{if(!x)throw Error(msg)}
 const has=(o,keys)=>keys.split(' ').every(k=>typeof o?.[k]==='string'&&o[k].trim())
 const pages=d.pages.concat(d.appendix||[])
 const publicText=pages.map(({evidence,...p})=>JSON.stringify(p)).join(' ')
 need(!/证实.{0,9}可解耦移植|可直接全面移植|完全消除风险|零成本试点|零成本验证/.test(publicText),'结论过强')
 if(d.mode!=='executive')return
 need(Array.isArray(d.appendix)&&d.appendix.length,'缺专业附录')
 need(d.pages.some(p=>p.blocks.some(b=>b.decision)),'正文缺决策模块')
 for(const p of pages){
  const {evidence,...visible}=p
  for(const a of evidence){
   need(has(a,'scope limit anchor')&&JSON.stringify(visible).includes(a.anchor),'缺少原文锚点或适用边界')
   if(a.status==='推算')need(has(a,'formula'),'推算缺公式')
   if(a.regulatory)need(has(a,'clause edition'),'监管定位不完整')
   if(a.tested)need(has(a,'sample environment')&&a.scope.includes(a.sample),'测试范围不完整')
  }
  for(const b of p.blocks){
   need(has(b,'heading text'),'正文为空')
   if(b.decision)need(has(b.decision,'cost benefit alternative test ask cap priority'),'缺资源上限或优先级')
   if(b.graph){
    const g=b.graph
    need(['compare','gate'].includes(g.kind),'未知图型')
    const k=g.kind==='compare'?'start upper lower end':'start upper lower yes no'
    need(has(g,k+' caption meaning')&&k.split(' ').every(key=>[...g[key]].length<=10),'图解标签缺失或过长')
   }
  }
 }
 const rows=d.appendix.flatMap(p=>p.blocks.flatMap(b=>b.table?.slice(1)||[]))
 need(Array.isArray(d.inventory)&&d.inventory.length&&new Set(d.inventory).size===d.inventory.length,'缺模块清单或清单重复')
 for(const id of d.inventory)need(rows.some(r=>r[0]===id&&r.length>=4&&r.every(c=>typeof c==='string'&&c.trim())),'附录缺模块 '+id)
}
