from pathlib import Path
import json
f=Path('scripts/check.cjs');s=f.read_text().replace('删并|','正文收束于此|管理层正文末页|首列逐字对应|首列严格对应|本次申报七要素|删并|')
s=s.replace("if(d.mode==='executive'&&(d.edition", """if(d.mode==='executive'&&d.intent==='approval'&&!d.pages.some(p=>p.blocks.some(b=>b.decision)))fail('审批正文缺决策模块')
 if(d.mode==='executive'&&(d.edition""");f.write_text(s)
f=Path('scripts/quality.cjs');s=f.read_text().replace(" need(d.pages.some(p=>p.blocks.some(b=>b.decision)),'正文缺决策模块')",""" need(['assessment','approval'].includes(d.intent),'请先区分对标评估和正式申报')
 need(has(d,'title subject type recipient')&&has(d.pages[0],'lead'),'缺首页判断或读者')
 if(d.intent==='assessment'){
  need(d.pages.some(p=>p.blocks.some(b=>b.scene)),'对标正文缺业务场景')
  need(!/本次仅批准|提请批准|本次仅请批|分项授权审议稿/.test(JSON.stringify(d.pages.map(({evidence,...p})=>p))),'对标稿含审批请求，核查用途')
 }""").replace("if(b.graph){","if(b.scene)need(has(b.scene,'situation before after impact'),'场景信息不全')\n   if(b.graph){")
f.write_text(s)
f=Path('scripts/filing.cjs');s=f.read_text().replace(" a+='<p>'+e(p.lead)",""" if(i>0&&p.question)a+='<h1 class="question">'+e(p.question)+'</h1>'
 a+='<p class="lead">'+e(p.lead)""").replace(" if(b.graph)",""" if(b.scene)a+='<figure class="scene"><figcaption>'+e(b.scene.situation)+'</figcaption><dl>'+Object.entries({before:'现在',after:'建议做法',impact:'实际影响'}).map(([k,v])=>'<dt>'+v+'</dt><dd>'+e(b.scene[k])+'</dd>').join('')+'</dl></figure>'
 if(b.graph)""").replace("ask:'本次授权'", "ask:d.intent==='approval'?'本次授权':'下一步'").replace("return '<section><main>'","return '<section class=\"'+(i<mainCount?'reader':'supplement')+'\"><main>'").replace("+(i+1)+' / '+d.pages.length", "+(i<mainCount?'正文 '+(i+1)+' / '+mainCount:'附录 '+(i-mainCount+1)+' / '+d.appendix.length)").replace("+(i+1)+'</b>'","+(i<mainCount?i+1:i-mainCount+1)+'</b>'").replace("+ (i+1)+'</b>'","+(i<mainCount?i+1:i-mainCount+1)+'</b>'")
f.write_text(s)
f=Path('scripts/render.cjs');f.write_text("for(const r of require('./readability.cjs')(JSON.parse(require('fs').readFileSync(process.argv[2],'utf8')))) if(r.notes.length)console.warn('复读提示',r.page,r.notes)\n"+f.read_text())
f=Path('examples/filing.json');d=json.loads(f.read_text());d.update(intent='assessment',subject='准时交付增加了，值得扩大试点吗？',type='业务评估')
p=d['pages'][0];p['lead']='建议再观察一期。两期各交付 20 份，按时完成的份数从 14 增至 18。团队有没有靠加班赶上进度，现有记录看不出来。'
b,c=p['blocks'];b.pop('graph');b.update(heading='编辑和复核人要多做什么？',text='下期继续用原有台账，按同一任务编号记录工作量。',scene=dict(situation='假设一份简报退回修改，当天按时发出。',before='台账显示按时交付，看不出补改花了多久。',after='编辑记录修改时间，复核人记录复查时间。',impact='运营负责人能看出准时交付是否挤占其他任务的时间。'))
c['heading']='什么时候再讨论扩围？';c['decision']['ask']='建议运营负责人安排一次跟踪，暂缓扩大范围。'
p['evidence'].append(dict(claim='返工场景',status='模拟',basis='解释工时缺口',source='假设示例',values=[],anchor='退回修改',limit='不代表实际发生',scope='示意'))
f.write_text(json.dumps(d,ensure_ascii=False,indent=2))
f=Path('scripts/test.cjs');s=f.read_text().replace('d.pages[0].blocks[0].graph.upper','d.appendix[0].blocks[1].graph.upper');f.write_text(s)
