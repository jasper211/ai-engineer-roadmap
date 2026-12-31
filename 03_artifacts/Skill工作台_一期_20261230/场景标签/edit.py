from pathlib import Path
p=Path('app.js')
s=p.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub("all:['全部能力','grid'],","all:['全部能力','grid'],recommended:['场景推荐','layers'],")
sub('const ordered=',"""// Explicit per-record recommendations. Do not infer from names, ranks or installation.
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
  'f195164dce0b4047877be0d4d78890c9':'资料量大时，先对 U20、U071 的资料分流，标出需要人工复核的部分。',
  'dca6b31a80f84705a2d56b72b0aa294c':'从获准访问的公开网页取证时，可逐项核对标题、日期和正文。',
  'oxr-document-parser-trial-20261210':'遇到复杂 PDF 表格时，可辅助识别，再对照原页核查金额、脚注和漏项。'
 },
 W:{
  'report-trial-v07':'把演示稿和逐字稿整理成管理层可读的报告时，便于区分事实、建议和待决事项。',
  'pstack-technical-writing':'编写课件配套说明时，可将操作步骤、适用条件和参数参考分开。'
 },
 V:{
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
 return Object.hasOwn(stages,view)?s.picks.filter(k=>k===view):s.picks
}
function pickLabel(k){return scenes[k][0]+'推荐'}
function pickBadge(s,k){
 const tag=node('span',pickLabel(k),'tag endorsed');
 tag.title=endorsements[k][s.id];return tag
}
const ordered=""")
sub("s.scenes=stagesFor;", """s.picks=['已取代','来源待核实'].includes(s.status)?[]:Object.keys(endorsements).filter(k=>Object.hasOwn(endorsements[k],s.id));
 s.scenes=[...new Set([...stagesFor,...s.picks])];""")
sub("case 'all':return true;", "case 'all':return true;case 'recommended':return s.picks.length>0;")
sub("['all','live','fav','recent']","['all','recommended','live','fav','recent']")
sub('const priority=s=>Math.min(','''const priority=s=>{
  const [k]=visiblePicks(s);
  if(k&&Object.hasOwn(stages,view))return -100+Object.keys(endorsements[k]).indexOf(s.id);
  if(view==='recommended'&&k)return Object.keys(stages).indexOf(k)*10+Object.keys(endorsements[k]).indexOf(s.id);
  return Math.min(''')
sub("?900:300);","?900:300);\n };")
sub("tokens.every(t=>s.searchable.includes(t))","tokens.every(t=>t==='推荐'||t==='场景推荐'?visiblePicks(s).length>0:s.searchable.includes(t))")
sub("b.append(line,node('span',s.body.label||label(s),'one'),node('small',author(s)+'  /  '+stages[s.stage]));","""const meta=node('div',undefined,'pickMeta');
 meta.append(node('small',author(s)+'  /  '+stages[s.stage]));
 for(const k of visiblePicks(s))meta.append(pickBadge(s,k));
 b.append(line,node('span',s.body.label||label(s),'one'),meta);""")
sub("facts({...s.body,status:s.status},{status:'登记状态'", "facts({...s.body,status:s.status,scenario:s.picks.map(j=>pickLabel(j)+' · '+endorsements[j][s.id]).join('\\n')},{scenario:'场景推荐',status:'登记状态'")
sub("d.append(scenesBar);","""d.append(scenesBar);
 for(const k of visiblePicks(s)){
  const reason=node('p',undefined,'pickReason');
  reason.append(pickBadge(s,k),node('span',endorsements[k][s.id]));d.append(reason)
 }""")
sub("s.title,s.id,s.category,s.body,author(s)","s.title,s.id,s.category,s.body,s.picks.map(pickLabel),author(s)")
p.write_text(s)
