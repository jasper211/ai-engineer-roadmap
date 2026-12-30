module.exports=({d,text,assert,list,cite,action,printed,who,graph})=>{
 let tables=0,figs=0,sections=0
 const serial=n=>String(n).padStart(2,'0')
 const lines=t=>text(t).replaceAll('\n','<br>')
 const matrix=(rows,cols)=>list(rows,'缺行').map(row=>{
   assert(Array.isArray(row)&&row.length===cols,'行列不齐')
   return row.map(text)
 })
 const table=(title,rows,widths)=>{
   assert(rows.length>=2,'表缺数据')
   const w=widths||rows[0].map(()=>100/rows[0].length)
   assert(w.length===rows[0].length&&w.every(n=>Number.isFinite(n)&&n>=10)&&Math.abs(w.reduce((a,b)=>a+b)-100)<.01,'表宽错误')
   return '<table><caption><i>'+serial(++tables)+'</i>'+text(title)+'</caption><colgroup>'+w.map(x=>'<col style="width:'+x+'%">').join('')+'</colgroup>'+rows.map((row,i)=>{assert(row.length===w.length,'行列不齐');let k=i?'td':'th';return '<tr>'+row.map(x=>'<'+k+'>'+x+'</'+k+'>').join('')+'</tr>'}).join('')+'</table>'
 }
 const diagram=b=>{
   if(['chain','branch','stair','strip'].includes(b.type)){
    const rows=matrix(b.nodes,b.type==='strip'?3:2)
    assert(rows.length>=2&&rows.length<=5,'图节点数量')
    const root=b.type==='branch'?'<div class="trunk">'+text(b.root)+'</div>':''
    return root+'<div class="'+b.type+'">'+rows.map(([k,v,z],j)=>'<div style="--i:'+j+'"><b>'+k+'</b><span>'+v+'</span>'+(z?'<small>'+z+'</small>':'')+'</div>').join('')+'</div>'
   }
   return graph(b)
 }
 const block=b=>{
   cite(b.source)
   for(const id of b.also||[])cite(id)
   switch(b.kind){
    case 'part':return '<h4>'+text(b.text)+'</h4>'
    case 'section':return '<h2><i>'+serial(++sections)+'</i>'+text(b.text)+'</h2>'
    case 'heading':return '<h3>'+text(b.text)+'</h3>'
    case 'paragraph':return '<p'+(b.open?' class="open"':'')+'>'+text(b.text)+'</p>'
    case 'note':return '<blockquote>'+text(b.text)+'</blockquote>'
    case 'table':return table(b.heading,matrix(b.rows,b.rows[0].length),b.widths)
    case 'actions':return table(b.heading,[['时间','责任人','行动与建议核验材料'],...list(b.ids,'缺任务').map(id=>{
      const a=action(id)
      assert(!printed.has(id),'重复分派');printed.add(id)
      return [who(a.due),who(a.owner),'<b>'+text(a.task)+'</b>　'+text(a.proof)+'<br><span class="muted">'+a.status+' · '+text(a.dependency)+'</span>']
    })],[19,20,61])
    case 'graph':return '<figure><figcaption><i>'+String.fromCharCode(65+figs++)+'</i>'+text(b.heading)+'</figcaption><div class="hint">'+text(b.hint)+'</div>'+diagram(b)+'<div class="source">'+text(b.caption)+'</div></figure>'
    case 'job':return '<div class="job"><b>'+text(b.heading)+'</b><small>'+text(b.period)+'</small>'+text(b.text)+'</div>'
    default:throw Error('专刊模块未支持 '+b.kind)
   }
 }
 assert(d.pages.length>=2,'单页请用简版')
 if(d.expectedActions!==undefined)assert(d.expectedActions===d.actions?.length,'原始任务总数不符')
 const coverage=new Set()
 return (p,i)=>{
   assert(p.columns?.length===2,'请提供左右两栏')
   const first=i===0,last=i===d.pages.length-1
   const mast=first?'<div class="mast">'+text(d.title)+'<strong>'+lines(d.headline)+'</strong>'+lines(d.subhead)+'<small>'+text(d.audience)+'　·　'+text(d.date)+'　·　内部审阅稿</small></div>':'<header><span>'+text(d.running)+'　 ·　'+text(d.audience)+'　 /　待审</span><span>'+(i+1)+'</span></header>'
   const body=p.columns.map(col=>'<article>'+list(col,'缺栏').map(block).join('')+'</article>').join('')
   const tail=first?'<footer><b>'+text(p.label)+'</b>'+text(p.boundary)+'</footer>':last?'<div class="archive">'+lines(d.scope)+'<br>'+text(p.boundary)+'</div>':''
   for(const id of p.covers||[]){cite(id);coverage.add(id)}
   if(last)for(const id of list(d.inventory,'缺原材料清单'))assert(coverage.has(id),'原材料未映射 '+id)
   return '<section class="press">'+mast+'<main>'+body+'</main>'+tail+'<div class="credit">'+text(p.credit)+'</div>'+'</section>'
 }
}
