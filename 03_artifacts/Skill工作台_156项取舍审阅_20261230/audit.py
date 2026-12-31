from pathlib import Path
from collections import Counter
import json,os,hashlib,sqlite3,csv,html
S=Path(os.environ['S']); F=Path(os.environ['F'])
db=sqlite3.connect((S/'data/library.sqlite3').as_uri()+'?mode=ro',uri=True)
rows=[(k,t,st,json.loads(b)) for k,t,st,b in db.execute('select id,title,status,body from skills order by rowid')]
assert len(rows)==156
catalog=json.loads((F.parent/'catalog.json').read_text())
src=sum([json.loads(f.read_text()) for f in F.parent.glob('src*.json')],[])
assert len({x['sha'] for x in src})==len(src)==len(catalog)==99
tags=[x[2] for x in json.loads((F/'checks.json').read_text()) if x[0]=='recommended'][0]
assert len(tags)==19
assert all((Path(b['installation_result']['installed_path'])/'SKILL.md').exists() for k,t,s,b in rows if s=='已接入')
for i in (50,68):
 k=rows[i-1][0]; b=(Path.home()/'.codex/skills'/catalog[k]['slug']/'SKILL.md').read_bytes()
 assert hashlib.sha1(('blob %d\0'%len(b)).encode()+b).hexdigest()==next(x['sha'] for x in src if x['path']==catalog[k]['skill_path'])
assert len(set(hashlib.sha256(f.read_bytes()).hexdigest() for f in (S/'data/evidence').glob('report-v*/report-trial/SKILL.md')))==7
recs={50,91,107,156,143,43,44,97,84,30,45,49,57,153,101,61,69,79,103}
assert Counter(rows[i-1][3].get('slug') or ('grill-me' if i==50 else rows[i-1][1]) for i in recs)==Counter(tags)
dec={}
def mark(cat,nums,group,why):
 for i in nums:
  assert i not in dec,i
  dec[i]=(cat,group,why)
