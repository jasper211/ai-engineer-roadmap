from pathlib import Path
p=Path('index.html')
p.write_text(p.read_text().replace('id="heading">全部能力','id="heading">日常常用').replace('搜索名称或任务，如「六线 交接」「PDF 脚注」','搜索全库，如「六线交接」「PDF 脚注」').replace('</select></div></section>','</select></div><div id="scope"></div></section>'))
p=Path('app.js')
s=p.read_text()
def rep(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
def sub(a,b,t):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+t+s[j:]
rep("all:['全部能力'", """core:['日常常用','grid'],special:['专项能力','box'],alt:['同类备选','compare'],linked:['关联资料','archive'],
 paused:['暂停选型','clock'],pending:['来源待核','search'],installed:['本机已安装','check'],
 all:['全部记录'""")
rep("early:['开发中','code'],rule:['工程原则','book']","early:['实验区','code'],rule:['工程规则','book']")
rep("view='all',rows=[],timer;","view='core',rows=[],timer,expanded=false,globalSearch=false,trail=[];")
rep("const installed=s=>s.status==='已接入'", "const registered=s=>s.status==='已接入',installed=s=>s.directory.local==='installed'")
sub('const local=s=>','const tags=',"""const local=s=>installed(s)||s.directory.local==='dependency';
const badge=s=>s.directory.local==='check'?'安装待核':s.directory.local==='dependency'?'已安装依赖':installed(s)?(registered(s)?'已接入':'已安装') :trial(s)?'试用包':early(s)?'开发中':rule(s)?'工程原则':s.status;
const tone=s=>local(s)?'tag ok':trial(s)||s.directory.local==='check'?'tag test':'tag';
const tierName=s=>scenes[s.directory.tier][0];
const isTask=()=>Object.hasOwn(stages,view);
const available=s=>['core','special','alt'].includes(s.directory.tier);
const searchAll=()=>globalSearch&&!!$('#search').value.trim();
""")
rep('return Object.hasOwn(stages,view)?s.picks','return isTask()&&!searchAll()?s.picks')
rep("case 'live':return installed(s);","case 'live':return registered(s);case 'installed':return local(s);")
rep("case 'trial':return trial(s);case 'rule':return rule(s);case 'early':return early(s);default:return s.scenes.includes(k)","""case 'trial':return trial(s)&&s.directory.tier!=='linked';
 default:return Object.hasOwn(stages,k)?s.scenes.includes(k)&&available(s):s.directory.tier===k""")
rep("let n=$('#nav');n.replaceChildren();","let n=$('#nav'),scroll=n.scrollTop;n.replaceChildren();")
rep("b.setAttribute('aria-pressed',view===k)","b.setAttribute('aria-pressed',(searchAll()?'all':view)===k)")
sub(" group('按任务找'", " n.append(btn('素材收件箱'", """ group('', ['core','fav','installed','recent']);
 group('按任务找',['N','T','U','D','R','W','V','H']);
 group('分层查阅',['all','special','alt','rule','linked','early','paused','pending']);
 group('专题与来源',['recommended','live','trial','matt','pot']);n.append(node('h3','管理','manage'));
""")
rep("inventory,'book'))","inventory,'book'));n.scrollTop=scroll")
rep('view=k;document.body','view=k;expanded=false;globalSearch=k==="core";trail=[];document.body')
rep('function openSkill(s){',"""function follow(s){
 trail.push({id:selected,scroll:$('#detail').scrollTop});
 openSkill(s)
}
function previous(){
 const prev=trail.pop();
 selected=prev.id;render();$('#detail').scrollTop=prev.scroll;
 $('#detail h2')?.focus({preventScroll:true})
}
function openSkill(s){""")
rep("if(matchMedia('(max-width:850px)').matches)","if(trail.length)$('#detail h2').focus({preventScroll:true});else if(matchMedia('(max-width:850px)').matches)")
rep(" const priority=s=>{",""" if(top||trail.some(p=>!byId(p.id))||!byId(selected))trail=[];
 const wide=searchAll();
 const priority=s=>{
  if(view==='core'&&!wide)return s.picks.length?Object.keys(stages).indexOf(s.picks[0])*10+Object.keys(endorsements[s.picks[0]]).indexOf(s.id):100+pos(s,ordered);
  if(wide||view==='all'||isTask()&&!visiblePicks(s).length){
   let i=['core','special','alt','rule','linked','early','paused','pending'].indexOf(s.directory.tier);
   return i*2000+pos(s,curated[view]||ordered)
  }""")
rep("rows=state.skills.filter(s=>matches(s,view)", "rows=state.skills.filter(s=>(wide||matches(s,view))")
rep("st==='入口'?local(s):s.status===st","st==='入口'?local(s):st==='check'?s.directory.local==='check':!local(s)&&s.status===st||st==='已接入'&&registered(s)")
rep(' rows.sort(', """ const scope=$('#scope');scope.replaceChildren();
 if(isTask()&&!wide&&!term&&!st&&!cat&&!phase){
  const main=rows.filter(s=>s.directory.tier==='core'),n=rows.length-main.length;
  if(n)scope.append(node('small',main.length+' 项常用'),btn(expanded?'只看常用':'另看 '+n+' 项专项与备选',()=>{expanded=!expanded;render(true)}));
  if(!expanded)rows=main;
 }else if(term&&view!=='all'){
  scope.append(node('small',wide?'已搜索全库':'仅搜当前目录'),btn(wide?'仅搜'+scenes[view][0]:'搜索全库',()=>{globalSearch=!globalSearch;render(true)}))
 }else if(view==='installed'){
  scope.append(node('small','含配套依赖，调用情况见详情'),btn('核对范围',inventory))
 }else if(view==='core'&&!st&&!cat&&!phase){
  const n=rows.filter(s=>s.picks.length).length;
  scope.append(node('small',n+' 项场景推荐 · '+(rows.length-n)+' 项常用补充'),btn('只看推荐',()=>choose('recommended')))
 }
 rows.sort(""")
rep("$('#heading').textContent=scenes[view][0]", "$('#heading').textContent=wide?'全库搜索':scenes[view][0];$('#search').placeholder=globalSearch||view==='all'?'搜索全库，如「六线交接」「PDF 脚注」':'搜索'+scenes[view][0]+'中的名称或用途'")
rep("if(top||!rows.some(s=>s.id===selected))","if(!trail.length&&(top||!rows.some(s=>s.id===selected)))")
rep("()=>openSkill(s),null,'pick'","()=>{trail=[];openSkill(s)},null,'pick'")
rep("meta.append(node('small',author(s)+'  /  '+stages[s.stage]));", """meta.append(node('small',author(s)+'  /  '+stages[s.stage]));
 if((wide||view==='all'||view==='fav'||view==='recent'||isTask()||view==='matt'||view==='pot')&&s.directory.tier!=='core')meta.append(node('span',tierName(s),'tierText'));""")
rep("'grill-me':'$grill-me", """'oxr-document-parser-trial-20261210':'$oxr-document-parser 先检查样本是否适合外部解析。仅输出页码、金额、脚注和漏项的核查计划，未经我确认不要上传材料。',
 'grill-me':'$grill-me""")
rep(' if(installed(s))return texts',""" if(s.directory.local==='dependency')return texts['grill-me'];
 if(installed(s))return texts""")
sub(" const a=panel('工作台盘点", "function historyView", """ const a=panel('工作台盘点'),count=k=>state.skills.filter(s=>matches(s,k)).length;
 a.append(section('日常查找',node('p','全库 '+count('all')+' 条。日常常用 '+count('core')+' 项，含 '+count('recommended')+' 项场景推荐。任务目录默认先展示常用，可展开专项和备选。历史版本、依赖和核查材料可从对应主条目或关联资料打开。')),
 section('本机安装核对',node('p','读取 ~/.codex/skills 与 ~/.agents/skills 一级目录的 SKILL.md，核对名称和登记路径。找到 '+state.inventory.count+' 个入口，匹配目录 '+count('installed')+' 项，含依赖 '+state.skills.filter(s=>s.directory.local==='dependency').length+' 项。另有 '+state.skills.filter(s=>s.directory.local==='check').length+' 项安装待核。'),
 node('p','尚未匹配独立目录条目  '+(state.inventory.others.join('、')||'无'))),
 section('接入与验证',node('p','工作台有 '+count('live')+' 条已接入记录。安装仅核对本地文件，未测试调用、账号或外部服务。场景推荐与安装状态分开标记。')),
 section('个人记录',node('p','收藏、最近查看、对比和复制记录仅保存在当前浏览器。复制指令不会执行任务。')))
}
""")
rep("const b=s.body,back=", "const b=s.body,back=")
rep(" d.append(back,top,node('h2'", """ if(trail.length)d.append(btn('返回 '+name(byId(trail.at(-1).id)),previous,'back','parentBack'));
 else d.append(back);
 d.append(top,node('h2'""")
rep(" const scenesBar=node", """ d.querySelector('h2').tabIndex=-1;
 const m=s.directory,other=state.skills.filter(x=>x.directory.parent===s.id).sort((a,b)=>b.id.localeCompare(a.id));
 const peers=state.skills.filter(x=>x.id===m.related||x.directory.related===s.id);
 const group=node('div',undefined,'relation');
 if(m.parent&&byId(m.parent))group.append(btn('查看主项 · '+name(byId(m.parent)),()=>follow(byId(m.parent)),'arrow'));
 if(other.length){
  const fold=node('details');fold.append(node('summary',(s.id==='report-trial-v07'?'历史版本':'关联资料与依赖')+' · '+other.length));
  for(const x of other)fold.append(btn(x.directory.role+'　'+name(x),()=>follow(x),'arrow'));
  group.append(fold)
 }
 if(peers.length){
  const fold=node('details');fold.append(node('summary','同类备选 · '+peers.length));
  for(const x of peers)fold.append(btn(author(x)+' · '+name(x),()=>follow(x),'arrow'));
  group.append(fold)
 }
 const scenesBar=node""")
rep(' const sample=node', """ if(group.childNodes.length)d.append(group);
 if(m.tier!=='core'&&m.reason)d.append(node('p',tierName(s)+' · '+m.reason,'tierNote'));
 const sample=node""")
rep("action=installed(s)?", "action=m.local==='dependency'?'复制主项调用示例':installed(s)?")
rep("node('h3',installed(s)?","node('h3',local(s)?")
sub(" const note=local(s)?", " if(!b.slug)", """ const localNote=m.local==='check'?'未匹配到唯一的本机入口，请复查路径与文件名。':local(s)?(m.local==='dependency'?'配套依赖已安装，使用 grill-me 调用。':registered(s)?'已安装，已有工作台接入记录。':'已安装，待材料复测。')+' 本次仅核对入口文件。':s.status;
 d.append(section('使用与核查',facts({directory:tierName(s),status:localNote,path:m.path,io:b.inputs_outputs,limit:b.limitations,fit:b.compatibility},{directory:'所在分层',status:'当前状态',path:'本机入口',io:b.slug?'建议交付':'输入输出',limit:'使用边界',fit:'适配说明'})));
""")
rep("node('summary','版本、依赖与验证凭据'),facts(b", "node('summary','版本、依赖与验证凭据'),facts({orig:s.status,desc:b.installation_status},{orig:'原始登记',desc:'登记说明'}),facts(b")
rep("else if(['备选','接入失败']", "else if(!m.local&&['备选','接入失败']")
rep("if(s.body.install_ready&&s.status==='备选')","if(!m.local&&s.body.install_ready&&s.status==='备选')")
rep("s.title,s.id,s.category,s.body,", "s.title,s.id,s.category,s.body,tierName(s),s.directory.entry,local(s)?'已安装':'',")
rep("['已接入','备选','工具备选','参考资料','入口',", "['入口','已接入','备选','工具备选','参考资料',...state.skills.some(s=>s.directory.local==='check')?['check']:[],")
rep("v==='入口'?'本地有入口':v","v==='入口'?'本机已安装':v==='check'?'安装待核':v")
rep("$('#reset').onclick=()=>choose('all');","$('#reset').onclick=()=>choose(view);")
rep("if(e.key==='Escape')document.body.classList.remove('menu','show');","if(e.key==='Escape'){if(trail.length)previous();else document.body.classList.remove('menu','show')}")
rep("location.hash.slice(1):'all';","location.hash.slice(1):'core';")
rep("view=hashKey();","view=hashKey();globalSearch=view==='core';")
p.write_text(s)
