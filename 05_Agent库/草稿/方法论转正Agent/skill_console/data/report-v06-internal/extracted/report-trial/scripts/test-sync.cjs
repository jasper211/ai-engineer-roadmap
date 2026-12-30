const check=require('./check.cjs'),assert=require('node:assert/strict')
const sample=()=>structuredClone(require('../examples/sync.json'))
const bar=d=>d.pages[0].rows[0][1][0]
const model=d=>d.pages[1].rows[0][0][0]
const scale=d=>d.pages[2].rows[0][1][0]
const action=d=>d.actions[0]
const fact=(d,k)=>d.facts.find(f=>f.id===k)
const transcript=()=>{
 const d=sample();Object.assign(d,{origin:'transcript',meeting:'甲',duration:'00:05:00'})
 for(const o of d.pages[0].rows[0][0][0].items)o.confirmation='a'
 d.sources.push({id:'splice',locator:'尾段',anchor:'误拼',disposition:'exclude',reason:'跨会'})
 d.sources.forEach((s,i)=>Object.assign(s,{meeting:i===4?'乙':'甲',speaker:'模拟角色',start:'00:0'+i+':00',end:'00:0'+(i+1)+':00'}))
 return d
}
const html=check(sample()).join('')
assert(html.includes('18千元')&&!html.includes('模拟访谈')&&!html.includes('模拟观察 · 接待'))
assert.equal(check(transcript()).length,4)
let pending=sample();Object.assign(action(pending),{owner:'待确认',due:'待确认',status:'待确认'});check(pending)
const single=sample();single.pages=[single.pages[0]];single.sources=single.sources.slice(0,1);single.actions=[];single.facts=single.facts.filter(x=>x.source==='a');check(single)
for(const [fn,re] of [
 [d=>delete d.pages[0].rows[0][0][0].items[0].confirmation,/confirmation/],
 [d=>d.intent='approval',/用途冲突/],
 [d=>delete d.audience,/audience/],
 [d=>d.sources[1].start='00:01:01',/缺段/],
 [d=>d.duration='00:06:00',/尾段/],
 [d=>d.sources.at(-1).disposition='include',/异场/],
 [d=>bar(d).source='splice',/排除/],
 [d=>delete d.sources.at(-1).reason,/reason/],
 [d=>delete d.sources[0].anchor,/anchor/],
 [d=>delete d.sources[0].speaker,/speaker/],
 [d=>d.pages[0].lead='录音已核',/越界/],
 [d=>d.pages[0].lead='手续费2%',/手写/],
 [d=>bar(d).caption='换汇点差两成',/手写/],
 [d=>bar(d).caption='费用百分之二',/手写/],
 [d=>d.pages[0].lead='预约{missing}',/无此事实/],
 [d=>d.facts.push({...d.facts[0],id:'dup',value:3}),/同名/],
 [d=>fact(d,'book').unit='张',/混用/],
 [d=>fact(d,'net').value=19,/加总/],
 [d=>fact(d,'net').formula='错',/公式/],
 [d=>fact(d,'seen').status='待核',/待核/],
 [d=>fact(d,'rate').value=101,/比例范围/],
 [d=>scale(d).reference='parts',/混用/],
 [d=>delete model(d).condition,/condition/],
 [d=>delete d.pages[2].rows[1][0][0].better,/better/],
 [d=>delete action(d).proof,/proof/],
 [d=>delete action(d).dependency,/dependency/],
 [d=>action(d).owner='待确认',/待确认/],
 [d=>action(d).status='已完成',/receipt/],
 [d=>action(d).due='desk',/类型错误/],
 [d=>fact(d,'mon').value='2027-02-29',/无效日期/],
 [d=>d.pages[3].rows[2][0][0].ids.pop(),/未列全/],
 [d=>d.pages[0].lead='由接待组跟进',/主体或日期/],
 [d=>d.pages[0].rows[0].push([]),/双栏/],
 [d=>fact(d,'book').status='已核',/confirmation/]
]){
 const d=transcript();fn(d);assert.throws(()=>check(d),re);console.log('SYNC PASS',re)
}
