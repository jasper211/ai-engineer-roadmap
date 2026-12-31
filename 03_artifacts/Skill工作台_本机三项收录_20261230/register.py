"""Register three existing local installations. Refuse name or path collisions."""
from pathlib import Path
import json,hashlib,sqlite3,sys,os
from datetime import datetime,timezone
Y=Path(__file__).resolve().parent
ROOT=Path.cwd()
sys.path.insert(0,str(ROOT))
from directory_layers import scan_entries
home=Path.home()
entries=scan_entries(home)
D={
'deck':dict(title='Deck',category='文档与办公',stage='W',
 label='从录音逐字稿制作商业提案和汇报 PPT',
 summary='从 Plaud 录音或完整本地转写提炼商业论证，按页制作演示稿。已有 PPTX 也可单独修复。',
 recommendation='会议后需要向管理层讲清方案时，用完整逐字稿制作提案 PPT。需要独立阅读的文字报告时可选 Report。',
 purpose='合作提案、内部同步、管理层沟通、录音转 PPT、既有 PPTX 修复。',
 inputs_outputs='录音名称或可核对来源的完整逐字稿 → 论证底稿、预览、可编辑及图片版 PPTX、PDF 和检查记录。',
 workflow='核对录音与逐字稿 → 五层商业论证 → 页面规划与出图 → 逐页复查及导出。',
 examples='$deck 《请替换为 Plaud 录音名称》\n为管理层制作内部提案 PPT，保留发言归属和待补证据。交付可编辑 PPTX、PDF 和检查记录，不覆盖旧稿、不外发。',
 dependencies='Plaud 授权或完整本地转写、Python、Node、浏览器及随包的商业论证和 PPT Agent。',
 limitations='内部测试稿须经人工审阅。AI 摘要不能替代完整逐字稿，未核实的口头判断须注明来源。',
 tags=['录音转PPT','逐字稿','商业论证','商业提案','演示文稿','幻灯片','管理层汇报','Plaud','课件'],
 required=['scripts/check_narrative_structure.py','references/主线案例与成品质量.md','references/完整流程.md','references/验收标准.md','vendor/ppt-agent/SKILL.md','vendor/business-argument-Grok版-20261125-r5/SKILL.md']),
'rw-macro-research':dict(title='RW Macro Research',category='研究与知识',stage='R',
 label='比较机构观点，制作或复核宏观全景简报',
 summary='沿用人民币汇率大行观点全景简报的研究标准。比较不同机构判断的依据、分歧、反例和改判条件，区分原始观点与自己的分析。',
 recommendation='做汇率或宏观专题时，先对齐各家机构的预测期限和比较口径，再分析观点为何分叉、哪些条件会改变结论。',
 purpose='人民币汇率、大行观点、宏观与市场研究、香港专题、家庭财富影响和成品复核。',
 inputs_outputs='研究问题、资料截止日、机构原文或旧版简报 → 专业全景、客户研读、证据底稿及后续研究问题，按委托范围分别交付。',
 workflow='明确研究范围与截止日 → 核对机构原意 → 比较传导机制及反证 → 复核文本、数据与原页。',
 examples='$rw-macro-research 请按人民币汇率大行观点全景简报标准，复核我提供的机构材料。对齐截止日、预测期限和汇率口径，列出分歧、反证和改判条件，保留原始出处。先交研究底稿，不生成培训稿。',
 dependencies='原始资料、对照版本与 Python 检查脚本。重做全文需保留基线及可复查成品。',
 limitations='适合第一层研究。单项产品推荐、授课讲稿与单纯改版不在本次推荐范围内。数据与逻辑仍需独立复核。',
 tags=['RW宏观研究','全景研究简报','宏观经济','大行观点','人民币汇率','金融市场','家庭财富','香港专题','研究报告'],
 required=['scripts/review_depth.py','scripts/review_edition.py','references/edition.md','references/first-layer.md','references/judgment.md']),
'ob-insurance-course':dict(title='OB Insurance Course',category='业务专用',stage='V',
 label='逐页核查港险课件、产品条款和脚注',
 summary='结合本地 OB 产品知识库和原始 PDF，核实港险课件的产品代际、算例及出处。可按需从逐页透视继续到课程结构和核心结论。',
 recommendation='审核港险培训课件时，按产品代际和算例回查原页、条款、金额与脚注，标清缺件和冲突。只需抽取字段时可选保险 PDF 事实抽取。',
 purpose='港险产品手册、保单条款、理财师培训、客户外宣课件的逐页核查与全篇逻辑分析。',
 inputs_outputs='指定 PPT 或 PDF、产品版本、OB 知识库和原件 → 01 逐页透视、术语与关联知识，按需续做 02 全篇逻辑、结论和问题设计。',
 workflow='识别产品版本与比较条件 → 只读查库 → 回到原页复算与核对 → 按指定阶段交付。',
 examples='$ob-insurance-course 请只读对照 OB 知识库和产品原件，核查这份港险培训课件。只出 01 逐页透视，列出产品代际、金额、PDF 页码、印刷页、脚注及冲突，缺件单列。不写回知识库，不继续制作讲稿或视频。',
 dependencies='本机 OB知识库_vault、OB_产品PDF_外部存档、Python 与 scripts/ob.py。',
 limitations='默认示例只读。补录和写库需另行授权，不得跨代次补数据，缺页和冲突保留待核。',
 tags=['OB港险','香港保险','保险课件','保单条款','产品小册子','课件审核','脚注','逐页透视','课程逻辑','培训','知识库'],
 required=['scripts/ob.py','references/analysis.md','references/course-logic.md','references/intake.md'])
}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dumps(x):return json.dumps(x,ensure_ascii=False)
def reg():
 before=json.loads((Y/'before/hash.json').read_text())
 scope='已核对本机入口名称、文件指纹、引用文件及检查脚本帮助。未执行完整业务生成或对外调用。'
 now=datetime.now(timezone.utc).isoformat()
 with sqlite3.connect((ROOT/'data/library.sqlite3').as_uri()+'?mode=rw',uri=True) as db:
  db.execute('BEGIN IMMEDIATE')
  old=db.execute('SELECT id,title,status,body FROM skills').fetchall()
  for slug,defs in D.items():
   path=home/'.codex/skills'/slug
   entry=path/'SKILL.md'
   assert entries[slug]==['.codex/skills/'+slug]
   assert {slug+'/'+str(p.relative_to(path)):digest(p) for p in path.rglob('*') if p.is_file()}=={k:v for k,v in before.items() if k.startswith(slug+'/')}
   sid='local-'+slug
   mid='local-source-'+slug
   b=defs.copy()
   must=b.pop('required')
   for rel in must: assert (path/rel).is_file(),rel
   if slug=='deck':
    hashes=json.loads((path/'source-manifest.json').read_text())['files']
    assert all(digest(path/p)==h for p,h in hashes.items())
   rev=digest(entry)
   result=dict(id=sid,revision=rev,success=True,verified=True,installed_path=str(path),scope=scope,evidence={f:digest(path/f) for f in ['SKILL.md']+must},method='登记既有本机安装')
   for k,title,status,raw in old:
    obj=json.loads(raw);t=(obj.get('installation_result') or {}).get('installed_path')
    if k==sid or title.casefold()==b['title'].casefold() or t==str(path) or obj.get('slug')==slug or obj.get('source_url') in (str(path),str(entry)):
     if k==sid and status=='已接入' and t==str(path) and obj['revision']==rev:continue
     raise ValueError('重复条目或版本变化 '+k)
   if any(k==sid for k,*_ in old):print('already registered',slug);continue
   b.update(id=sid,material_id=mid,kind='skill',source_url=str(path),skill_path=str(entry),revision=rev,install_ready=False,installation_result=result,installation_status='既有安装已登记，无需重新安装。',verified_at=now,validation_scope=scope,verification='本机注册核对通过，未重新跑业务样本。',compatibility='Codex · $'+slug,license='沿用本机原包，未评估再分发授权。',evidence='本机原有 SKILL.md 及配套引用，SHA-256 见接入记录。')
   db.execute('insert into materials values(?,?,?,?,?,?)',(mid,'local_skill',str(path),b['title']+' · 本机已有安装，直接收录','已分析',now))
   db.execute('insert into skills values(?,?,?,?,?,?,?)',(sid,mid,b['title'],b['category'],'已接入',dumps(b),now))
   db.execute('insert into events(skill_id,action,body,created) values(?,?,?,?)',(sid,'收录既有本机安装',dumps(result),now))
   print('registered',slug)
  assert db.execute("select count(*) from skills where id in (?,?,?)",tuple('local-'+k for k in D)).fetchone()[0]==3
if __name__=='__main__':reg()
