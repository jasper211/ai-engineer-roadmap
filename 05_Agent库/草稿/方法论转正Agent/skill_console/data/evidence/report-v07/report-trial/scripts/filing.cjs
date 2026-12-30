require('./check.cjs')(JSON.parse(require('fs').readFileSync(process.argv[2],'utf8')))
const fs=require('fs'),path=require('path'),{chromium}=require('playwright')
const [file,out]=process.argv.slice(2),d=JSON.parse(fs.readFileSync(file,'utf8'))
if(d.mode!=='executive'||d.edition!=='filing'||!d.pages.length||fs.existsSync(out))throw Error('请检查呈报版本和新目录')
function e(x){if(typeof x!=='string'||!x.trim())throw Error('缺字段');return x.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')}
const mainCount=d.pages.length;d.pages=d.pages.concat(d.appendix);let k=0
const html='<!doctype html><meta charset=utf-8><title>'+e(d.title)+'</title><style>'+fs.readFileSync(path.join(__dirname,'filing.css'),'utf8')+'</style>'+d.pages.map((p,i)=>{
 let a=i?'<header>'+e(d.title)+'<b>'+(i<mainCount?i+1:i-mainCount+1)+'</b></header>':'<h1>'+e(d.title)+'<br><span>'+e(d.subject)+'</span><br>'+e(d.type)+'</h1><center>呈送　'+e(d.recipient)+'　 ·　内部待审</center>'
 if(i>=mainCount)a+='<h3>专业附录　'+(i-mainCount+1)+'</h3>'
 if(i>0&&p.question)a+='<h1 class="question">'+e(p.question)+'</h1>'
 a+='<p class="lead">'+e(p.lead)+'</p>'
 for(const b of p.blocks){
 if(b.part)a+='<h3>'+e(b.part)+'</h3>'
 a+='<h2><span>'+String(++k).padStart(2,'0')+'</span>　'+e(b.heading)+'</h2><p>'+e(b.text)+'</p>'
 if(b.scene)a+='<figure class="scene"><figcaption>'+e(b.scene.situation)+'</figcaption><dl>'+Object.entries({before:'现在',after:'建议做法',impact:'实际影响'}).map(([k,v])=>'<dt>'+v+'</dt><dd>'+e(b.scene[k])+'</dd>').join('')+'</dl></figure>'
 if(b.graph)a+=require('./visual.cjs')(b.graph,e)
 if(b.flow)a+='<div>'+b.flow.map(x=>'<em>'+e(x)+'</em>').join(' → ')+'</div>'
 for(const key of ['lanes','stages'])if(b[key]){
 a+='<figure class="'+key+'">'+b[key].map(row=>{if(row.length<2||row.length>3)throw Error('图形列数');return '<article>'+row.map(c=>'<strong>'+e(c)+'</strong>').join('')+'</article>'}).join('')+'<figcaption>'+e(b.takeaway)+'</figcaption></figure>'}
 if(b.decision)a+='<dl>'+Object.entries({priority:'优先次序',cost:'资源投入',cap:'投入上限',benefit:'预期收益',alternative:'维持现状',test:'验证与暂停',ask:d.intent==='approval'?'本次授权':'下一步'}).map(([k,v])=>'<dt>'+v+'</dt><dd>'+e(b.decision[k])+'</dd>').join('')+'</dl>'
 if(b.table)a+='<small>'+e(b.caption)+'</small><table>'+b.table.map(row=>{if(row.length!==b.table[0].length)throw Error('列数不符');return '<tr>'+row.map(x=>'<td>'+e(x)+'</td>').join('')+'</tr>'}).join('')+'</table><p>'+e(b.readout)+'</p>'
 }
 return '<section class="'+(i<mainCount?'reader':'supplement')+'"><main>'+a+'<aside>'+e(p.note)+'</aside></main><footer>'+e(p.source)+'　 ·　内部待审　'+(i<mainCount?'正文 '+(i+1)+' / '+mainCount:'附录 '+(i-mainCount+1)+' / '+d.appendix.length)+'</footer></section>'
}).join('')
;(async()=>{fs.mkdirSync(out,{recursive:true});let f=n=>path.join(out,n);fs.writeFileSync(f('index.html'),html)
const browser=await chromium.launch({executablePath:process.env.CHROME||undefined})
try{const pg=await browser.newPage();await pg.setContent(html);await pg.evaluate(()=>document.fonts.ready)
for(const [i,s] of (await pg.locator('section').all()).entries()){if(await s.evaluate(n=>n.scrollHeight>n.clientHeight||n.scrollWidth>n.clientWidth||n.lastChild.getBoundingClientRect().bottom>n.getBoundingClientRect().bottom-50))throw Error('溢出页 '+(i+1));await s.screenshot({path:f((i+1)+'.png')})}
await pg.pdf({path:f('report.pdf'),preferCSSPageSize:true,printBackground:true})
for(const [name,range] of [['brief','1-'+mainCount],['appendix',(mainCount+1)+'-'+d.pages.length]])await pg.pdf({path:f(name+'.pdf'),pageRanges:range,preferCSSPageSize:true,printBackground:true})
}finally{await browser.close()}})()
