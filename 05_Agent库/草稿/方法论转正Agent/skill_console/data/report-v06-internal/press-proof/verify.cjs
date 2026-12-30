const {chromium}=require("playwright")
;(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME});try{
const p=await b.newPage({viewport:{width:1400,height:1080}});p.setDefaultTimeout(4500)
await p.goto(require("url").pathToFileURL(process.cwd()+"/compare.html").href)
for(const [i,t] of ["原稿与重排","三版同看","只看重排"].entries()){await p.getByText(t).click();for(let n=1;n<5;n++){await p.getByText("第 "+n+" 页").click();const count=await p.locator("main img:visible").count();if(count!==[2,3,1][i])throw Error('count '+count)}}
await p.locator('main img:visible').first().click();console.log('zoom',await p.locator('dialog').isVisible(),await p.evaluate(()=>[...document.images].every(img=>img.naturalWidth>0)))
await p.keyboard.press('Escape');await p.getByText('三版同看').click()
await p.screenshot({path:'/tmp/mverify.png'})
}finally{await b.close()}})()
