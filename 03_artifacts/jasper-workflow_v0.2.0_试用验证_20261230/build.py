import json,os
from pathlib import Path
old=Path(os.environ['OLD'])/'jasper-workflow'
p=Path('references/routes.json')
d=json.loads((old/p).read_text());d['version']='0.2.0'
r=d['routes'];s=d['steps']
r.update(ob=['OB 产品资料提取','产品册子,产品小册子,产品手册,产品说明书,保单条款,保障条款,产品主卡,ob知识库,ob入库,补录ob,ob产品,产品册,保险手册,產品小冊子,保單條款,產品手冊',['scope','identify','read_pdf','ob_extract','reconcile','check']],
 course=['港险课件分析','保险课件,港险课件,逐页透视,全篇逻辑,保险培训课件,港险培训课件',['scope','identify','course_analysis','check']],
 fact_review=['保险 PDF 独立复核','独立复核,交叉复核,二次复核,独立核对,复算,独立校验,核查已提取,复核已提取',['scope','read_pdf','second_check','reconcile','check']])
r['deck'][1]+=',出deck,修复pptx,转ppt,提案ppt'
r['research'][1]+=',汇率,大行观点,全景研究,全景简报'
r['facts'][1]+=',文字层,扫描件,保險,计划书,產品,读pdf'
r['facts'][1]=r['facts'][1].replace(',保險,计划书,產品','')
s['study'][3]='jev-evidence-triage'
s['extract'][3]='pdf'
s['slides'][3]='presentations'
s.update(identify=['识别产品与原件','先查当前 00 规范、公司、主卡与外存原件。核对代际、地区、语言、编号、版本和哈希。同名产品不能混用。','产品 ID、版本清单、可复用部分和缺件','ob-insurance-course'],
 read_pdf=['读取 PDF 原页','优先读取原文和表格，保留双页码、原句、列头、单位与脚注符号。标记缺页和识别困难处。','逐页证据表和未识别项','pdf'],
 ob_extract=['按 OB 规范整理候选','按当前入库规程整理 L0–L6，逐项挂出处。区分手册示例、合同条文与例外。默认库外留稿。','产品主卡候选、出处及差异清单，待核项单列','ob-insurance-course'],
 course_analysis=['审核港险课件','按委托选择 01 逐页透视或 02 全篇逻辑，回查产品原件并列出证据冲突。','指定阶段的审阅稿及未核清单','ob-insurance-course'],
 second_check=['对照既有抽取结果','先独立读取原页，再对照已有字段和脚注。可用试用包辅助定位。缺少原件或待审表时只列可核范围。','逐项一致、差异、漏项、待确认及依据','pdf insurance-pdf-extract-trial'],
 macro=['全景研究与审查','核对来源日期、期限与预测口径，区分观点、机制、反证和影响条件。','专题简报或按委托出具审查意见','rw-macro-research'],
 recording=['录音提案与修复','核对完整逐字稿，按论证制作内部演示。修复既有稿走修复分支，保留原件。','提案或修订版、逐页检查记录和限制','deck'])
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
p=Path('scripts/workflow.py');t=(old/p).read_text()
t=t[:t.index('def route(')]+(Path(os.environ['V'])/'routing.txt').read_text()+t[t.index('def skills('):]
t=t.replace('if k in result:result[k]',"""if i=='insurance-illustration-facts-candidate':k='insurance-pdf-extract-trial'
                if k in result:result[k]""")
t=t.replace('    if a.implement:',"""    primary,reason,aux=profile(task,k,seq)
    if a.implement:""",1)
t=t.replace('        steps.append(dict',"""        if key in ('extract','read_pdf') and 'oxr-document-parser' in aux:
            names+=' oxr-document-parser'
            brief+=' 只在原页难以识别且授权允许时辅助识别。未经授权不上传。'
        steps.append(dict""")
t=t.replace('    return dict(task=task',"""    caps=skills({n for st in steps for n in st['options']},a)
    rec=dict(primary=primary,reason=reason,optional=aux,entries={name:caps[name] for name in [primary,*aux] if name in caps},execution='仅推荐，需由宿主核实并调用。默认不写库、不上传。')
    return dict(recommendation=rec,task=task""").replace("capabilities=skills({n for st in steps for n in st['options']},a)","capabilities=caps").replace("'run':s.get('run'),'seq':","'recommendation':s.get('recommendation'),'run':s.get('run'),'seq':")
p.write_text(t)
