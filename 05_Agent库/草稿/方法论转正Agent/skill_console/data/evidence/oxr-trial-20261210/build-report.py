from pathlib import Path
import json,re,hashlib,html,unicodedata,collections,shutil
from html.parser import HTMLParser
import pymupdf
B=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console');E=B/'data/evidence/oxr-trial-20261210'
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s) if c.isalnum())
def strip(s):return html.unescape(re.sub('<[^>]*>',' ',s))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Rows(HTMLParser):
 def __init__(self):super().__init__();self.rows=[];self.cell=None
 def handle_starttag(self,t,a):
  if t=='tr':self.row=[]
  if t in ('td','th'):self.cell=''
 def handle_data(self,d):
  if self.cell is not None:self.cell+=d
 def handle_endtag(self,t):
  if t in ('td','th') and self.cell is not None:self.row.append(self.cell);self.cell=None
  if t=='tr':self.rows.append(self.row)
specs=[('illustration-02','计划书 II',2,'第2頁(共5頁)','pdf-facts-20261207/source.pdf'),('illustration-05','计划书 II',5,'第5頁(共5頁)','pdf-facts-20261207/source.pdf'),('brochure-09','产品小册子 III',9,'10','pdf-iii-20261208/brochure/source.pdf'),('brochure-27','产品小册子 III',27,'28','pdf-iii-20261208/brochure/source.pdf'),('terms-10','保单条款 III',10,'第10頁(共27頁)','pdf-iii-20261208/terms/source.pdf'),('terms-17','保单条款 III',17,'第17頁(共27頁)','pdf-iii-20261208/terms/source.pdf')]
results=[]
for stem,title,page,printed,rel in specs:
 raw=json.loads((E/(stem+'.response.json')).read_text());out=raw['data']['result']['outputs'];blocks=out['json']['pages'][0]['blocks'];md=out['markdown'];(E/(stem+'.oxr.txt')).write_text(md);text='\n'.join(strip(b['content']) for b in blocks);src=(E/(stem+'.txt')).read_text()
 lost=[x for x in src.splitlines() if len(norm(x))>=8 and norm(x) not in norm(text)]
 # Candidate string differences are not all omissions: table order, whitespace, ligatures, and OCR variants need review.
 rec=dict(sample=stem,title=title,source_pdf_page=page,printed_page=printed,submitted_page=1,api_page_index=out['json']['pages'][0]['page_num'],source_sha256=sha(B/'data/evidence'/rel),sample_sha256=sha(E/(stem+'.pdf')),api_code=raw['code'],api_task=raw['data']['task_id'],blocks=len(blocks),types=dict(collections.Counter(b['type'] for b in blocks)),printed_page_block_retained=any(b['type']=='Page-footer' and norm(printed) in norm(b['content']) for b in blocks),candidate_line_differences=lost,review='原页已视觉查看；重点项目核查；非全部字符逐字人工验收')
 results.append(rec)
