const fail=x=>{throw Error(x)}
module.exports=d=>{
 if(d.mode==='internal_sync')return require('./sync.cjs')(d)
 if(!['research','executive'].includes(d.mode)||!d.pages?.length)fail('模式或页缺失')
 let dec=0
 const all=[]
 for(const [i,{evidence,...p}] of d.pages.concat(d.appendix||[]).entries()){
 const txt=JSON.stringify([d.title,d.subject,d.recipient,d.type,p])
 all.push(txt)
 if(/正文收束于此|管理层正文末页|首列逐字对应|首列严格对应|本次申报七要素|删并|删去|取消异质|本报告已按|五层论证|reasoning\.md|review\.md|无模块遗漏|反方最强异议|零把柄|\/Users\/|事实 F\d/i.test(txt))fail('正文混入工作记录或夸大措辞 '+(i+1))
 if(!evidence?.length)fail('缺证据 '+(i+1))
 const vs=new Set()
 for(const a of evidence){
 if(!['已核','转述','推算','目标','待核','模拟'].includes(a.status)||![a.claim,a.source,a.basis].every(x=>typeof x==='string'&&x.trim()))fail('证据字段不全')
 for(const v of a.values)vs.add(String(v))
 }
 for(const v of txt.match(/\d+(?:,\d{3})*(?:\.\d+)?/g)||[])if(!vs.has(v))fail('未登记数字 '+v+' 页 '+(i+1))
 for(const b of p.blocks)if(b.decision)dec++
 }
 if(d.mode==='executive'&&d.intent==='approval'&&!d.pages.some(p=>p.blocks.some(b=>b.decision)))fail('审批正文缺决策模块')
 if(d.mode==='executive'&&(d.edition!=='filing'||!dec))fail('缺少呈报版或决策模块')
 const text=all.join('')
 if(/海报免签批直出/.test(text)&&/海报暂缓例外/.test(text))fail('海报权限冲突')
 require('./quality.cjs')(d)
}
