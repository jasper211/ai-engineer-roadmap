from pathlib import Path
import json,os,sqlite3,sys,hashlib,datetime,collections
F=Path(__file__).resolve().parent
S=Path(os.environ['S']).resolve()
source=sum([json.loads(f.read_text()) for f in F.glob('src*.json')],[])
entries={(('mattpocock' if i<39 else 'pstack'),name):(stage,label,example) for i,line in enumerate((F/'notes.txt').read_text().splitlines()) for name,stage,label,example in [line.split(' ',3)]}
stages=dict(N='需求与规划',T='接手与诊断',U='原型与设计',D='架构与实现',R='研究与取证',W='内容与输出',V='验证与审查',H='交接与复盘')
pairs=dict(N='项目想法与约束 → 澄清结果和待决问题',T='指定记录与现有实现 → 现状说明与待核事项',U='使用路径与备选方案 → 交互样稿或对比依据',D='工作范围与接口约束 → 设计或实施步骤',R='研究问题与原始资料 → 可追溯的研究笔记',W='已授权的素材 → 编辑稿或文档结构',V='改动与验收目标 → 核查记录和缺口',H='指定会话与成果 → 移交或复用材料')
risks={'arena':'原流程需要并行生成与汇总，先核对模型、开销和工作副本。','recall':'仅使用本人明确指定的历史记录，不扫描其他会话。','benchmark-checklist':'适用于性能测量，业务完整性和内容质量需另设验收。','to-spec':'原流程会发布到任务平台，试用只拟草稿。','wayfinder':'原流程依赖任务平台。先用本地草稿，不创建远程工单。','grilling':'本机已作为 grill-me 依赖放置，候选版本未另安装。','handoff':'交接前删除密钥与客户信息，保留原件索引，不自动发送。','correct':'需限定历史记录与代码改动范围，规则变更另行确认。','automate-me':'限制输入为授权的脱敏记录，生成的规则需独立审阅。','unslop':'润色不验证事实，需另行核对数字与引用。','make-bot-ui':'依赖外部机器人与 Webhook，不提交任何密钥。'}
assert len(entries)==len(source)==99
items={}
for x in source:
 name=x['path'].split('/')[-2]
 matt=x['repository_full_name'].startswith('matt')
 group='mattpocock' if matt else 'pstack'
 sid=group+'-'+name
 assert sid not in items and 'name: '+name in x['brief'] and (not matt or x['expected']==x['sha'])
 stage,label,ex=entries[group,name]
 author='Matt Pocock' if matt else 'pstack'
 tag='开发中' if '/in-progress/' in x['path'] else '工程原则' if name.startswith('principle-') else '辅助依赖' if name=='grilling' else '专题工具' if '/misc/' in x['path'] else '常规技能'
 path=x['path']
 ref=x['ref']
 url='https://github.com/'+x['repository_full_name']+'/blob/'+ref+'/'+path
 caution=risks.get(name,'')+('开发中，行为可能变化。' if tag=='开发中' else '配套方法，独立入口适用性待核。' if tag=='工程原则' else '')
 compat='需逐项核对 Codex 依赖与权限。' if matt else '源自 Cursor 插件，Codex 适配待评估，不能直接假定支持原有指令或多模型协作。'
 items[sid]=dict(id=sid,title=author+' · '+name,author=author,slug=name,stage=stage,label=label,collection_tag=tag,category={'U':'设计与媒体','W':'文档与办公','R':'研究与知识','H':'研究与知识'}.get(stage,'开发与自动化'),source_url=url,revision=ref,skill_path=path,kind='skill',summary=label+'。'+ex+'。',purpose=stages[stage]+' · '+label,inputs_outputs=pairs[stage],workflow='先核对项目材料和授权范围，再按场景评估，保存可核查的结果。',examples=ex+'。',dependencies=('核对项目文档、任务平台与关联技能。' if matt else '核对宿主插件、模型权限与配套工具。')+'费用未核定。',limitations=caution or '需要写入文件、外发、启动并行任务或付费时另行确认。',compatibility=compat,license='未独立核定，收录索引不分发源码。',evidence='GitHub 文件头已核对 · blob '+x['sha'],verified_at='2026-12-30',validation_scope='仅核对上游路径和说明，未执行该版本。场景示例为 Jasper 使用建议。',tags=[author,stages[stage],tag,label],install_ready=False)
assert len(items)==99
(F/'catalog.json').write_text(json.dumps(items,ensure_ascii=False,indent=2))
db=S/'data/library.sqlite3' if '--apply' in sys.argv else F/'test.sqlite3'
if not db.exists():
 with sqlite3.connect(F/'原版/library.sqlite3') as pre,sqlite3.connect(db) as out:pre.backup(out)
c=sqlite3.connect(db)
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
dump=lambda v:json.dumps(v,ensure_ascii=False)
with c:
 c.execute("BEGIN IMMEDIATE")
 assert c.execute("select status from skills where id='mattpocock-grill-me'").fetchone()==('已接入',)
 for author,root in [('Matt Pocock','https://github.com/mattpocock/skills'),('pstack','https://github.com/cursor/plugins/tree/main/pstack')]:
  mid=c.execute('select id from materials where source=?',(root,)).fetchone()
  if mid:mid=mid[0]
  else:
   mid='source-pstack-20261230'
   c.execute('insert into materials values(?,?,?,?,?,?)',(mid,'link',root,'pstack 原始目录，排除适配副本','已分析',stamp))
  added=[]
  for k,v in sorted(items.items()):
   if v['author']!=author or k=='mattpocock-grill-me':continue
   v['material_id']=mid
   old=c.execute('select body from skills where id=?',(k,)).fetchone()
   if old:
    assert json.loads(old[0])['source_url']==v['source_url']
    continue
   c.execute('insert into skills values(?,?,?,?,?,?,?)',(k,mid,v['title'],v['category'],'备选',dump(v),stamp))
   added.append(k)
  if added:c.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(author,'目录收录 · '+str(len(added))+' 项',dump({'items':added,'installation':False}),stamp))
  print(author,len(added))
 print(c.execute('select count(*) from skills').fetchone())