mark('主入口',sorted(recs),'八场景推荐','保留已选推荐。推荐仅说明用途，是否已接入看登记状态。')
mark('主入口',[4,7,34],'已有专项能力','已接入且有独立用途。保留原验证范围，不因有替代工具直接卸载。')
mark('主入口',[47],'保险 PDF 事实抽取','保留字段、原文、页码、脚注和复核记录。OXR 只辅助识别。')
mark('主入口',[58],'项目工作流','保留统一工作流试用入口，按需采用其他方法。尚未正式安装。')
mark('主入口',[77,86,88,94,98,99,100,105],'补足常用步骤','对应原型、业务问卷、任务拆解、模型指引、方案对比、方法沉淀、性能核查或项目验收。仅列候选。')
mark('归入详情',[6],'Archify → 034','已取代的旧版。仅保留历史验证、差异与回退依据。')
mark('归入详情',range(51,57),'Report → 057','旧试用版本放入 0.7 的版本历史。保留样稿与差异，未证明新版覆盖全部旧能力。')
mark('归入详情',[25],'Crawl4AI → 007','升级跟踪记录。保留版本差异，不将候选版显示为已安装。')
mark('归入详情',[28,29],'Jev → 030','服务说明和配置备忘分别放入依赖与文档，保留原有来源。')
mark('归入详情',[46,48],'保险 PDF → 047','分别是计划书核验和条款、手册扩展样本。保留原件索引、使用限制和复核结论。')
mark('归入详情',[68],'grill-me → 050','实际被调用的依赖。保留本地文件、原名和独立搜索，不重复安装。')
mark('规则库',range(119,143),'pstack 工程原则','放入可展开的工程原则清单。保留原始引用和搜索，不当作 24 个日常任务入口。')
mark('待核来源',[1,21],'线索区','缺少可核定的原始出处或身份对应，移出可选清单，保留来源线索。')
mark('实验区',[i for i,(_,_,_,b) in enumerate(rows,1) if b.get('collection_tag')=='开发中'],'Matt 开发中','上游快照位于 in-progress 目录，保留探索价值，不作为默认方案。')
mark('暂停选型',[2,3],'REA 仓库维护','维护 REA 自身的发布日志或工具接口时再启用。使用 REA 分析业务项目不需要这两个维护入口。')
mark('暂停选型',[10,11,13,16],'平行平台','等出现独立桌面、代理运行、远程开发或记忆管理的明确缺口再评估。暂不再建一套工作环境。')
mark('暂停选型',[66,74,114],'特定环境','分别依赖 Claude Code 钩子、特定 TS 迁移或 Grok Bot。对应环境进入项目再看。')
mark('暂停选型',[104,112,149],'形式化验证','出现明确的并发正确性、形式模型或证明维护任务再评估。常规工作台验收先用专项回归。')
mark('暂停选型',[111],'视频追进度','当前需要的是记录视频、课件与报告，聊天进度视频优先级低。')
mark('暂停选型',[115],'注释专项','不将清理注释设为常规动作，先由代码审查判断是否保留业务理由。')
def alt(nums,group,why):mark('相近备选',nums,group,why)
alt([151],'测试 → 084','Matt tdd 覆盖开发与修复。仅需低成本缺陷回归时再选 pstack tdd，同名需带作者。')
alt([71],'实施 → 070','已有规格和配套工单时才用 implement-spec。单项工单或规格优先 implement。')
alt([90,102],'上一条讲清楚 → 102','共用一个“换种说法”入口。默认用 bro 的通俗解释，依赖项目术语时再用 wait-what。')
alt([41,155],'文案润色 → 二选一','都处理机械表达。用同一份中文内部稿比对，保留数字、限制和原话者胜出。未实测，不默认串行改两次。')
alt([8,35],'界面审查 → 043','优先已接入的 Impeccable。只有需要额外的可访问性检查或组件工程核查时再打开。')
alt([42],'画图 → 034','结构关系图首选现有 Archify，另需刊物风格时再比较。')
alt([38,39],'工程约束 → 规则库','简化改动、复用和验证适合并入项目规范。与 pstack 部分原则交叉，不必三套同时触发。')
alt([24,59,106,117,118],'流程选择 → 058','统一从 Jasper Workflow 试用入口评估任务。作者内导航、完整开发流程与特殊作业按需参考，不能假定等效。')
alt([67],'需求澄清 → 050','有写术语表、决策记录的要求再用，内部还需 grilling 与 domain-modeling。')
alt([62],'架构 → 097','默认先明确调用和边界，只有要深入模块接口和可测试性时再补充。')
alt([144],'复盘 → 079 / 103','单次对话转技能修订时用 reflect。常规复盘先找原因，反复出错再做防错。')
alt([40,108],'沟通约定','结果前置和开工复述可写入沟通偏好，无需每次手选。')
alt([147,23],'提示词优化','一次性描述任务可用 sharpen，批量管理模板和对照实验才考虑独立工具。')
alt([19,20,22],'网页取证 → 007 / 045','已有两种采集入口。固定站点、多步交互、官方附件获取失败时分别保留替代路径。不可替代原文核验。')
alt([26,33],'热点发现','限定近 30 天做专题研究与跨渠道扩展有交叉。按时间窗、渠道缺口二选一，不作权威原件。')
extra={
 4:'面向获准的软件行为研究。与阅读已有源码、跟踪业务链路的 how 有区分。',
 7:'优先做一般网页正文整理，保留本地 HTTP 实测边界。',45:'用于需控制页面提取和对照样本的任务。和 Crawl4AI 有交叉，未证明可互相全面替代。',
 30:'资料分类和人工复核分流。不能替代 PDF 识别或事实核对。',49:'本地有入口，库中仍为工具备选。复杂表格识别后回到原页核对。',43:'打磨已有页面和交互状态。',44:'确定跨工作台的设计规则，与已有页面审查分工。',50:'显式入口。grilling 为配套执行依赖，两个文件都要留。',57:'默认展示 0.7 试用版，旧版本保留用于对照与回退。',61:'按需求和规范审查变更，与 blast-radius 的跨模块影响排查互补。',84:'默认开发测试入口。与 pstack 同名，安装前应核查入口冲突。',85:'用于持续学习一个概念，和 pstack 的系统讲解分开命名。',152:'用 how 和 why 讲解现有系统。与 Matt 的学习任务名称相同，职责不同。',98:'同一题比较不同方案。swarm 可以分拆不同子任务。',150:'不同工作并行后汇总。有真实分工才选，不默认触发。',79:'复盘本次工程环境和过程，区别于针对反复错误的 correct。',103:'针对反复出现的错误提出结构性防错。',69:'形成下一窗口可使用的交接材料。recall 侧重恢复先前上下文。',22:'保留 U071 原始 PDF 取回案例，作为失败时的备选。账号与成本另核。',100:'限性能基准与测量可信度，业务交付需另设验收。',105:'设计项目专项验收路径，区别于只做性能检查。',15:'学习资料，放入参考书架即可。',18:'金融顾问工作方法仅供本地化参考，不直接照搬境外口径。',5:'视频制作工具，与 HTML 视频渲染分工不同。',32:'适合已有 HTML 课件的确定性渲染。',70:'作为通用实施入口，配套完整规格与工单时可改选 implement-spec。'}
