"""Offline task routing examples, no real documents or installed skills required."""
from workflow import plan
from types import SimpleNamespace
from tempfile import TemporaryDirectory
cases=[
 ('保单条款只提取字段','facts','pdf',[]),
 ('请核对保险计划书的提取结果','fact_review','pdf',['insurance-pdf-extract-trial']),
 ('根据录音输出一份管理层PPT','deck','deck',[]),
 ('只读客户方案系统的产品册子并提取条款','facts','pdf',[]),
 ('OB知识库里其他产品册子的提取','ob','ob-insurance-course',[]),
 ('新产品小册子和保单条款逐页抽取，保留脚注','ob','ob-insurance-course',[]),
 ('把产品手册补录OB，先只交候选','ob','ob-insurance-course',[]),
 ('保單條款與產品小冊子','ob','ob-insurance-course',[]),
 ('OB产品手册有复杂表格，抽取原文','ob','ob-insurance-course',['oxr-document-parser']),
 ('OB 产品手册扫描件，仅本地不上传','ob','ob-insurance-course',[]),
 ('客户方案系统提取产品小册子和保单条款','facts','pdf',[]),
 ('提取保险计划书金额和脚注','facts','pdf',[]),
 ('产品手册只做OCR','facts','pdf',['oxr-document-parser']),
 ('复核计划书金额和脚注','fact_review','pdf',['insurance-pdf-extract-trial']),
 ('独立复核保单条款已提取字段','fact_review','pdf',['insurance-pdf-extract-trial']),
 ('逐页核查港险培训课件，只审01','course','ob-insurance-course',[]),
 ('OB保险课件02全篇逻辑','course','ob-insurance-course',[]),
 ('录音逐字稿做提案PPT','deck','deck',[]),
 ('修复已有PPTX','deck','deck',[]),
 ('报告制作PPT','deck','presentations',[]),
 ('人民币汇率大行观点全景简报','research','rw-macro-research',[]),
 ('审查宏观全景研究简报','research','rw-macro-research',[]),
 ('调研行业资料','research','native',[]),
 ('PPT和逐字稿整理成管理层报告','report','report-trial',[]),
 ('核查报告并制作PPT','clarify',None,[]),
 ('提取保单条款并制作PPT','clarify',None,[])]
if __name__=='__main__':
 with TemporaryDirectory() as root:
    for task,route,primary,optional in cases:
        a=SimpleNamespace(task=task,route=None,root=[root],catalog=None,limit='仅预览',input=[],implement=False)
        s=plan(a)
        rec=s.get('recommendation',{})
        assert (s.get('route',s['status']),rec.get('primary'),rec.get('optional',[]))==(route,primary,optional),(task,s)
        assert all(not c['local'] for c in s.get('capabilities',{}).values())
        assert ('insurance-pdf-extract-trial' in s.get('capabilities',{}))==(route=='fact_review')
        assert ('oxr-document-parser' in s.get('capabilities',{}))==('oxr-document-parser' in optional)
        print('PASS',task,'→',route,primary or '需确认',*optional)
 print('场景合计',len(cases))