(E/'samples.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
# Row/column comparison: expand the five row groups of deterministic pdfplumber baseline.
baseline=json.loads((E/'illustration-02.baseline-tables.json').read_text())[0];expected=[]
for group in baseline[3:]:
 cols=[c.splitlines() for c in group];assert len(set(map(len,cols)))==1
 expected+=list(map(list,zip(*cols)))
d=json.loads((E/'illustration-02.response.json').read_text());tb=next(x['content'] for x in d['data']['result']['outputs']['json']['pages'][0]['blocks'] if x['type']=='Table');p=Rows();p.feed(tb);actual=[r for r in p.rows if len(r)==11 and re.fullmatch(r'\d+歲?',r[0])];assert len(actual)==len(expected)
cells=[];sums=[]
for er,ar in zip(expected,actual):
 for col,(a,b) in enumerate(zip(er,ar)):
  cells.append({'row':er[0],'column':col,'baseline':a,'oxr':b,'equal':norm(a)==norm(b)})
 v=[int(x.replace(',','')) for x in ar[1:]]
 for name,parts,total in [('退保A+B+C',v[1:4],v[4]),('身故A+E+F',[v[1],v[6],v[7]],v[8])]:sums.append({'row':ar[0],'formula':name,'parts':parts,'printed':total,'recomputed':sum(parts),'delta':total-sum(parts),'source_values_preserved':True})
(E/'amount-cell-comparison.json').write_text(json.dumps(cells,ensure_ascii=False,indent=2));(E/'arithmetic-checks.json').write_text(json.dumps(sums,ensure_ascii=False,indent=2))
print('ROWS',len(actual),'AMOUNT_CELLS',len([x for x in cells if x['column']>0]),'MISMATCH',sum(not x['equal'] for x in cells),'SUM_DIFF',[x for x in sums if x['delta']])
for r in results:print(r['sample'],r['candidate_line_differences'])
checks=[]
def check(stem,label,quote):
 raw=json.loads((E/(stem+'.response.json')).read_text());txt=strip(raw['data']['result']['outputs']['markdown']);checks.append(dict(sample=stem,item=label,original=quote,status='匹配' if norm(quote) in norm(txt) else '待复核',method='原页视觉定位 + 规范化文本匹配；非业务验收'))
for q in ['320美元','2,560港元','2,240人民币','480澳元','800美元','6,400港元','5,600人民币','1,200澳元','3,200美元','25,600港元','22,400人民币','4,800澳元']:check('brochure-09','奖赏金额/币种',q)
for q in ['15,000美元','120,000港元','105,000人民币','22,500澳元','3,000美元','24,000港元','21,000人民币','4,500澳元']:check('brochure-27','最低年缴保费/币种',q)
for q in ['最多可索偿两次','第二次索偿的学术成就须属于另一学术成就的类别','日期起计180日内','以最迟者为准','生效多于一年可获发放','全球大学排名将根据我们不时厘定']:check('brochure-09','脚注8/9/10条件',q)
for q in ['1.80%','1.60%','6.50%','由於需要將金額調整為整數','並非保證金額']:check('illustration-05','说明条款/百分比',q)
for q in ['於第五(5)個保單周年日','10%','50%','年度累計鎖定百分比不得超過','行政規則所要求之最低金額','價值鎖定戶口的利率為非保證']:check('terms-10','锁定条件',q)
for q in ['105%','十四(14)天內身故','任何貸款與利息的金額','提交符合要求的可保證明']:check('terms-17','身故及延续条件',q)
(E/'checkpoints.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('CHECKS',len(checks),'PENDING',[x for x in checks if x['status']!='匹配'])
notes={
'illustration-02':'22行×10个金额逐格对照一致；OXR拆成独立HTML行，默认pdfplumber把22行压在5组单元格内。#说明正文保留，但#被表现成Markdown标题，未建立字段—脚注关系。有效期、版本、日期和分发限制未保留。',
'illustration-05':'说明(i)至(x)、三个风险警告及重要提示保留；6.50%等百分比匹配。文字有“内部/內部”等字形规范化，不宜当逐字原文。页脚声明、有效期和版本被过滤。说明(ii)涉及保费取整，不足以证明第2页价值加总差异的具体原因。',
'brochure-09':'12个金额/币种组合及脚注8、9、10主要限制匹配；TOEFL至SAT共5项共享800美元等金额，HTML使用rowspan=5正确表达。正文引用8,9和表内10保留，但Markdown脚注标签变成[^13]，并非原文脚注13；不得按标签自动关联。印刷页码10未输出。',
'brochure-27':'8个最低年缴保费金额及2年/5年列对应已对照原图；0–80岁与0–75岁保留。身故保障“取较高者，再加锁定户口、减贷款利息”的二维关系仍须解析HTML跨度，不宜仅拼接文字。印刷页码28未输出。',
 'terms-10':'17.2(a–h)、17.3、17.4、18.1(a–d)、18.2(a–d)、18.3正文均可定位；5周年、10%–50%及年度上限50%匹配。最低名义金额仍引用公司行政规则，不能生成具体金额。页脚版本代码和页码未输出。',
 'terms-17':'1.1–1.4及2.1、2.2、2.3.1、2.3.1.1(A)(a–c)可定位；105%、14天和可保证明条件匹配。延续条款在本页未结束，本轮未验证后页完整关系。页脚产品名、代码和页码未输出。'}
summary={'status':'小样本技术验证完成；有证据缺口，不通过直接替换验收','pages':6,'api_success':6,'amount_cells_compared':220,'amount_mismatches':0,'brochure_currency_amount_checks':20,'arithmetic_checks':44,'arithmetic_differences':4,'difference_rows':2,'printed_page_retained':0,'installed':False,'production_changed':False,'business_accepted':False,'limit':'6页非全量，数字对照为双路径机器比较加原图重点目检，非逐字符人工验收；远端未返回权重版本哈希'}
(E/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
css='body{font:16px/1.65 system-ui;margin:auto;max-width:1200px;padding:32px;color:#17302d;background:#f6f7f3}h1,h2{line-height:1.3}section{background:white;padding:24px;margin:24px 0;border:1px solid #ccd9d4;border-radius:12px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccd9d4;padding:8px;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere;max-height:650px;overflow:auto;background:#f4f5f3;padding:16px}a{color:#126b60}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}img{width:100%}@media(max-width:800px){.grid{grid-template-columns:1fr}}'
parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OXR · 六页保险PDF对比验证</title><style>'+css+'</style><h1>OXR · 六页保险 PDF 对比验证</h1><p>2026-12-10（America/Chicago）｜工具备选 · 未安装 · 未改项目逻辑</p><section><h2>结论：表格结构有帮助，证据保留未达直接替换标准</h2><p>6/6页解析成功；计划书220个金额逐格匹配；小册子20个金额/币种重点核对匹配。默认输出6/6页未保留印刷页码；计划书有效期、版本及部分声明遗漏。原始文件、单页PDF、图片和现有方式全文均保留。</p><p>数字一致不表示所有字段、脚注关联或业务含义已验收。OXR远端版本未返回权重哈希，本轮结论仅针对保存的响应。</p><p><a href="summary.json">汇总JSON</a> · <a href="samples.json">页码映射/源文件哈希</a> · <a href="checkpoints.json">重点核查项目</a> · <a href="amount-cell-comparison.json">逐格金额比较</a> · <a href="arithmetic-checks.json">加总差异</a> · <a href="manifest.json">证据清单哈希</a></p></section>', '<section><h2>独立试验范围与方法</h2><p>计划书II选PDF第2、5页；小册子III选第9、27页（印刷10、28页）；条款III选第10、17页。各自单页提交，不混用代际。对照使用当前已有PyMuPDF 1.28.2及pdfplumber，未安装OXR、SDK或新依赖。</p><p>金额表：将pdfplumber的分组行展开，与OXR HTML的逐行列值比较；小册子金额与条件查看原图后核查。候选文字差异包含页眉页脚过滤、字形转换和顺序差别，不直接计为漏项率。JSON坐标基于OXR渲染页尺寸，不可直接当PDF点坐标，使用前需按宽高缩放校准。</p><p>网络：.ai入口提示转.cn；初次并发4次429，改串行后两页网络超时/SSL失败，重试成功。原响应和失败回执均保留。免费服务须串行，不能以单次成功证明生产稳定。</p></section>']
for r in results:
 s=r['sample'];text=(E/(s+'.oxr.txt')).read_text();baseline=(E/(s+'.txt')).read_text();parts.append(f'<section><h2>{html.escape(r["title"])} · PDF {r["source_pdf_page"]} / 印刷 {html.escape(r["printed_page"])}</h2><p>{notes[s]}</p><p><a href="{s}.pdf">单页PDF</a> · <a href="{s}.response.json">API原始响应</a> · <a href="{s}.baseline-tables.json">现有方式表格</a></p><div class="grid"><a href="{s}.png"><img loading="lazy" src="{s}.png" alt="{s}原页"></a><div><details open><summary>OXR完整输出（转义显示，未执行模型HTML）</summary><pre>{html.escape(text)}</pre></details><details><summary>现有方式原文</summary><pre>{html.escape(baseline)}</pre></details><details><summary>候选文字差异，非漏项计数</summary><pre>{html.escape(json.dumps(r["candidate_line_differences"],ensure_ascii=False,indent=2))}</pre></details></div></div></section>')
parts.append('<section><h2>使用前仍须解决</h2><ol><li>把源PDF页序、印刷页码、版本和页脚作为强制归档信息；默认解析输出不可单独作事实来源。</li><li>恢复原脚注编号并建立正文/表格字段的显式关联；保留OXR块编号，不能混当脚注号。</li><li>计划书第10、15年度各有退保及身故合计差1美元，共4项检查涉及2行。保留原值和重算值，原因待确认，不自动修正。</li><li>跨页条款和表格需另测；本轮所有提交为单页，API的page_num=0只能表示样本首张，不能冒充原PDF页码。</li><li>这次仅是独立候选验证；业务正式使用、安装和现有流程接入均未执行。</li></ol></section></html>')
(E/'index.html').write_text(''.join(parts));shutil.copy('/tmp/oxr-report.py',E/'build-report.py');shutil.copy('/tmp/oxr-run.py',E/'initial-api-test.py')
manifest={p.name:sha(p) for p in E.iterdir() if p.is_file() and p.name!='manifest.json'};(E/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
