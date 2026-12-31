from pathlib import Path
p=Path("index.html")
s=p.read_text().replace('<span id="connection"', '<div class="utility"><button id="audit">盘点说明</button><button id="history">操作记录</button><button id="inbox">素材收件箱</button></div><span id="connection"').replace('六线交接','六线 交接')
p.write_text(s)
p=Path('app.js')
s=p.read_text().replace("group('管理',[]);","n.append(node('h3','管理','manage'));").replace("function choose(k){view=k;", """function choose(k){
 if(location.hash!=='#'+k)history.replaceState(null,'','#'+k);
 view=k;""").replace("const prompt=example(s)","const prompt=example(s)").replace("node('p',prompt),copy","node('p',prompt.split('\\n来源 ')[0]),copy").replace("d.append(sample);","""if(prompt.includes('\\n来源 '))sample.append(node('small','复制时附来源链接'));
 d.append(sample);""").replace("b.slug?b.label+' · '+b.examples:b.summary","b.slug?b.label+' · '+b.examples:b.summary").replace("return '请先评估「'+s.title+'」能否用于以下任务，列出依赖、限制与验证办法，暂不安装或执行。\\n'+(s.body.slug?s.body.examples:label(s))+'\\n来源 '+s.body.source_url","""return '请评估「'+s.title+'」所需的依赖、限制与验证办法，暂不安装或执行。\\n'+(s.body.slug?s.body.examples:label(s))+(s.body.source_url?.startsWith('https://')?'\\n来源 '+s.body.source_url:'')""").replace("refresh();setInterval", """$('#audit').onclick=inventory;$('#history').onclick=historyView;$('#inbox').onclick=()=>panel('素材收件箱','materials');
document.addEventListener('click',e=>{if(!e.target.closest('#menu,nav'))document.body.classList.remove('menu')});
const hashKey=()=>Object.hasOwn(scenes,location.hash.slice(1))?location.hash.slice(1):'all';
view=hashKey();
window.addEventListener('hashchange',()=>choose(hashKey()));
refresh();setInterval""").replace("if(m.kind==='image')","if(m.kind==='image')").replace("$('#heading').textContent=scenes[view][0];","$('#heading').textContent=scenes[view][0];$('#inbox').textContent='素材收件箱 · '+state.materials.length;").replace("if(!s){d.append","if(!s){d.append")
s=s.replace("node('p',b.slug?b.label+' · '+b.examples:b.summary,'lead')","node('p',b.slug?b.label+'。'+b.examples:b.summary,'lead')")
s=s.replace("handleDummy","").replace("selected=s.id;recent", "selected=s.id;recent")
s=s.replace("function classify(s){","""function classify(s){""").replace("s.title,s.id,s.category,s.body,author(s),badge(s),label(s),example(s),s.scenes.map(k=>scenes[k][0])","s.title,s.id,s.category,s.body,author(s),badge(s),label(s),example(s),s.scenes.map(k=>scenes[k][0]),s.id==='mattpocock-handoff'?'六线交接 跨模型交接 项目交接':'',s.id==='insurance-illustration-facts-candidate'?'PDF脚注 计划书抽取 保险条款 保单条款 产品小册子':'',stages[s.stage]")
s=s.replace("s.body.slug?b.label", "s.body.slug?b.label")
s=s.replace("if(s.id==='mattpocock-grill-me')links.append", "if(s.id==='mattpocock-grill-me')links.append")
s=s.replace("if(s.id==='mattpocock-grill-me')links.append(link","if(s.id==='mattpocock-grill-me')links.append(link")
p.write_text(s)
