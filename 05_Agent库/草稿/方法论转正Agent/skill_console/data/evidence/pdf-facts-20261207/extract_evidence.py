from pathlib import Path
import pymupdf as fitz,pdfplumber,json,hashlib,shutil
src=Path('/Users/a112233/Library/Containers/com.tencent.WeWorkMac/Data/WeDrive/新创致远/_共用_产品资料库/永明/产品资料/万年青星河尊享保险计划2/计划书/永明_万年青星河尊享2_5年_USD1万_期缴_第6年起每年提取总保费7%_计划书_20260519.pdf')
out=Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）/Jasper AI协同经验引擎/AI工程能力整改项目/05_Agent库/草稿/方法论转正Agent/skill_console/data/evidence/pdf-facts-20261207');out.mkdir(exist_ok=True,parents=True);shutil.copy2(src,out/'source.pdf')
doc=fitz.open(src);pages=[]
with pdfplumber.open(src) as pl:
 for i,p in enumerate(doc):
  t=p.get_text(sort=True);(out/f'page-{i+1:02}.txt').write_text(t);p.get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(out/f'page-{i+1:02}.png')
  other=pl.pages[i].extract_text() or '';(out/f'page-{i+1:02}-plumber.txt').write_text(other)
  tables=pl.pages[i].extract_tables();pages.append({'pdf_page':i+1,'text':t,'tables':tables,'words':p.get_text('words')});print(i+1,len(t),len(tables),t[:140].replace('\n',' '))
(out/'pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2));(out/'source-manifest.json').write_text(json.dumps({'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'pages':len(doc)},ensure_ascii=False,indent=2))