for i,(k,t,st,b) in enumerate(rows,1):
 if i not in dec:mark('按需查阅',[i],'专项工具或资料','保留检索，遇到对应专项需求时再评估。')
 if i in extra:dec[i]=(*dec[i][:2],extra[i])
assert len(dec)==156
counts=Counter(v[0] for v in dec.values())
print(counts)
for i in range(1,157):
 if dec[i][0]=='按需查阅':print(i,rows[i-1][1][:28])
assert all(dec[i][0]=='主入口' for i,(_,_,s,_) in enumerate(rows,1) if s=='已接入')
def note(i,why):dec[i]=(*dec[i][:2],why)
for i,why in {
77:'六线工作台先走通一条交互，再决定是否进入开发。',
86:'向业务人员收集非技术输入，便于分发和汇总。',
88:'把已明确的需求拆成可交接、可验收的任务。',
94:'统一跨模型调用的说明和边界，适合试用包移交。',
99:'从重复任务中提炼可复用流程，成熟后再封装。',
91:'跨工作台改造先决定推进顺序和分期。',
97:'明确总控台与子工作台的接口和职责边界。',
101:'共享月份、状态、导航变更前，核对受影响的子工作台。',
107:'项目接手时先定位入口、调用路径和当前行为。',
156:'设计决策追溯。与 how 分开，分别解释原因与实现。',
143:'重新进入旧项目时恢复前情。需要主动移交则用 handoff。',
153:'写技术说明、接口或操作文档。业务报告交给 Report。',
10:'当前以 Codex 和已有工作台为主，需独立桌面时再评估。',
11:'已有任务编排方向。需要独立运行的代理框架时再评估。',
13:'有明确云端到本机的协作需求再评估。',
16:'先用现有经验引擎和项目交接。出现跨工具记忆缺口时再评估。',
66:'仅在 Claude Code 需要 Git 钩子时重看。',74:'专门用于 TypeScript 测试迁移，对应迁移启动时重看。',
114:'仅在需要开发 Grok Bot 面板时重看。',59:'只在 Matt 技能集内部选工具时再使用。',117:'只在 pstack 内部查找帮助时再使用。',
24:'完整软件开发周期可单独评估，不与 Jasper 默认流程叠加。',118:'仅工程任务需要 pstack 编排时选用。',106:'定制某一项工程工作法时选用。',
19:'固定站点重复读取再评估。',20:'多步筛选、翻页或下载需要交互时再评估。',26:'优先用于跨渠道发现线索，结论仍需原始来源。',33:'需要近 30 天专题回顾时选择，结论仍需原始来源。',
41:'与 pstack unslop 用同一份中文稿比对。优先检验数字、条件、归因是否原样保留。',155:'适合压缩空话，与 Humanizer 对测，不默认连改两遍。',90:'需要结合项目词汇换个讲法时用。默认入口可与 bro 共用。',102:'建议作为“换种说法”的首选。先讲白话，必要时再补项目术语。',
8:'需要追加可访问性、表单及焦点专项检查时选用。',35:'需要补齐组件状态、响应式布局和工程规范时选用。'
}.items():note(i,why)
out=[]
for i,(k,t,st,b) in enumerate(rows,1):
 c,g,w=dec[i]
 out.append([f'{i:03}',t,st,'是' if i in recs else '否',c,g,b.get('label') or b['summary'],w,k,''])
