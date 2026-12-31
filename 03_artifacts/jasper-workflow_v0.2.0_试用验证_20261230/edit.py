import os,json
from pathlib import Path
V=Path(os.environ['V']);B=V/'before';P=V/'preview';P.mkdir(exist_ok=True)
old='jasper-workflow-trial-v010';new='jasper-workflow-trial-v020'
ob='local-ob-insurance-course';pdf='insurance-illustration-facts-candidate';ox='oxr-document-parser-trial-20261210'
d=json.loads((B/'layers.json').read_text())
d[new]=dict(tier='core',reason='按交付物选择能力和留证方式，解压试用，未安装。')
d[old]=dict(tier='linked',parent=new,role='v0.1.0',reason='原版试用包与证据保留，已有任务可按原记录续接。')
d[ob]['reason']='OB 产品小册子、手册和保单条款深度提取首选。核对原件并准备入库候选，课件按指定阶段审核。'
d[pdf].update(tier='special',reason='已有抽取结果需要独立复核时使用。OB 产品资料提取首选 OB Insurance Course。')
d[ox].update(tier='special',reason='仅在扫描页或复杂表格读不清时辅助识别，传送材料前核实授权。')
(P/'layers.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p='test_layers.py';t=(B/p).read_text().replace('core=35,special=34','core=33,special=36').replace('linked=13','linked=14').replace("self.assertEqual(LAYERS[m['parent']]['tier'],'core')","self.assertEqual(LAYERS[m['parent']]['tier'],'special' if m['parent']=='insurance-illustration-facts-candidate' else 'core')")
t=t.replace(' def test_install_identity',""" def test_workflow_layers(self):
  self.assertEqual(LAYERS['jasper-workflow-trial-v010']['parent'],'jasper-workflow-trial-v020')
  self.assertEqual(LAYERS['jasper-workflow-trial-v020']['tier'],'core')
  for key in ('insurance-illustration-facts-candidate','oxr-document-parser-trial-20261210'):
   self.assertEqual(LAYERS[key]['tier'],'special')
 def test_install_identity""");(P/p).write_text(t)
t=(B/'app.js').read_text().replace(old,new)
def sub(a,b):
 global t
 assert a in t,a
 t=t.replace(a,b)
sub("'jasper-workflow-trial-v020':'Jasper Workflow'","'jasper-workflow-trial-v010':'Jasper Workflow · v0.1.0','jasper-workflow-trial-v020':'Jasper Workflow · v0.2.0'")
sub('保险 PDF 事实抽取\'','保险 PDF 事实抽取 · 复核\'')
sub('提取保险 PDF 金额、页码和脚注','独立复核已有字段、金额、页码和脚注')
sub('对照原页核查表格识别和漏项','扫描页或复杂表格难读时辅助识别')
sub(" R:['insurance-illustration-facts-candidate','local-ob-insurance-course'"," R:['local-ob-insurance-course','insurance-illustration-facts-candidate'")
sub("  'local-rw-macro-research':","  'local-ob-insurance-course':'提取 OB 产品小册子、产品手册和保单条款时，先核对已有版本，再按原页整理候选。客户方案系统内单独取字段，沿用该项目的 PDF 工具。',\n  'local-rw-macro-research':")
sub("  'oxr-document-parser-trial-20261210':'遇到复杂 PDF 表格时，可辅助识别，再对照原页核查金额、脚注和漏项。'","")
sub("只需抽取字段时可选保险 PDF 事实抽取。","独立复核已有字段时，可在专项能力里查找保险 PDF 事实抽取。")
sub("'report-trial-v07','insurance-illustration-facts-candidate','jasper-workflow-trial-v020'","'report-trial-v07','local-ob-insurance-course','jasper-workflow-trial-v020'")
sub("s.id==='report-trial-v07'?'历史版本'","['report-trial-v07','jasper-workflow-trial-v020'].includes(s.id)?'历史版本'")
sub("function example(s){","""function example(s){
 if(s.id==='local-ob-insurance-course'&&installed(s)&&['V','W'].includes(view)&&!searchAll()&&s.body.course_example)return s.body.course_example;
 if(trial(s)&&['jasper-workflow-trial-v020','insurance-illustration-facts-candidate'].includes(s.id))return s.body.examples;""")
sub(" if(receipts[s.id])", """ if(s.id==='jasper-workflow-trial-v020'&&b.package_url)links.append(link(b.package_url,'下载 v0.2.0 试用包'));
 if(receipts[s.id])""")
sub(" if(group.childNodes.length)d.append(group);",""" if(s.id==='local-ob-insurance-course'){
  const fold=node('details');fold.append(node('summary','需要识别或独立复核时'));
  for(const [id,title] of [['oxr-document-parser-trial-20261210','扫描页难读 · OXR'],['insurance-illustration-facts-candidate','复核已有字段 · 保险 PDF 试用包']]){
   if(byId(id)&&!trail.some(p=>p.id===id))fold.append(btn(title,()=>follow(byId(id)),'arrow'));
  }
  group.append(fold)
 }
 if(group.childNodes.length)d.append(group);""")
sub("s.id==='insurance-illustration-facts-candidate'?'PDF脚注 计划书抽取 保险条款 保单条款 产品小册子':'',","s.id==='insurance-illustration-facts-candidate'?'PDF脚注 计划书复核 保险条款':'' ,")
sub("const score=s=>!term?0:","const score=s=>!term?0:s.id==='local-ob-insurance-course'&&/产品册子|产品小册子|产品手册|保单条款|ob入库/.test(term)&&!/独立复核/.test(term)?0:")
(P/'app.js').write_text(t)
