#!/usr/bin/env python3
"""Local evidence capture. No semantic extraction or implicit acceptance."""
import argparse,datetime,hashlib,html,importlib.metadata,json,platform,re,shutil,sys
from pathlib import Path

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--input',required=True,type=Path);a.add_argument('--output',required=True,type=Path);a.add_argument('--profile',choices=['illustration','brochure','policy','generic'],required=True);a.add_argument('--product-version',default='未确认');a.add_argument('--dpi',type=int,default=130);a.add_argument('--tables',action='store_true');v=a.parse_args()
 src=v.input.resolve();out=v.output.resolve()
 if not src.is_file():a.error('input must be an existing PDF')
 if out.exists():a.error('output already exists; use a new run directory')
 if not 72<=v.dpi<=200:a.error('dpi must be 72..200')
 import pymupdf as fitz
 doc=fitz.open(src)
 if doc.needs_pass:a.error('encrypted PDF requires an authorized decrypted input')
 if not doc.is_pdf:a.error('input is not PDF')
 initial=digest(src);out.mkdir(parents=True);(out/'pages').mkdir();shutil.copy2(src,out/'source.pdf')
 manifest={'schema_version':'0.1','status':'TRIAL','source_name':src.name,'source_sha256':initial,'profile':v.profile,'declared_product_version':v.product_version,'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pages':len(doc),'python':platform.python_version(),'dependencies':{n:importlib.metadata.version(n) for n in ['PyMuPDF','pdfplumber']},'installed':False,'business_acceptance':False}
 save(out/'manifest.json',manifest);pages=[];coverage=[];issues=[];table_results=[]
 try:
  for i,p in enumerate(doc):
   n=i+1;blocks=[{'id':f'P{n:04}-B{j+1:04}','bbox':[round(x,3) for x in b[:4]],'text':b[4]} for j,b in enumerate(p.get_text('blocks',sort=True)) if b[6]==0]
   text=p.get_text(sort=True);needs_ocr=len(re.sub(r'\s','',text))<30
   foot=[b['text'].strip() for b in blocks if b['bbox'][1]>p.rect.height*.9]
   candidates=[t for t in foot if re.fullmatch(r'\d+|第\s*\d+\s*[頁页].*|\d+\s*/\s*\d+',t)]
   image=f'pages/{n:04}.png';p.get_pixmap(matrix=fitz.Matrix(v.dpi/72,v.dpi/72),alpha=False).save(out/image)
   (out/f'pages/{n:04}.txt').write_text(text,encoding='utf-8')
   pages.append({'page':n,'printed_page_candidates':candidates,'text':text,'blocks':blocks,'image':image,'needs_ocr':needs_ocr})
   coverage.append({'page':n,'status':'pending','linked_field_ids':[],'linked_note_ids':[],'reviewer':None,'checked_at':None,'comment':'待模型逐页盘点及核查'})
   if needs_ocr:issues.append({'id':f'OCR-{n:04}','topic':'低文字量/图像页','field_ids':[],'note_ids':[],'pages':[n],'reason':'文字少于30个非空白字符；可能为封面/图形/扫描页，需看页图','required_material':'必要时使用经授权的本地OCR，再做页图对照','status':'open'})
  if v.tables:
   import pdfplumber
   with pdfplumber.open(out/'source.pdf') as pdf:
    for i,p in enumerate(pdf.pages):
     for j,t in enumerate(p.find_tables()):table_results.append({'id':f'P{i+1:04}-T{j+1:03}','page':i+1,'bbox':list(t.bbox),'rows':t.extract(),'status':'needs_review'})
  assert digest(src)==initial and digest(out/'source.pdf')==initial,'source changed during capture'
  save(out/'raw.json',{'pages':pages});save(out/'coverage.json',coverage);save(out/'reviews.json',issues);save(out/'tables.json',table_results)
  save(out/'fields.json',[]);save(out/'notes.json',[])
  manifest['raw_sha256']=digest(out/'raw.json');save(out/'manifest.json',manifest)
  receipt={'stage':'captured','pages':len(pages),'text_blocks':sum(len(p['blocks']) for p in pages),'table_candidates':len(table_results),'pages_flagged':len(issues),'semantic_fields_created':0,'all_pages_have_assets':all((out/p['image']).is_file() for p in pages),'source_unchanged':True,'business_acceptance':False}
  save(out/'extraction-receipt.json',receipt)
  cards=''.join('<section><h2>PDF '+str(p['page'])+'</h2><p>印刷页候选：'+html.escape(' / '.join(p['printed_page_candidates']))+'</p><details><summary>原文</summary><pre>'+html.escape(p['text'])+'</pre></details><details><summary>页图</summary><img loading="lazy" src="'+p['image']+'"></details></section>' for p in pages)
  (out/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>PDF原文取证 · TRIAL</title><style>body{max-width:1100px;margin:30px auto;padding:20px;font:16px/1.7 sans-serif;background:#f5f5f0}pre{white-space:pre-wrap}img{max-width:100%}section{background:white;padding:20px;margin:16px 0}</style><h1>PDF原文取证 · TRIAL</h1><p>尚未完成语义字段与人工复核；不要直接入库为已核实事实。</p><a href="source.pdf">原件</a> · <a href="raw.json">文字与坐标</a> · <a href="fields.json">字段</a>'+cards,encoding='utf-8')
  print(json.dumps(receipt,ensure_ascii=False))
 except Exception as e:
  save(out/'failure.json',{'stage':'incomplete','error':str(e),'business_acceptance':False});raise
 finally:doc.close()
if __name__=='__main__':main()
