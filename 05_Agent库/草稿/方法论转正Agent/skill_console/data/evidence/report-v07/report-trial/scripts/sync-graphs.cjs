module.exports=({text,display,fact,assert,list,action,who,num})=>g=>{
 const metric=id=>{
  const f=fact(id)
  assert(typeof f.value==='number'&&f.status!=='待核','图表缺数值或尚待核实')
  return f
 }
 const series=ids=>{
  const m=ids.map(metric)
  assert(new Set(m.map(f=>f.unit)).size===1,'图表禁止混用单位')
  return m.map(f=>f.value)
 }
 const wrap=(klass,items)=>'<div class="'+klass+'">'+items.join('')+'</div>'
 const ids=list(g.ids,'图表无引用')
 assert(new Set(ids).size===ids.length,'图表重复引用')
 switch(g.type){
  case 'bar':case 'scale':{
   const nums=series([...ids,g.reference]),r=nums.pop(),m=Math.max(r,...nums)
   assert(m>0&&r>=0&&Math.min(...nums)>=0,'非负指标')
   const scale=g.type==='scale'
   if(scale)assert(metric(g.reference).unit==='%'&&m<=100,'比例范围')
   const max=scale?100:m
   return wrap('bars',ids.map((id,i)=>'<div class="label">'+text(metric(id).label)+'<b>'+display(id)+'</b></div><div class="track"><i style="width:'+nums[i]/max*100+'%"></i><em style="left:'+r/max*100+'%"></em></div>'))+'<small class="key">'+text(metric(g.reference).label)+'　'+display(g.reference)+'</small>'
  }
  case 'waterfall':{
   const nums=series([...ids,g.total]),total=nums.pop()
   assert(fact(g.total).status==='推算'&&fact(g.total).formula===ids.join('+'),'结果公式与图表不符')
   let sum=0
   const levels=[0,...nums.map(n=>sum+=n)]
   assert(Math.abs(total-sum)<0.0000005,'瀑布图加总差异')
   const low=Math.min(...levels),width=Math.max(...levels)-low
   assert(width>0,'无变化')
   return wrap('fall',[...ids,g.total].map((id,i)=>{
    const last=i===ids.length,a=last?0:levels[i],b=last?total:levels[i+1]
    return '<div class="label">'+text(metric(id).label)+'<b>'+(b>a&&i&&!last?'+':'')+display(id)+'</b></div><div class="track"><i style="margin-left:'+(Math.min(a,b)-low)/width*100+'%;width:'+Math.abs(b-a)/width*100+'%;background:'+(last?'#a62920':b<a?'#849b9b':'#203745')+'"></i><em style="left:'+(-low/width*100)+'%"></em></div>'
   }))
  }
  case 'steps':case 'roles':{
   assert(ids.length===g.details?.length&&ids.length<=6,'节点说明不完整')
   const org=g.type==='roles'
   if(org)for(const id of ids)assert(fact(id).kind==='person','责任主体类型')
   return (org?'<div class="root">'+text(g.root)+'</div>':'')+wrap(org?'roles':'steps',ids.map((id,i)=>'<div'+(org?'':' style="margin-left:'+i*4+'%"')+'><b>'+display(id)+'</b>　'+text(g.details[i])+'</div>'))
  }
  case 'timeline':
   return wrap('timeline',ids.map(id=>{
    const a=action(id)
    return '<div><b>'+who(a.due)+'</b><strong>'+text(a.label)+'</strong>'+who(a.owner)+' · '+a.status+'</div>'
   }))
  default:throw Error('未知图型')
 }
}
