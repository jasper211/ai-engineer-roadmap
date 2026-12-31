'use strict';
let state={materials:[],skills:[],events:[]},selected=null,files=[],lastState='',busy=false;
const $=s=>document.querySelector(s),node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
async function api(path,p){const r=await fetch(path,p?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)}:{});const d=await r.json();if(!r.ok)throw Error(d.error||'请求失败');return d}
const scenes={
  core:['日常常用','grid'],special:['专项能力','box'],alt:['同类备选','compare'],linked:['关联资料','archive'],
 paused:['暂停选型','clock'],pending:['来源待核','search'],installed:['本机已安装','check'],
 all:['全部记录','grid'],recommended:['场景推荐','layers'],fav:['我的收藏','star'],recent:['最近查看','clock'],live:['已接入','check'],
  N:['新建项目','plus'],T:['中途接手','branch'],U:['优化界面','screen'],D:['开发与改造','code'],
  R:['研究与取证','search'],W:['报告与课件','file'],V:['核查与验收','check'],H:['交接与复盘','archive'],
  matt:['Matt Pocock','user'],pot:['pstack','layers'],trial:['试用包','box'],early:['实验区','code'],rule:['工程规则','book']
};
const stages={N:'需求规划',T:'现状诊断',U:'交互设计',D:'工程实施',R:'资料研究',W:'内容交付',V:'质量验证',H:'经验复用'};
const paths={
 grid:'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z',
 star:'m12 2 3 6.6 7 1-5 5 1.2 7-6.2-3.4-6.2 3.4L7 14.6l-5-5 7-1Z',
 clock:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2',
 check:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6',
 plus:'M5 12h14M12 5v14',branch:'M6 3v12m0 0c0-6 12-2 12-9M9 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M21 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 screen:'M3 4h18v13H3ZM8 21h8m-4-4v4M3 8h18',code:'m7 6-6 6 6 6M17 6l6 6-6 6M14 4l-4 16',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
 file:'M5 2h9l5 5v15H5ZM14 2v6h5M9 12h6m-6 4h5',archive:'M3 4h18v5H3ZM5 9v11h14V9m-10 4h6',
 user:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0',
 layers:'m2 7 10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5',
 box:'m3 7 9-5 9 5v10l-9 5-9-5Zm0 0 9 5 9-5m-9 5v10',book:'M12 5C9 3 6 3 2 4v15q5-2 10 1 5-3 10-1V4q-6-1-10 1v15',
 copy:'M9 9h12v12H9ZM5 15H3V3h12v2', arrow:'M5 12h14m-6-6 6 6-6 6',back:'M19 12H5m6-6-6 6 6 6',
 compare:'M3 5h7v14H3ZM14 5h7v14h-7Z',menu:'M3 6h18M3 12h18M3 18h18'
};
function icon(key){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg'),p=document.createElementNS(svg.namespaceURI,'path');
 svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');p.setAttribute('d',paths[key]);svg.append(p);return svg
}
function btn(label,action,key,cls){let b=node('button',label,cls);b.type='button';b.onclick=action;if(key)b.prepend(icon(key));return b}
function section(t,...kids){let el=node('div',undefined,'block');el.append(node('h3',t),...kids);return el}
function read(key){try{let a=JSON.parse(localStorage.getItem('jasper:'+key));return Array.isArray(a)?a:[]}catch{return []}}
function write(key,a){try{localStorage.setItem('jasper:'+key,JSON.stringify(a))}catch{notice('浏览器存储受限，本次选择仅在当前页面保留')}}
let fav=read('fav'),recent=read('recent'),pair=read('pair'),log=read('log'),view='core',rows=[],timer,expanded=false,globalSearch=false,trail=[];
function notice(s){const t=$('#toast');t.textContent=s;clearTimeout(timer);timer=setTimeout(()=>t.textContent='',2900)}
const byId=id=>state.skills.find(s=>s.id===id);
const registered=s=>s.status==='已接入',installed=s=>s.directory.local==='installed', matt=s=>s.id.startsWith('mattpocock-'),pot=s=>s.id.startsWith('pstack-');
const trial=s=>s.status==='备选'&&/试用/.test(s.title),rule=s=>s.body.collection_tag==='工程原则',early=s=>s.body.collection_tag==='开发中';
const name=s=>s.body.slug||(s.id==='mattpocock-grill-me'?'grill-me':s.title);
const author=s=>matt(s)?'Matt Pocock':pot(s)?'pstack':s.category;
const local=s=>installed(s)||s.directory.local==='dependency';
const badge=s=>s.directory.local==='check'?'安装待核':s.directory.local==='dependency'?'已安装依赖':installed(s)?(registered(s)?'已接入':'已安装') :trial(s)?'试用包':early(s)?'开发中':rule(s)?'工程原则':s.status;
const shortName=s=>({'f195164dce0b4047877be0d4d78890c9':'Jev · 资料判断与复核分流','oxr-document-parser-trial-20261210':'OXR · 文档解析','jasper-workflow-trial-v010':'Jasper Workflow · v0.1.0','jasper-workflow-trial-v020':'Jasper Workflow · v0.2.0','report-trial-v07':'Report · v0.7','insurance-illustration-facts-candidate':'保险 PDF 事实抽取 · 复核','archify-3.2.0-track':'Archify · v3.2.0'})[s.id]||name(s);
const tone=s=>local(s)?'tag ok':trial(s)||s.directory.local==='check'?'tag test':'tag';
const tierName=s=>scenes[s.directory.tier][0];
const isTask=()=>Object.hasOwn(stages,view);
const available=s=>['core','special','alt'].includes(s.directory.tier);
const searchAll=()=>globalSearch&&!!$('#search').value.trim();
const tags={
 'grill-me':'明确需求、范围和验收条件','grilling':'分轮追问 · grill-me 的依赖',
 'Impeccable':'检查界面层级、布局、交互与响应式体验','UI UX Pro Max':'选择配色、字体、图表和组件规范',
 'Scrapling':'比较公开网页的采集与字段提取效果','Crawl4AI':'将获准网页整理为可引用的正文',
 'rea-main-skill':'分析已有系统的操作路径与实现依据','jasper-workflow-trial-v020':'识别任务阶段，组织工作流和确认节点',
 'report-trial-v07':'把演示稿与逐字稿整理成管理层报告','insurance-illustration-facts-candidate':'独立复核已有字段、金额、页码和脚注',
 'oxr-document-parser-trial-20261210':'扫描页或复杂表格难读时辅助识别','f195164dce0b4047877be0d4d78890c9':'初筛 U20、U071 资料，标记待复核项'
};
function label(s){return tags[s.id]||tags[name(s)]||s.body.examples||s.body.purpose||s.body.summary}
const curated={
 N:['grill-me','to-questionnaire','grill-with-docs','wayfinder','to-spec','architect','jasper-workflow-trial-v020'],
 T:['how','why','handoff','rea-main-skill','recall','blast-radius','ketchup','jasper-workflow-trial-v020'],
 U:['Impeccable','UI UX Pro Max','prototype','arena','Frontend UI Engineering','Web Design Guidelines','Open Design'],
 D:['architect','wayfinder','to-tickets','Superpowers','tdd','code-review','diagnosing-bugs','Karpathy','REA','React Best'],
 R:['local-ob-insurance-course','insurance-illustration-facts-candidate','oxr-document-parser-trial-20261210','Jev资料判断','Scrapling','Crawl4AI','research','Firecrawl','PDF事实','保险PDF','Last30days','Knowledge Work','Financial Services','Agent Reach','Graphify','Paperless','OpenCLI','Skyvern','Jev','Obscura'],
 W:['report-trial-v07','local-ob-insurance-course','local-rw-macro-research','writing-shape','technical-writing','unslop','Archify','Humanizer','Report Skill','Diagram Design','HyperFrames','OpenMontage','Financial Services'],
 V:['blast-radius','code-review','benchmark-checklist','create-verification-skill','Jev资料判断','Impeccable','PDF事实','保险PDF','OXR','Scrapling','tdd'],
 H:['handoff','retro','correct','automate-me','writing-for-agents','jasper-workflow-trial-v020','Book-to-Skill','AI Memory','AI Agent Book']
};
// Explicit per-record recommendations. Do not infer from names, ranks or installation.
const endorsements={
 N:{
  'mattpocock-grill-me':'项目刚起步时，分轮问清目标、范围和验收标准。',
  'mattpocock-wayfinder':'项目跨多个工作台或会话时，先理清决策顺序和依赖。'
 },
 T:{
  'pstack-how':'接手陌生系统时，从实际入口追踪功能和数据流。',
  'pstack-why':'准备调整旧方案时，从提交与评审记录追溯当初的取舍。',
  'pstack-recall':'恢复搁置的项目时，从指定记录中找出进度和未决事项。'
 },
 U:{
  'cc8ba4323ee64f5fbb6d62b97bc2f8bb':'已有页面需要打磨时，沿实际操作路径检查布局、反馈和窄屏体验。',
  '1fd7eed23a54417b85a1032baa278ca6':'多个工作台风格不一时，先统一排版、图表和组件规范。'
 },
 D:{
  'pstack-architect':'跨模块改造前，先确定调用方式、接口和各工作台的职责。',
  'mattpocock-tdd':'新增功能或修复缺陷时，先用测试描述预期行为，再验证实现。'
 },
 R:{
  'local-ob-insurance-course':'提取 OB 产品小册子、产品手册和保单条款时，先核对已有版本，再按原页整理候选。客户方案系统内单独取字段，沿用该项目的 PDF 工具。',
  'local-rw-macro-research':'做汇率或宏观专题时，先对齐各家机构的预测期限和比较口径，再分析观点为何分叉、哪些条件会改变结论。',
  'f195164dce0b4047877be0d4d78890c9':'资料量大时，先对 U20、U071 的资料分流，标出需要人工复核的部分。',
  'dca6b31a80f84705a2d56b72b0aa294c':'从获准访问的公开网页取证时，可逐项核对标题、日期和正文。',

 },
 W:{
  'local-deck':'会议后需要向管理层讲清方案时，用完整逐字稿制作提案 PPT。需要独立阅读的文字报告时可选 Report。',
  'report-trial-v07':'把演示稿和逐字稿整理成管理层可读的报告时，便于区分事实、建议和待决事项。',
  'pstack-technical-writing':'编写课件配套说明时，可将操作步骤、适用条件和参数参考分开。'
 },
 V:{
  'local-ob-insurance-course':'审核港险培训课件时，按产品代际和算例回查原页、条款、金额与脚注，标清缺件和冲突。独立复核已有字段时，可在专项能力里查找保险 PDF 事实抽取。',
  'pstack-blast-radius':'改动上线前，排查其他交付线、历史任务和重试路径是否受影响。',
  'mattpocock-code-review':'审查改动时，分别核对业务需求和项目工程规范。'
 },
 H:{
  'mattpocock-handoff':'切换任务窗口或模型时，保留进度、版本、证据位置和下一步。',
  'mattpocock-retro':'阶段结束时，找出返工原因和下次可以验证的改进。',
  'pstack-correct':'同类错误反复出现时，将纠错记录转成具体的防错检查。'
 }
};
function visiblePicks(s){
 return isTask()&&!searchAll()?s.picks.filter(k=>k===view):s.picks
}
function pickLabel(k){return scenes[k][0]+'推荐'}
function pickBadge(s,k){
 const tag=node('span',pickLabel(k),'tag endorsed');
 tag.title=endorsements[k][s.id];return tag
}
const ordered=['grill-me','architect','Impeccable','handoff','report-trial-v07','local-ob-insurance-course','jasper-workflow-trial-v020','blast-radius','UI UX Pro Max','wayfinder','Jev资料判断','Scrapling','prototype','arena','to-questionnaire','grill-with-docs','correct','automate-me','benchmark-checklist','tdd','retro'];
function pos(s,a){let i=a.findIndex(k=>k===s.id||k===name(s)||(!matt(s)&&!pot(s)&&s.title.includes(k)));return i<0?999:i}
function classify(s){
 let stagesFor=Object.keys(stages).filter(k=>pos(s,curated[k])<999||k===s.body.stage)
 if(!stagesFor.length)stagesFor=[{'文档与办公':'W','设计与媒体':'U','研究与知识':'R','数据与分析':'R','业务专用':'R'}[s.category]||'D'];
 s.picks=['已取代','来源待核实'].includes(s.status)?[]:Object.keys(endorsements).filter(k=>Object.hasOwn(endorsements[k],s.id));
 s.scenes=[...new Set([...stagesFor,...s.picks])];s.stage=s.body.stage||stagesFor[0]
}
function matches(s,k){
 switch(k){case 'all':return true;case 'recommended':return s.picks.length>0;case 'fav':return fav.includes(s.id);case 'recent':return recent.includes(s.id);
 case 'live':return registered(s);case 'installed':return local(s);case 'matt':return matt(s);case 'pot':return pot(s);
 case 'trial':return trial(s)&&s.directory.tier!=='linked';
 default:return Object.hasOwn(stages,k)?s.scenes.includes(k)&&available(s):s.directory.tier===k}
}
function nav(){
 let n=$('#nav'),scroll=n.scrollTop;n.replaceChildren();
 function group(t,a){if(t)n.append(node('h3',t));for(let k of a){
 const [title,key]=scenes[k];let b=btn(title,()=>choose(k),key);b.dataset.view=k;b.setAttribute('aria-pressed',(searchAll()?'all':view)===k);
 const items=state.skills.filter(s=>matches(s,k));
 const count=node('small',Object.hasOwn(stages,k)?items.filter(s=>s.directory.tier==='core').length:items.length);
 if(Object.hasOwn(stages,k))count.title='默认常用项，展开后共 '+items.length+' 项';
 b.append(count);n.append(b)}}
 group('', ['core','fav','installed','recent']);
 group('按任务找',['N','T','U','D','R','W','V','H']);
 group('分层查阅',['all','special','alt','rule','linked','early','paused','pending']);
 group('专题与来源',['recommended','live','trial','matt','pot']);n.append(node('h3','管理','manage'));
 n.append(btn('素材收件箱',()=>panel('素材收件箱','materials'),'archive'),btn('操作记录',historyView,'clock'),btn('盘点说明',inventory,'book'));n.scrollTop=scroll
}
function choose(k){
 if(location.hash!=='#'+k)history.replaceState(null,'','#'+k);
 view=k;expanded=false;globalSearch=k==="core";trail=[];document.body.classList.remove('menu','show');reset();render(true)}
