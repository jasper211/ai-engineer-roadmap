const strings=x=>typeof x==='string'?[x]:x&&typeof x==='object'?Object.values(x).flatMap(strings):[]
module.exports=d=>d.pages.map(({evidence,...p},i)=>{
 const parts=d.layout==='press'?strings(p.columns.map(col=>col.map(({kind,source,also,type,widths,...visible})=>visible))):strings(p),notes=[], text=parts.join(' ')
 if(p.lead?.length>135)notes.push('缩短开场，先给判断')
 if(parts.some(x=>x.split(/[。！？\n]/).some(t=>t.length>78)))notes.push('有长句，建议拆开')
 if(text.length>(d.layout==="press"?1900:1000))notes.push('检查是否可移出次要细节')
 const terms=[...new Set(text.match(/签封|门禁|双轨跑测|证伪条件|上游供数|硬阻断|算子|物理隔离|全口径|计量子模式|真值|落地抓手|闭环|颗粒度/g)||[])]
 if(terms.length)notes.push('用业务动作解释：'+terms.join('、'))
 if(new Set(parts.filter(s=>s.length>22)).size<parts.filter(s=>s.length>22).length)notes.push('较长内容重复')
 return {page:i+1,chars:text.replace(/\s/g,'').length,notes}
})
if(require.main===module)console.log(JSON.stringify(module.exports(JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'))),null,2))
