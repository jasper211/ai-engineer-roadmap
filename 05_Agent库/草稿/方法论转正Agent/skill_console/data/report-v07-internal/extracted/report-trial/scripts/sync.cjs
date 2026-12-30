const assert=(v,msg)=>{if(!v)throw Error(msg)}
const value=v=>typeof v==='string'&&v.trim()
const list=(v,msg)=>{assert(Array.isArray(v)&&v.length,msg);return v}
const requireText=(o,k)=>k.split(' ').forEach(key=>assert(value(o?.[key]),'缺少 '+key))
const safe=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const num=n=>Number(n.toFixed(6)).toLocaleString('en-US',{maximumFractionDigits:6})
const time=s=>/^\d{2,}:([0-5]\d):([0-5]\d)$/.test(s)?s.split(':').reduce((n,x)=>n*60+Number(x),0):NaN
module.exports=(d,audit=[])=>{
 requireText(d,'title audience date scope')
 assert(d.mode==='internal_sync'&&!d.intent&&!d.appendix&&!d.edition,'内部同步用途冲突')
 assert(['document','transcript','simulation'].includes(d.origin),'来源类型')
 const sources=new Map(), records=new Map(), actions=new Map(), printed=new Set(), used=new Set()
 const unique=(map,o)=>{assert(/^[a-z][a-z0-9_]*$/.test(o.id)&&!map.has(o.id),'重复或无效编号 '+o.id);map.set(o.id,o)}
 let end=0
 for(const s of list(d.sources,'缺来源')){
  requireText(s,'id locator anchor disposition')
  unique(sources,s)
  assert(['include','exclude','pending'].includes(s.disposition),'分段状态')
  if(s.disposition!=='include')requireText(s,'reason')
  if(d.origin==='transcript'){
   requireText(s,'meeting speaker start end')
   assert(time(s.start)===end&&time(s.end)>end,'逐字稿缺段或时间重叠')
   end=time(s.end)
   assert(s.meeting===d.meeting||s.disposition==='exclude','混入异场')
  }
 }
 if(d.origin==='transcript')assert(end===time(d.duration),'尾段未登记')
 let trace
 const cite=id=>{if(trace)trace.sources.add(id);assert(sources.get(id)?.disposition==='include','来源缺失、待核或排除 '+id);used.add(id)}
 const statuses=['转述','待核','模拟','推算','已核','计划','建议','假设']
 const names=new Set()
 for(const f of d.facts||[]){
  requireText(f,'id name source status basis')
  unique(records,f);assert(sources.get(f.source)?.disposition==='include','来源缺失、待核或排除')
  assert(statuses.includes(f.status)&&!names.has(f.name.trim()),'状态或同名事实冲突')
  names.add(f.name.trim())
  if(typeof f.value==='number'){
   requireText(f,'unit')
   assert(Number.isFinite(f.value)&&Math.abs(f.value*1e6-Math.round(f.value*1e6))<1e-6,'数值精度')
  }else {requireText(f,'value');assert(['person','date','entity','term'].includes(f.kind),'非数值类型')}
  if(f.kind==='date'&&/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(f.value))assert(Number.isFinite(Date.parse(f.value))&&new Date(f.value).toISOString().slice(0,10)===f.value,'无效日期')
  if(f.status==='已核')requireText(f,'confirmation')
  if(f.status==='推算')requireText(f,'formula')
 }
 const fact=id=>{assert(records.has(id),'无此事实 '+id);return records.get(id)}
 const display=id=>{let f=fact(id);trace.facts.add(id);cite(f.source);return safe(typeof f.value==='number'?num(f.value)+f.unit:f.value)}
 let pending=false
 const text=s=>{
  assert(value(s),'空白内容')
  const raw=s.replace(/\{[a-z][a-z0-9_]*\}/g,'')
  assert(!/[{}\d０-９%％]|[零一二三四五六七八九两十百千万点半]+(成|个百分点|万|亿|元|名|张|月|日|年|天|周|户)|百分之/.test(raw),'正文和图表请引用同一事实，禁止手写数字或比例 '+raw)
  assert(!/\/Users\/|review\.md|原声已核|录音已核|已核听|已听原声|提请批准|已经获批/.test(raw),'内部记录或越界断言')
  for(const f of records.values())if(['person','date','entity'].includes(f.kind)&&f.value.length>=2)assert((/^[a-zA-Z]+$/.test(f.value)?!raw.split(/[^a-zA-Z]+/).includes(f.value):!raw.includes(f.value)),'请引用已登记的主体或日期 '+f.name)
  return safe(s).replace(/\{([a-z][a-z0-9_]*)\}/g,(_,id)=>{assert(pending||fact(id).status!=='待核','待核事实仅可进入问题表');return display(id)}).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>')
 }
 const refs=(o,keys)=>{requireText(o,keys);return keys.split(' ').map(k=>text(o[k]))}
 const table=(labels,rows)=>'<table><thead><tr>'+labels.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
 const rows=(items,keys)=>list(items,'缺明细').map(o=>{cite(o.source);return refs(o,keys)})
 for(const a of d.actions||[]){
  requireText(a,'id source owner due task proof dependency status')
  unique(actions,a);cite(a.source)
  assert(['待确认','拟议','已分派','进行中','已完成'].includes(a.status),'行动状态')
  for(const [field,kind] of [['owner','person'],['due','date']]){
   if(a[field]==='待确认')assert(a.status==='待确认','待确认不能写成已分派')
   else {
    const r=fact(a[field]);assert(r.kind===kind,'负责人或日期类型错误')
    if(r.status==='待核')assert(a.status==='待确认','待确认不能写成已分派')
   }
  }
  if(a.status==='已完成'){requireText(a,'receipt');cite(a.receipt)}
 }
 const action=id=>{assert(actions.has(id),'无此行动 '+id);const a=actions.get(id);trace.actions.add(id);cite(a.source);if(a.receipt)cite(a.receipt);return a}
 const who=id=>id==='待确认'||fact(id).status==='待核'?'待确认':display(id)
 const graph=require('./sync-graphs.cjs')({text,display,fact,assert,list,action,who,num})
 const block=b=>{
  cite(b.source)
  if(b.kind==='corrections'&&d.origin==='transcript')for(const item of b.items){requireText(item,'confirmation');cite(item.confirmation)}
  const h='<h2>'+text(b.heading)+'</h2>'
  let body=''
  switch(b.kind){
   case 'paragraph':body='<p>'+text(b.text)+'</p>';break
   case 'corrections':
    body=table(['原说法','建议口径','确认依据'],rows(b.items,'original resolved basis'));break
   case 'case':
    body=refs(b,'failure reason better test').map((s,i)=>'<p><b>'+['发生了什么','原因判断','建议做法','如何验证'][i]+'</b>　'+s+'</p>').join('');break
   case 'model':
    body=refs(b,'mechanism condition limit').map((s,i)=>'<p><b>'+['怎么算','成立条件','不能推出'][i]+'</b>　'+s+'</p>').join('');break
   case 'actions':
    body=table(['期限','负责人','动作与前提','验收材料','状态'],list(b.ids,'缺行动').map(id=>{
     assert(!printed.has(id),'重复分派');printed.add(id)
     const a=action(id)
     return [who(a.due),who(a.owner),text(a.task)+'<small>'+text(a.dependency)+'</small>',text(a.proof),a.status]
    }));break
   case 'issues':
    pending=true;
    body=table(['待核问题','影响与暂用范围','核查办法'],rows(b.items,'question impact resolve'));pending=false;break
   case 'lesson':
    body='<p><b>候选经验</b>　'+text(b.text)+'</p><p>适用条件　'+text(b.condition)+'</p><p>复验方法　'+text(b.test)+'</p>';break
   case 'graph':body='<figure>'+graph(b)+'<figcaption>'+text(b.caption)+'</figcaption></figure>';break
   default:throw Error('未知内容类型 '+b.kind)
  }
  return '<article>'+h+body+'</article>'
 }
 assert(!d.layout||d.layout==='press','未知版式')
 const press=d.layout==='press'?require('./press.cjs')({d,text,assert,list,cite,action,printed,who,graph}):null
 const pages=list(d.pages,'缺页').map((p,i)=>{
  trace={sources:new Set(),facts:new Set(),actions:new Set()}
  audit.push(trace)
  cite(p.source)
  if(press)return press(p,i)
  const content=list(p.rows,'缺内容').map(row=>{
   assert([1,2].includes(row.length),'只支持单栏或双栏')
   return '<div class="row c'+row.length+'">'+row.map(col=>'<div>'+list(col,'空栏').map(block).join('')+'</div>').join('')+'</div>'
  }).join('')
  return '<section><header><b>'+text(d.title)+'</b><span>'+safe(d.date)+'　 /　'+String(i+1).padStart(2,'0')+' of '+d.pages.length+'</span></header><main><h1>'+text(p.title)+'</h1><div class="lead">'+text(p.lead)+'</div>'+content+'</main><aside>'+text(p.boundary)+'</aside><footer><b>'+safe(d.audience)+' · 待审</b><span>'+safe(d.scope)+'　｜　'+text(p.credit)+'</span></footer></section>'
 })
 assert(printed.size===actions.size,'行动未列全')
 for(const s of sources.values())if(s.disposition==='include')assert(used.has(s.id),'未处理来源 '+s.id)
 return pages
}