head=['序号','条目','工作台登记','原场景推荐','建议去向','关联分组','登记用途或摘要','取舍依据','工作台 ID','我的意见']
stem='156项取舍审阅'
with open(stem+'.csv','w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(head);writer.writerows(out)
with open(stem+'.csv',encoding='utf-8-sig') as f:
 d=list(csv.reader(f));assert d[1:]==out and len({r[-2] for r in out})==156
esc=html.escape
parts=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skill 工作台 · 156 项取舍审阅</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f3;color:#172d32;font:15px/1.6 system-ui,sans-serif}main{max-width:1350px;margin:auto;padding:35px 4vw}h1{font-size:clamp(24px,3vw,36px);line-height:1.3;margin:12px 0}p{margin:8px 0}small,.note{font-size:13px;color:#526466}
nav{display:flex;gap:7px;flex-wrap:wrap;margin:20px 0 10px}button,input,a{font:inherit;color:inherit}input,button{background:white;border:1px solid #cad4d2;border-radius:7px;padding:8px 12px}button{cursor:pointer}button[aria-pressed=true]{color:white;background:#12584f}button:hover{border-color:#12584f}input{width:min(100%,460px);margin-right:12px}a{color:#12584f;float:right}table{width:100%;table-layout:fixed;border-collapse:collapse;text-align:left;margin:18px 0;background:white}td,th{padding:13px;vertical-align:top;overflow-wrap:anywhere;border-bottom:1px solid #d8e1de}th{font-size:13px;background:#e6ece8;position:sticky;top:0}td small{display:block;margin-top:4px}strong{color:#10574c}tr[data-c="暂停选型"] strong,tr[data-c="待核来源"] strong{color:#944421}tr:hover{background:#f9faf6}#total{white-space:nowrap}
@media(max-width:760px){thead{display:none}tr:not([hidden]){display:block;padding:12px;border-bottom:1px solid #cad4d2}td{display:block;border:0;padding:3px}td small{display:inline;margin-left:6px}a{float:none;display:block}input{margin-bottom:6px}}
</style><main><a href="156项取舍审阅.csv" download>下载 CSV 填写意见</a><small>JASPER　/　SKILL 工作台　·　2026.12.30　·　只读建议</small>
<h1>156 条记录，建议常用区展示 32 项</h1>
<p>优先显示原有 19 个场景推荐，其余 13 项作补充。已接入的 8 项全部保留。候选、试用和已接入沿用工作台登记，建议去向尚未执行。</p>
<p>先折叠 13 条关联记录和 24 条工程原则。14 条暂缓评估，2 条待核来源。搜索可跨分组查找，先点“全部”可搜全库。</p>
<p class="note">依据为本地登记、Matt 与 pstack 的 99 个入口文件标识及部分本地文件。功能相近按任务与输入输出判断，未逐项运行对测。箭头指向本表序号，原始 ID 见 CSV。OXR 本地有调用入口，登记仍属工具备选。</p><nav>''']
for c,n in [('全部',156),*[(c,counts[c]) for c in ['主入口','归入详情','规则库','相近备选','暂停选型','待核来源','实验区','按需查阅']]]:
 parts.append(f'<button data-c="{c}" aria-pressed="{str(c=="全部").lower()}">{c}　{n}</button>')
parts.append('''</nav><input type=search aria-label="搜索条目" placeholder="名称、用途、序号或取舍依据"><span id="total" aria-live="polite">156 项</span><table><thead><tr><th style="width:31%">条目 / 原登记</th><th style="width:19%">建议去向 / 分组</th><th style="width:21%">用途或登记摘要</th><th>取舍依据</th></tr></thead><tbody>''')
for r in out:
 i,t,st,rec,c,g,p,w,k,_=map(esc,r)
 parts.append(f'<tr data-c="{c}"><td><b>{i}　{t}</b><small>{st}{" · 场景推荐" if rec=="是" else ""}</small></td><td><strong>{c}</strong><small>{g}</small></td><td>{p}</td><td>{w}</td></tr>')
parts.append('''</tbody></table></main><script>
const btns=[...document.querySelectorAll("button")],rs=[...document.querySelectorAll("tbody tr")],q=document.querySelector("input");let cat="全部";
function apply(){let n=0;for(let r of rs){r.hidden=!(cat==="全部"||r.dataset.c===cat)||!r.textContent.toLowerCase().includes(q.value.trim().toLowerCase());if(!r.hidden)n++}document.querySelector("#total").textContent=n+" 项"+(n?"":"，可切换到全部或清空搜索");}
for(let b of btns)b.onclick=()=>{cat=b.dataset.c;for(let x of btns)x.setAttribute("aria-pressed",String(x===b));apply()};q.oninput=apply;
</script></html>''')
Path(stem+'.html').write_text(''.join(parts))
print('Verified',len(out),'records',counts)
