const fs=require('fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
const port=process.argv[2]||'18779', base='http://127.0.0.1:'+port+'/', notes={},errors=[];
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
try{
const p=await b.newPage({viewport:{width:1380,height:880}});p.setDefaultTimeout(3500);p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
const count=()=>p.locator('.pick').count(),click=s=>p.locator(s).first().click(),go=k=>click('[data-view="'+k+'"]'),q=t=>p.fill('#search',t),shot=name=>p.screenshot({path:name+'.png'}),txt=s=>p.locator(s).first().innerText();
await p.goto(base);await p.waitForSelector('.pick');assert.equal(await count(),32);await shot('常用');
notes.home=await txt('#scope');notes.inventory=await p.evaluate(()=>state.inventory);
for(const [k,n] of Object.entries({all:156,core:32,recommended:19,special:34,alt:28,rule:24,linked:13,early:9,paused:14,pending:2,installed:10,live:8,matt:39,pot:60})){await go(k);notes[k]=await count();assert.equal(notes[k],n,k)}
for(const k of 'NTUDRWVH'){await go(k);notes[k]=[await count()];assert.ok(notes[k][0]>0);assert.equal(await p.locator('.pick .endorsed').count(),k==='T'||k==='R'||k==='H'?3:2);if(await p.locator('#scope button').count()){await click('#scope button');notes[k].push(await count());assert.ok(notes[k][1]>notes[k][0]);await click('#scope button')}}
await go('core');await q('OXR');assert.match(await txt('article h2'),/OXR/);assert.match(await txt('.sample p'),/\$oxr-document-parser/);assert.equal(await txt('article .tag'),'已安装');await shot('安装核对');await click('.star');await click('.pick');await click('.minor');await q('grill-me');await click('.minor');await click('#compare');assert.equal(await p.locator('.compare .block').count(),2);await click('#close');
await p.reload();await p.waitForSelector('.row');await go('fav');assert.equal(await count(),1);await go('recent');assert.equal(await count(),1);
await go('core');await q('grilling');assert.equal(await txt('article h2'),'grilling');await click('.relation button');assert.equal(await txt('article h2'),'grill-me');await click('.parentBack');assert.equal(await txt('article h2'),'grilling');
await q('report-trial-v07');await click('.relation summary');assert.equal(await p.locator('.relation button').count(),6);await shot('历史版本');await click('.relation button');assert.match(await txt('article h2'),/0.6/);await click('.parentBack');assert.match(await txt('article h2'),/0.7/);
await q('tdd');assert.equal(await p.locator('.pick strong').filter({hasText:/^tdd$/}).count(),2);await q('六线交接');assert.equal(await txt('article h2'),'handoff');await q('PDF 脚注');assert.ok(await count());await q('not_found_123');assert.equal(await count(),0);await click('#reset');
await go('all');await p.selectOption('#status','入口');assert.equal(await count(),10);await p.selectOption('#status','已接入');assert.equal(await count(),8);await click('#reset');
for(let k of ['#audit','#open-intake','#history','#inbox']){await click(k);assert.ok(await p.locator('#panel').isVisible());await click('#close')}
const audit=await p.evaluate(()=>{const failures=[],links=new Set();for(let s of state.skills){detail(s);let el=document.querySelector('article');if(el.scrollWidth>el.clientWidth+2||el.innerText.includes('[object Object]')||!el.querySelector('.sample button')) failures.push(s.title);for(let a of el.querySelectorAll('a'))if(a.href.startsWith(location.origin))links.add(a.href)}return [failures,Array.from(links)]});notes.links=audit[1];assert.deepEqual(audit[0],[]);if(port==='8769')for(const u of audit[1])assert.ok((await p.request.get(u)).ok(),u);
await go('core');for(let w of [1180,1024,900,768,390,320]){await p.setViewportSize({width:w,height:804});if(w<=850){await click('.pick');if(w===390)await shot('手机详情');await click('#back')}assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),'width '+w)}
await p.setViewportSize({width:390,height:844});await click('#menu');await go('R');await shot('手机场景');await click('.pick');await click('#back');
assert.deepEqual(errors,[]);console.log(notes);fs.writeFileSync('checks-'+port+'.json',JSON.stringify(notes,null,2))
}finally{console.log(errors);await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
