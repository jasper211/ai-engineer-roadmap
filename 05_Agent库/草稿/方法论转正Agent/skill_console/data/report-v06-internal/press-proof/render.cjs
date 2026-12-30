const fs=require('fs'),{chromium}=require('playwright')
;(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME});try{
const p=await b.newPage()
await p.emulateMedia({media:'print'})
await p.setContent(fs.readFileSync('index.html','utf8'))
await p.evaluate(()=>document.fonts.ready)
console.log(await p.evaluate(()=>[...document.querySelectorAll('section')].map(s=>{
const r=s.getBoundingClientRect(),y=n=>Math.round((n.getBoundingClientRect().bottom-r.top)*.75)
return [s.innerText.replace(/\s/g,'').length,y(s.lastChild),...[...s.querySelectorAll('article')].map(a=>y(a.lastChild)),...[...s.querySelectorAll('svg text')].filter(t=>{const b=t.getBBox();return b.x<0||b.x+b.width>480}).map(t=>t.textContent)]
})))
await p.pdf({path:'proof.pdf',preferCSSPageSize:true,printBackground:true})
}finally{await b.close()}})()
