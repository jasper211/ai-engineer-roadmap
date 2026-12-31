const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),crypto=require('crypto');
(async()=>{
const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{
 const p=await browser.newPage({viewport:{width:1440,height:970}});p.setDefaultTimeout(4500)
 const errors=[];p.on('pageerror',e=>errors.push(e.message))
 const base='http://127.0.0.1:8769'
 await p.goto(base+'/#R');await p.waitForSelector('#list .pick')
 const text=async x=>p.locator(x).first().innerText()
 const click=async x=>p.locator(x).first().click()
 const check=async (x,s)=>{const t=await text(x);assert(t.includes(s),t.slice(0,280));console.log('PASS',s)}
 await check('#list .pick','OB Insurance Course');await check('#detail .sample','只读查重')
 assert(!/OXR|保险 PDF 事实抽取/.test(await text('#list')))
 await p.screenshot({path:'OB-入口.png'})
 await click('#detail .relation summary');await p.getByText('复核已有字段 · 保险 PDF 试用包',{exact:true}).click()
 await check('#detail .sample','独立核对');await click('.parentBack');await check('#detail h2','OB Insurance Course')
 await click('[data-view="V"]');await check('#detail .sample','只出 01')
 await click('[data-view="core"]')
 await p.fill('#search','产品小册子');await check('#list .pick','OB Insurance Course')
 await p.fill('#search','jasper-workflow');await check('#list .pick','v0.2.0')
 await click('#detail .relation summary');await check('#detail .relation','v0.1.0')
 const [down]=await Promise.all([p.waitForEvent('download'),click('#detail a[download]')])
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(await down.path())).digest('hex'),fs.readFileSync('digest.txt','utf8'))
 console.log('PASS zip sha256')
 const res=await p.goto(base+'/evidence/jasper-workflow-v020/index.html')
 assert(res.ok());await check('h1','同一份保险 PDF')
 for(const a of await p.locator('a').all()){const url=await a.getAttribute('href');assert((await p.request.get(new URL(url,p.url()).href)).ok(),url)}
 assert.deepEqual(errors,[]); console.log('PASS links and JS')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
