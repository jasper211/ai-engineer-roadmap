const fs=require('fs'),path=require('path'),{chromium}=require('playwright')
module.exports=async(pages,out,layout)=>{
 const html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>内部同步 · 待审</title><style>'+fs.readFileSync(path.join(__dirname,layout==='press'?'press.css':'sync.css'),'utf8')+'</style><body>'+pages.join('')+'</body></html>'
 const browser=await chromium.launch({executablePath:process.env.CHROME||undefined})
 try{
  const pg=await browser.newPage()
  await pg.emulateMedia({media:'print'})
  await pg.setContent(html)
  await pg.evaluate(()=>document.fonts.ready)
  const parts=await pg.locator('section').all()
  for(const [i,s] of parts.entries()){
   const gap=await s.evaluate(n=>{
    const rect=sel=>n.querySelector(sel).getBoundingClientRect()
    if(n.classList.contains('press')){
     const edges=n.getBoundingClientRect()
     const cols=[...n.querySelectorAll('main>article')]
     const extent=cols.map(a=>a.lastElementChild.getBoundingClientRect().bottom)
     const last=Math.max(...extent,n.lastElementChild.getBoundingClientRect().bottom)
     const overlap=[...n.querySelectorAll('table,figure,.mast,header,.branch,.strip')].some(a=>a.scrollWidth>a.clientWidth+1)
     if(overlap||n.scrollHeight>n.clientHeight+1||n.scrollWidth>n.clientWidth+1)return -1
     return edges.bottom-last-30
    }
    if(n.scrollHeight>n.clientHeight+1||n.scrollWidth>n.clientWidth+1||rect('footer').bottom>n.getBoundingClientRect().bottom-46)return -1
    return rect('aside').top-rect('main').bottom
   })
   if(gap<0)throw Error('重排溢出页 '+(i+1))
   console.log('页',i+1,'余量 px',Math.round(gap))
  }
  const file=n=>path.join(out,n)
  fs.mkdirSync(path.dirname(out),{recursive:true});fs.mkdirSync(out)
  fs.writeFileSync(file('index.html'),html)
  for(const [i,s] of parts.entries())await s.screenshot({path:file((i+1)+'.png')})
  await pg.pdf({path:file('report.pdf'),preferCSSPageSize:true,printBackground:true})
 }finally{await browser.close()}
}
