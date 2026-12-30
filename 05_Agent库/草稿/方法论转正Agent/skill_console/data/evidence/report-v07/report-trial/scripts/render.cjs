const input=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'))
const compiled=require('./check.cjs')(input)
for(const r of require('./readability.cjs')(input)) if(r.notes.length)console.warn('复读提示',r.page,r.notes)
if(input.mode==='internal_sync'){require('./print-sync.cjs')(compiled,process.argv[3],input.layout);return}
if(JSON.parse(require('fs').readFileSync(process.argv[2],'utf8')).edition==='filing'){require('./filing.cjs');return}
const fs=require('fs'), path=require('path'), {chromium}=require('playwright')
const [file,out]=process.argv.slice(2), d=JSON.parse(fs.readFileSync(file,'utf8')), r=d.mode==='research'
function e(x){if(typeof x!=='string'||!x.trim())throw Error('缺少文本');return x.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')}
if(!['research','executive'].includes(d.mode)||!d.pages.length||fs.existsSync(out))throw Error('检查模式、页数及新目录')
function block(b){
 let a='<h2>'+e(b.heading)+'</h2>'+ (b.text?'<p>'+e(b.text)+'</p>':'')
 if(b.table)a+='<table>'+b.table.map(row=>{if(row.length!==b.table[0].length)throw Error('表格列数');return '<tr>'+row.map(c=>'<td>'+e(c)+'</td>').join('')+'</tr>'}).join('')+'</table>'
 if(b.bars){let m=Math.max(1,...b.bars.map(v=>v[1]));a+=b.bars.map(([k,n])=>{if(!Number.isFinite(n)||n<0)throw Error('无效值');return '<div>'+e(k)+' <i style="width:'+n/m*55+'%"></i> '+n+'</div>'}).join('')}
 return a
}
const html='<!doctype html><meta charset=utf-8><title>'+e(d.title)+'</title><style>@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#172e40;font:12pt/1.7 "PingFang SC",sans-serif;overflow-wrap:anywhere}section{width:210mm;height:296.8mm;padding:15mm;display:flex;flex-direction:column;break-after:page}header,footer{font:10pt/1.6 sans-serif;color:#586674;border-top:1px solid;padding-top:3mm}footer{margin-top:auto}main{flex:none;padding-bottom:6mm}h1{font-size:22pt;line-height:1.35}h2{font-size:14pt;margin:7mm 0 2mm}p{white-space:pre-line;margin:2mm 0}table{width:100%;border-collapse:collapse;font-size:10pt;table-layout:fixed}td{border-bottom:1px solid #bbc4c9;padding:2mm}aside{margin:6mm 0;padding:3mm;border-left:3px solid #b94128;background:#f5f4ef}i{display:inline-block;background:#218987;height:10px}b{color:#ac3926}.research h1,.research tr:first-child{background:#142e42;color:white;padding:6mm}.research h2{color:#086b70}.executive main{font-family:"Songti SC",serif}.executive h1{text-align:center}.executive h2{border-top:1px solid #c64b34}.executive tr:first-child{font-weight:bold;border-top:2px solid}</style>'+d.pages.map((p,j)=>'<section class="'+d.mode+'"><header><b>'+e(p.section)+'</b>　'+e(d.title)+'　 /　'+(j+1)+' · '+d.pages.length+'</header><main><h1>'+e(p.title)+'</h1><p>'+e(p.lead)+'</p>'+p.blocks.map(block).join('')+'<aside>'+e(p.note)+'</aside></main><footer>内部试用 · 待审　'+e(p.source)+'</footer></section>').join('')
;(async()=>{fs.mkdirSync(out,{recursive:true});let f=n=>path.join(out,n);fs.writeFileSync(f('index.html'),html)
const browser=await chromium.launch({executablePath:process.env.CHROME||undefined})
try{const pg=await browser.newPage();await pg.setContent(html);await pg.evaluate(()=>document.fonts.ready)
for(const [i,s] of (await pg.locator('section').all()).entries()){if(await s.evaluate(n=>n.scrollHeight>n.clientHeight||n.scrollWidth>n.clientWidth||n.lastChild.getBoundingClientRect().bottom>n.getBoundingClientRect().bottom-50))throw Error('溢出页 '+(i+1));await s.screenshot({path:f((i+1)+'.png')})}
await pg.pdf({path:f('report.pdf'),preferCSSPageSize:true,printBackground:true})
}finally{await browser.close()}})()
