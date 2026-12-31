export F="$(cd "$(dirname "$0")" && pwd)"
export NODE_PATH="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules"; node <<'JS'
const fs=require('fs'),{chromium}=require('playwright');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});try{
let p=await b.newPage({viewport:{width:1380,height:880}});p.setDefaultTimeout(5000);p.on('pageerror',e=>console.error(e));await p.goto('http://127.0.0.1:8769/');await p.waitForSelector('#list button');const shot=name=>p.screenshot({path:process.env.F+'/'+name+'.png'});
const assert=require("node:assert/strict"),click=s=>p.locator(s).first().click(), go=k=>click('[data-view="'+k+'"]'), count=()=>p.locator('.pick').count(), q=t=>p.fill('#search',t);
const errors=[];p.on("pageerror",e=>errors.push(e.message));
assert.equal(await count(),156);await shot("桌面");for(const [k,n] of Object.entries({matt:39,pot:60,live:8,early:9,rule:24})){await go(k);assert.equal(await count(),n)}
await go('pot');await shot("作者");await click('.minor');await go('matt');await click('.minor');await click('#compare');assert.equal(await p.locator('.compare .block').count(),2);await click('.compare button');assert.equal(await p.locator('.compare .block').count(),1);await click('#close');
await go('all');await q('六线交接');assert.equal(await p.locator('#detail h2').textContent(),'handoff');await click('.star');await click('.pick');await p.reload();await p.waitForSelector('.row');await go('fav');assert.equal(await count(),1);await go('recent');assert.equal(await count(),1);
await go('all');await q('PDF 脚注');assert.ok(await count());await q('noitem_1258');assert.equal(await count(),0);await click('#reset');
await p.selectOption('#status','已接入');assert.equal(await count(),8);await p.selectOption('#category','设计与媒体');assert.equal(await count(),3);await p.selectOption('#stage','U');assert.equal(await count(),2);await click('#reset');
await p.context().grantPermissions(['clipboard-read','clipboard-write']);await click('.sample button');assert.ok((await p.evaluate(()=>navigator.clipboard.readText())).startsWith('$grill-me'));
await go('pot');await click('.sample button');assert.ok((await p.evaluate(()=>navigator.clipboard.readText())).includes('https://github.com/cursor/plugins/blob/'));
for(let k of ['#audit','#open-intake','#history','#inbox']){await click(k);assert.ok(await p.locator('#panel').isVisible());await click('#close')}
await p.waitForTimeout(3000);await go('T');await shot('中途接手');await go('all');await q('tdd');assert.equal(await p.locator('.pick strong').filter({hasText:/^tdd$/}).count(),2);
await q('');const audit=await p.evaluate(()=>{const failures=[];let localLinks=new Set();for(let s of state.skills){detail(s);let el=document.querySelector('article');if(el.scrollWidth>el.clientWidth+2||el.innerText.includes('[object Object]')||!el.querySelector('.sample button')) failures.push(s.title);for(let a of el.querySelectorAll('a'))if(a.href.startsWith(location.origin))localLinks.add(a.href)}return [failures,Array.from(localLinks)]});console.log("detail issues",audit[0],"evidence",audit[1].length);
assert.deepEqual(audit[0],[]);if(p.url().includes(':8769/'))for(let u of audit[1])assert.ok((await p.request.get(u)).ok(),u)
for(let w of [1180,1024,900,768,390,320]){await p.setViewportSize({width:w,height:804});if(w<=850){await click('.pick');if(w===390)await shot('手机详情');await click('#back')}assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),'width '+w)}
await p.setViewportSize({width:390,height:844});await click('#menu');await go('N');await shot('窄屏');await click('.pick');await click('#back');assert.ok(await p.locator('#browse').isVisible());assert.deepEqual(errors,[]);fs.writeFileSync(process.env.F+'/browser-results.json',JSON.stringify({url:p.url(),errors,links:audit[1],checked:156,at:new Date()},null,2));console.log('PASS',p.url())
}finally{await b.close()}})()
JS