function reset(){for(let k of ['search','stage','category','status'])$('#'+k).value='';$('#sort').value='priority'}
function toggleFav(s){fav=fav.includes(s.id)?fav.filter(i=>i!==s.id):[s.id,...fav];write('fav',fav);render()}
function star(s){
 let on=fav.includes(s.id),b=btn('',()=>toggleFav(s),'star','star');b.setAttribute('aria-pressed',on);b.title=(on?'取消收藏 ':'收藏 ')+name(s);b.setAttribute('aria-label',b.title);return b
}
function follow(s){
 trail.push({id:selected,scroll:$('#detail').scrollTop});
 openSkill(s)
}
function previous(){
 const prev=trail.pop();
 selected=prev.id;render();$('#detail').scrollTop=prev.scroll;
 $('#detail h2')?.focus({preventScroll:true})
}
function openSkill(s){
 selected=s.id;recent=[s.id,...recent.filter(i=>i!==s.id)].slice(0,30);write('recent',recent);
 document.body.classList.add('show');render();$('#detail').scrollTop=0;
 if(trail.length)$('#detail h2').focus({preventScroll:true});else if(matchMedia('(max-width:850px)').matches)$('#back').focus();else $('#list [aria-current=true]')?.focus({preventScroll:true});
}
function render(top=false){
 const val=k=>$('#'+k).value,term=val('search').trim().toLowerCase(),tokens=term.split(/\s+/),cat=val('category'),st=val('status'),phase=val('stage');
 if(top||trail.some(p=>!byId(p.id))||!byId(selected))trail=[];
 const wide=searchAll();
 const priority=s=>{
  if(view==='core'&&!wide)return s.picks.length?Object.keys(stages).indexOf(s.picks[0])*10+Object.keys(endorsements[s.picks[0]]).indexOf(s.id):100+pos(s,ordered);
  if(wide||view==='all'||isTask()&&!visiblePicks(s).length){
   let i=['core','special','alt','rule','linked','early','paused','pending'].indexOf(s.directory.tier);
   return i*2000+pos(s,curated[view]||ordered)
  }
  const [k]=visiblePicks(s);
  if(k&&Object.hasOwn(stages,view))return -100+Object.keys(endorsements[k]).indexOf(s.id);
  if(view==='recommended'&&k)return Object.keys(stages).indexOf(k)*10+Object.keys(endorsements[k]).indexOf(s.id);
  return Math.min(pos(s,curated[view]||ordered),installed(s)?100:trial(s)?130:early(s)||rule(s)?700:s.status==='已取代'?900:300);
 };
 const score=s=>!term?0:s.id==='local-ob-insurance-course'&&/产品册子|产品小册子|产品手册|保单条款|ob入库/.test(term)&&!/独立复核/.test(term)?0:name(s).toLowerCase()===term||s.directory.entry===term?0:name(s).toLowerCase().includes(term)?1:tokens.every(t=>(s.title+label(s)).toLowerCase().includes(t))?2:3;
 rows=state.skills.filter(s=>(wide||matches(s,view))&&(!cat||cat===s.category)&&(!phase||phase===s.stage)&&(!st||(st==='入口'?local(s):st==='check'?s.directory.local==='check':!local(s)&&s.status===st||st==='已接入'&&registered(s)))&&tokens.every(t=>t==='已安装'?local(s):t==='已接入'?registered(s):t==='推荐'||t==='场景推荐'?visiblePicks(s).length>0:s.searchable.includes(t)));
 const scope=$('#scope');scope.replaceChildren();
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
 rows.sort((a,b)=>val('sort')==='name'?name(a).localeCompare(name(b),'zh'):val('sort')==='recent'?b.updated.localeCompare(a.updated):
 score(a)-score(b)||(view==='recent'?recent.indexOf(a.id)-recent.indexOf(b.id):priority(a)-priority(b))||name(a).localeCompare(name(b),'zh'));
 nav();$('#count').textContent=rows.length+' 项';$('#heading').textContent=wide?'全库搜索':scenes[view][0];$('#search').placeholder=globalSearch||view==='all'?'搜索全库，如「六线交接」「PDF 脚注」':'搜索'+scenes[view][0]+'中的名称或用途';$('#inbox').textContent='素材收件箱 · '+state.materials.length;
 $('#compare').lastChild.textContent='对比'+(pair.length?' ('+pair.length+')':'');
 let list=$('#list'),y=list.scrollTop;list.replaceChildren();
 if(!rows.length)trail=[];
 if(!trail.length&&(top||!rows.some(s=>s.id===selected)))selected=rows[0]?.id;
 if(!rows.length){
 let msg=!term&&!phase&&!st&&!cat?({fav:'点名称旁的星标，把常用能力留在这里。',recent:'打开详情后，这里会保留最近 30 项。'})[view]:'';
 list.append(node('p',msg||'本组没有符合条件的条目。','empty'),btn('查看全部能力',()=>choose('all')));document.body.classList.remove('show')
 }
 const frag=document.createDocumentFragment();
 for(const s of rows){
 let r=node('div',undefined,'row'+(selected===s.id?' selected':'')),b=btn('',()=>{trail=[];openSkill(s)},null,'pick');
 b.setAttribute('aria-current',s.id===selected);let line=node('div',undefined,'line');b.title=s.title;line.append(node('strong',shortName(s)),node('span',badge(s),tone(s)));
 const meta=node('div',undefined,'pickMeta');
 meta.append(node('small',author(s)+'  /  '+stages[s.stage]));
 if((wide||view==='all'||view==='fav'||view==='recent'||isTask()||view==='matt'||view==='pot')&&s.directory.tier!=='core')meta.append(node('span',tierName(s),'tierText'));
 for(const k of visiblePicks(s))meta.append(pickBadge(s,k));
 b.append(line,node('span',s.body.label||label(s),'one'),meta);
 r.append(b,star(s));frag.append(r)
 }
 list.append(frag);list.scrollTop=top?0:y;detail(byId(selected));if(top)$('#detail').scrollTop=0
}
const texts={
 'oxr-document-parser-trial-20261210':'$oxr-document-parser 先检查样本是否适合外部解析。仅输出页码、金额、脚注和漏项的核查计划，未经我确认不要上传材料。',
 'grill-me':'$grill-me 我准备优化六线内容交付总控台。先核对现状，分轮问清总控与子工作台的职责、保留项和验收标准。先不改代码。',
 'Impeccable':'$impeccable 审阅 U20 客户话术工作台。按选择月份、查证据、改话术、退回复核走一遍，按影响排序列出界面问题，先不改代码。',
 'UI UX Pro Max':'$ui-ux-pro-max 为六线工作台设计统一的表格、筛选和状态规范，给出窄屏与键盘操作建议。',
 'Crawl4AI':'$crawl4ai-local 用我指定的公开网页对照提取正文，保留原网址、采集时间和失败原因。',
 'Scrapling':'$scrapling-official 用指定的 U20 公开网页作小样，核对标题、日期和正文漏项。遇到访问限制停止，保留结果。',
 'rea-main-skill':'$reverse-engineer-anything 只读梳理我的工作台从选择交付线到查看成果的操作流程，区分观察结果和推断。',
 'archify-3.2.0-track':'$archify 将六线总控与子工作台的职责画成关系图，未核对的连接单列。',
 'f195164dce0b4047877be0d4d78890c9':'$jev-evidence-triage 先核对 U071 公开资料的调用条件。按文件类型分流并保留原文索引和人工复核清单，外部调用前确认。'
};
const receipts={'4d7f391eb3a4410ca48f90fd18fcfacd':'firecrawl-u071-20261014/原件验证结果.html','oxr-document-parser-trial-20261210':'oxr-trial-20261210/index.html','f195164dce0b4047877be0d4d78890c9':'jev-real-batch-20261023/验证报告.html','dca6b31a80f84705a2d56b72b0aa294c':'scrapling-u20-20261204/验证报告.html'};
function example(s){
 if(s.id==='local-ob-insurance-course'&&installed(s)&&['V','W'].includes(view)&&!searchAll()&&s.body.course_example)return s.body.course_example;
 if(trial(s)&&s.id==='insurance-illustration-facts-candidate')return s.body.examples;
 if(s.directory.local==='dependency')return texts['grill-me'];
 if(s.directory.local==='check'&&registered(s))return '请只读核查「'+s.title+'」的本机入口、路径与登记信息，先不要重新安装或执行。';
 if(installed(s))return texts[name(s)]||texts[s.id]||s.body.examples;
 if(trial(s))return '请先检查「'+s.title+'」试用包的版本和依赖，基于我提供的样本给出验证方案，保留证据。暂不安装、不改现有项目。';
 return '请评估「'+s.title+'」所需的依赖、限制与验证办法，暂不安装或执行。\n'+(s.body.slug?s.body.examples:label(s))+(s.body.source_url?.startsWith('https://')?'\n来源 '+s.body.source_url:'')
}
function format(v){return typeof v==='object'?JSON.stringify(v,null,2):String(v??'')}
function facts(obj,labels){
 const dl=node('dl');for(const [k,v] of Object.entries(labels))if(obj[k])dl.append(node('dt',v),node('dd',format(obj[k])));return dl
}
function link(url,title){
 const a=node('a',title);
 try{
 const u=new URL(url,location.href);
 if(u.hostname==='127.0.0.1'&&u.pathname.startsWith('/evidence/'))a.href=u.pathname+u.search+u.hash;
 else if(u.protocol==='https:')a.href=u.href;else return node('code',url);
 a.target='_blank';a.rel='noopener noreferrer';a.append(icon('arrow'));return a
 }catch{return node('code',url)}
}
function panel(title,id='other'){
 $('#panel-title').textContent=title;for(const el of document.querySelectorAll('#panel>section'))el.hidden=el.id!==id;
 $('#other').replaceChildren();$('#panel').showModal();$('#panel').scrollTop=0;return $('#other')
}
function inventory(){
 const a=panel('工作台盘点'),count=k=>state.skills.filter(s=>matches(s,k)).length;
 a.append(section('日常查找',node('p','全库 '+count('all')+' 条。日常常用 '+count('core')+' 项，含 '+count('recommended')+' 项场景推荐。任务目录默认先展示常用，可展开专项和备选。历史版本、依赖和核查材料可从对应主条目或关联资料打开。')),
 section('本机安装核对',node('p','读取 ~/.codex/skills 与 ~/.agents/skills 一级目录的 SKILL.md，核对名称和登记路径。找到 '+state.inventory.count+' 个入口，匹配目录 '+count('installed')+' 项，含依赖 '+state.skills.filter(s=>s.directory.local==='dependency').length+' 项。另有 '+state.skills.filter(s=>s.directory.local==='check').length+' 项安装待核。'),
 node('p','尚未匹配独立目录条目  '+(state.inventory.others.join('、')||'无'))),
 section('接入与验证',node('p','工作台有 '+count('live')+' 条已接入记录。安装仅核对本地文件，未测试调用、账号或外部服务。场景推荐与安装状态分开标记。')),
 section('个人记录',node('p','收藏、最近查看、对比和复制记录仅保存在当前浏览器。复制指令不会执行任务。')))
}
function historyView(){
 let el=panel('操作记录','events'),e=$('#events');e.replaceChildren(node('h3','本浏览器最近复制 · 不代表执行'));
 if(!log.length)e.append(node('p','还没有复制记录。'));
 for(let x of log)e.append(node('p',new Date(x.time).toLocaleString()+' · '+x.action+' · '+(byId(x.id)?.title||x.id)));
 e.append(node('h3','工作台记录 · 最近 100 条'));
 for(let x of state.events)e.append(node('p',new Date(x.created).toLocaleString()+' · '+x.action+' · '+(byId(x.skill_id)?.title||x.skill_id)))
}
function compare(){
 let a=panel('能力对比 · 最多 3 项'),grid=node('div',undefined,'compare');
 if(!pair.length)a.append(node('p','请先在详情中选择「加入对比」。可跨任务、跨作者选择。'));
 for(const k of pair){
 let s=byId(k);if(!s)continue;
 let col=section(s.title,node('span',badge(s),tone(s)),facts({...s.body,status:local(s)?badge(s)+' · 原登记 '+s.status:s.status,scenario:s.picks.map(j=>pickLabel(j)+' · '+endorsements[j][s.id]).join('\n')},{scenario:'场景推荐',status:'登记状态',purpose:'适用场景',examples:'示例',inputs_outputs:'输入与输出',limitations:'限制',compatibility:'适配',validation_scope:'验证范围'}));
 col.append(btn('移出对比',()=>{togglePair(s);compare()}));grid.append(col)
 }
 a.append(grid)
}
function togglePair(s){
 if(pair.includes(s.id))pair=pair.filter(i=>i!==s.id);
 else if(pair.length>=3){notice('已选 3 项，请先在对比中移出一项');return}
 else pair.push(s.id);
 write('pair',pair);render()
}
function detail(s){
 const d=$('#detail');d.replaceChildren();
 if(!s){d.append(node('p','选择一项查看用途、示例和验证情况。','empty'));return}
 const b=s.body,back=btn('返回目录',()=>{document.body.classList.remove('show');$('#list [aria-current=true]')?.focus()},'back');back.id='back';
 const top=node('div',undefined,'line'),comp=btn(pair.includes(s.id)?'移出对比':'加入对比',()=>togglePair(s),'compare','minor');comp.setAttribute('aria-pressed',pair.includes(s.id));
 top.append(node('span',badge(s),tone(s)),node('small',author(s)),comp);
 if(trail.length)d.append(btn('返回 '+name(byId(trail.at(-1).id)),previous,'back','parentBack'));
 else d.append(back);
 d.append(top,node('h2',name(s)),node('p',b.slug?b.label+'。'+b.examples:b.summary,'lead'));
 d.querySelector('h2').tabIndex=-1;
 const m=s.directory,other=state.skills.filter(x=>x.directory.parent===s.id&&!trail.some(p=>p.id===x.id)).sort((a,b)=>b.id.localeCompare(a.id));
 const peers=state.skills.filter(x=>!trail.some(p=>p.id===x.id)&&(x.id===m.related||x.directory.related===s.id));
 const group=node('div',undefined,'relation');
 if(m.parent&&byId(m.parent)&&!trail.some(p=>p.id===m.parent))group.append(btn('查看主项 · '+name(byId(m.parent)),()=>follow(byId(m.parent)),'arrow'));
 if(other.length){
  const fold=node('details');fold.append(node('summary',(['report-trial-v07','jasper-workflow-trial-v020'].includes(s.id)?'历史版本':'关联资料与依赖')+' · '+other.length));
  for(const x of other)fold.append(btn(x.directory.role+'　'+name(x),()=>follow(x),'arrow'));
  group.append(fold)
 }
 if(peers.length){
  const fold=node('details');fold.append(node('summary','同类备选 · '+peers.length));
  for(const x of peers)fold.append(btn(author(x)+' · '+name(x),()=>follow(x),'arrow'));
  group.append(fold)
 }
 const scenesBar=node('div',undefined,'scenes');for(let k of s.scenes)scenesBar.append(btn(scenes[k][0],()=>choose(k)));
 d.append(scenesBar);
 for(const k of visiblePicks(s)){
  const reason=node('p',undefined,'pickReason');
  reason.append(pickBadge(s,k),node('span',endorsements[k][s.id]));d.append(reason)
 }
 if(s.id==='local-ob-insurance-course'){
  const fold=node('details');fold.append(node('summary','需要识别或独立复核时'));
  for(const [id,title] of [['oxr-document-parser-trial-20261210','扫描页难读 · OXR'],['insurance-illustration-facts-candidate','复核已有字段 · 保险 PDF 试用包']]){
   if(byId(id)&&!trail.some(p=>p.id===id))fold.append(btn(title,()=>follow(byId(id)),'arrow'));
  }
  group.append(fold)
 }
 if(group.childNodes.length)d.append(group);
 if(m.tier!=='core'&&m.reason)d.append(node('p',tierName(s)+' · '+m.reason,'tierNote'));
 const sample=node('div',undefined,'sample'),prompt=example(s),action=m.local==='dependency'?'复制主项调用示例':installed(s)?'复制调用示例':trial(s)?'复制试用请求':'复制评估请求';
 let copy=btn(action,async()=>{
 try{await navigator.clipboard.writeText(prompt);notice('已复制，可粘贴到任务窗口');log=[{time:Date.now(),action,id:s.id},...log].slice(0,30);write('log',log)}
 catch{const selection=window.getSelection();selection.selectAllChildren(sample.querySelector('p'));notice('已选中文字，请手动复制')}
 },'copy','primary');
 sample.append(node('h3',local(s)?'在任务窗口使用':trial(s)?'试用前检查':'先评估适用性'),node('p',prompt.split('\n来源 ')[0]),copy);
 if(prompt.includes('\n来源 '))sample.append(node('small','复制时附来源链接'));
 d.append(sample);
 const links=node('div',undefined,'links');
 if(b.source_url&&b.installation_result?.method!=='登记既有本机安装')links.append(link(b.source_url,b.installation_result?.new_window_verified?'查看安装与调用验证':b.source_url.includes('/evidence/')?'查看试用与证据':b.source_url.includes('github.com')?'GitHub 来源':'查看来源'));
 if(s.id==='jasper-workflow-trial-v020'&&b.package_url){
  const download=node('a','下载 v0.2.0 试用包');
  download.href='/uploads/jasper-workflow-v0.2.0.zip';download.download='jasper-workflow-v0.2.0.zip';links.append(download)
 }
 if(receipts[s.id])links.append(link('/evidence/'+receipts[s.id],'查看验证报告'));
 if(s.id==='mattpocock-grill-me')links.append(link('https://github.com/mattpocock/skills/blob/'+b.revision+'/skills/productivity/grill-me/SKILL.md','已登记版本'));
 d.append(links);
 const localNote=installed(s)&&registered(s)&&b.installation_result?.new_window_verified?b.validation_scope:local(s)&&b.installation_result?.method==='登记既有本机安装'?'已安装并收录。'+b.validation_scope:m.local==='check'?'未匹配到唯一的本机入口，请复查路径与文件名。':local(s)?(m.local==='dependency'?'配套依赖已安装，使用 grill-me 调用。':registered(s)?'已安装，已有工作台接入记录。':'已安装，待材料复测。')+' 本次仅核对入口文件。':s.status;
 d.append(section('使用与核查',facts({directory:tierName(s),status:localNote,path:m.path,io:b.inputs_outputs,limit:b.limitations,fit:b.compatibility},{directory:'所在分层',status:'当前状态',path:'本机入口',io:b.slug?'建议交付':'输入输出',limit:'使用边界',fit:'适配说明'})));
 if(!b.slug)d.append(facts(b,{purpose:'适用场景',workflow:'工作流程',...(b.examples===prompt?{}:{examples:'原始示例'})}));
 const tech=node('details');tech.append(node('summary','版本、依赖与验证凭据'),facts({orig:s.status,desc:b.installation_status},{orig:'原始登记',desc:'登记说明'}),facts(b,{recommendation_priority:'推荐优先级',kind:'资源类型',maintenance:'维护情况',permission_risk:'执行风险',classification_reason:'分类依据',verified_at:'核验日期',validation_scope:'验证范围',installation_result:'接入记录',superseded:'取代记录',recommendation:'收录建议',verification:'核验结论',dependencies:'依赖费用',license:'许可证',tags:'标签',revision:'分析版本',skill_path:'入口路径',evidence:'分析依据'}));d.append(tech);
 const events=state.events.filter(e=>e.skill_id===s.id);
 if(events.length){let history=node('details');history.append(node('summary','近期操作记录 · '+events.length),...events.map(e=>node('p',new Date(e.created).toLocaleString()+' · '+e.action)));d.append(history)}
const actions=node('div',undefined,'actions');if(s.status==='已确认 · 待执行'){const b=node('button','撤回接入请求');b.onclick=()=>act(s.id,'withdraw');actions.append(b)}else if(!m.local&&['备选','接入失败'].includes(s.status)&&s.body.install_ready){const b=node('button',s.body.install_ready?'确认接入…':'尚未具备安装条件','primary');b.disabled=!s.body.install_ready;b.onclick=()=>{const area=$('#confirm-body');area.replaceChildren(node('p',s.title),node('p','来源：'+s.body.source_url),node('p','版本：'+s.body.revision),node('p','路径：'+s.body.skill_path),node('p','范围：当前用户的 Codex Skill 库'));$('#confirm-error').textContent='';$('#approve').onclick=async()=>{try{await act(s.id,'approve');$('#confirm').close()}catch(e){$('#confirm-error').textContent=e.message}};$('#confirm').showModal()};actions.append(b)}d.append(actions);if(!m.local&&s.body.install_ready&&s.status==='备选')d.append(node('p','收录不等于安装。可在聊天中指定此项目，进行依赖检查与样本验证。','action-note'))}
async function act(id,action){await api('/api/action',{id,action});await refresh(true)}
function addFiles(list){for(const f of list){if(!['image/png','image/jpeg','image/webp'].includes(f.type)||f.size>8*1024*1024){$('#message').textContent='仅支持 8 MB 以内的 PNG、JPEG、WebP。';continue}if(files.length>=8){$('#message').textContent='每次最多 8 张图片。';break}files.push(f)}showFiles()}
function showFiles(){$('#files').replaceChildren();files.forEach((f,i)=>{const r=node('div'),b=node('button','移除');b.type='button';b.onclick=()=>{files.splice(i,1);showFiles()};r.append(node('span',f.name),b);$('#files').append(r)})}
$('#images').onchange=e=>{addFiles([...e.target.files]);e.target.value=''};$('#paste').onpaste=e=>{e.preventDefault();addFiles([...e.clipboardData.files])};
function encode(f){return new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve({name:f.name,data:reader.result.split(',')[1]});reader.onerror=reject;reader.readAsDataURL(f)})}
$('#intake').onsubmit=async e=>{e.preventDefault();if(busy)return;busy=true;$('#save').disabled=true;try{const result=await api('/api/intake',{links:$('#links').value,note:$('#note').value,images:await Promise.all(files.map(encode))});$('#message').textContent=`已保存 ${result.result.filter(x=>!x.duplicate).length} 项，已有 ${result.result.filter(x=>x.duplicate).length} 项。请在聊天中让我分析收件箱。`;$('#links').value='';files=[];showFiles();await refresh(true)}catch(err){$('#message').textContent=err.message}finally{busy=false;$('#save').disabled=false}};
function inbox(){
 let el=$('#materials');el.replaceChildren(node('p',state.materials.length+' 项素材'));
 for(const m of state.materials){
 let row=node('div',undefined,'material');
 row.append(node('span',m.status,'tag'));

 if(m.kind==='image'){let a=node('a','查看原始图片');a.href='/uploads/'+encodeURIComponent(m.source);a.target='_blank';a.rel='noopener';row.append(a)}
 else row.append(link(m.source,m.source));
 row.append(node('p',m.note||'未填写说明'),node('small','素材 ID '+m.id));el.append(row)
 }
}
function opts(id,items){
 const el=$(id),val=el.value;el.replaceChildren(el.options[0]);for(let [v,t] of items)el.add(new Option(t,v));el.value=val;if(el.selectedIndex<0)el.selectedIndex=0
}
async function refresh(force=false){
 if(refresh.lock&&!force)return;refresh.lock=true;
 try{
 const data=await api('/api/state'),raw=JSON.stringify(data);
 if(force||lastState!==raw){
 if(!data.inventory)throw Error('等待新版目录服务');
 state=data;
 for(let s of state.skills){
 classify(s);s.searchable=JSON.stringify([s.title,shortName(s),s.id,s.category,s.body,tierName(s),s.directory.entry,local(s)?'已安装':'',s.picks.map(pickLabel),author(s),badge(s),label(s),example(s),s.scenes.map(k=>scenes[k][0]),s.id==='mattpocock-handoff'?'六线交接 跨模型交接 项目交接':'',s.id==='insurance-illustration-facts-candidate'?'PDF脚注 计划书复核 保险条款':'' ,stages[s.stage]]).toLowerCase()
 }
 pair=pair.filter(byId).slice(0,3);
 opts('#category',[...new Set([...data.categories,...state.skills.map(s=>s.category)])].map(v=>[v,v]));
 opts('#status',[...new Set(['入口','已接入','备选','工具备选','参考资料',...state.skills.some(s=>s.directory.local==='check')?['check']:[],...state.skills.map(s=>s.status)])].map(v=>[v,v==='入口'?'本机已安装':v==='check'?'安装待核':v]));
 inbox();render();lastState=raw
 }
 if($('#connection').textContent!=='本机已连接')$('#connection').textContent='本机已连接';
 $('#connection').className='online'
 }catch(err){console.error(err);$('#connection').className='';$('#connection').textContent='连接异常 · 5 秒后重试'}
 finally{refresh.lock=false}
}
opts('#stage',Object.entries(stages));
$('#approve').type='button';$('#cancel').onclick=()=>$('#confirm').close();
$('#compare').prepend(icon('compare'));$('#compare').onclick=compare;
$('#reset').onclick=()=>choose(view);
$('#menu').prepend(icon('menu'));$('#menu').onclick=()=>document.body.classList.toggle('menu');
$('#open-intake').prepend(icon('plus'));$('#open-intake').onclick=()=>{panel('添加素材','intake-panel');$('#links').focus()};
$('#close').onclick=()=>$('#panel').close();
$('.search').prepend(icon('search'));
for(let k of ['category','status','stage','search','sort'])$('#'+k).addEventListener('input',()=>render(true));
document.addEventListener('keydown',e=>{
 if($('dialog[open]')||e.target.matches('input,select,textarea,[contenteditable]'))return;
 if(e.key==='Escape'){if(trail.length)previous();else document.body.classList.remove('menu','show')}
 if(e.key==='/'&&!e.metaKey&&!e.ctrlKey){e.preventDefault();document.body.classList.remove('menu','show');$('#search').focus()}
});
$('#audit').onclick=inventory;$('#history').onclick=historyView;$('#inbox').onclick=()=>panel('素材收件箱','materials');
document.addEventListener('click',e=>{if(!e.target.closest('#menu,nav'))document.body.classList.remove('menu')});
const hashKey=()=>Object.hasOwn(scenes,location.hash.slice(1))?location.hash.slice(1):'core';
view=hashKey();globalSearch=view==='core';
window.addEventListener('hashchange',()=>choose(hashKey()));
refresh();setInterval(refresh,5000);
