import pymupdf as f
from pathlib import Path
s=f.open();p=s.new_page(width=1092,height=1032);i=0
for m in ['mark','filing','research']:
 a=f.open('../'+m+'/report.pdf');b=[] 
 if m!='research':
  b=[f.open('../'+m+'/'+n+'.pdf') for n in ['brief','appendix']]
  assert sum(map(len,b))==len(a)
 for j,o in enumerate(a):
  if b:
   q=list(b[0])+list(b[1]);assert o.get_pixmap().digest==q[j].get_pixmap().digest
  print(m,j,len(o.get_text()),o.get_text()[-22:])
  assert 'facts.txt 第一行' not in o.get_text()
  x=i%3*364;y=i//3*516;p.show_pdf_page(f.Rect(x,y,x+364,y+516),a,j);i+=1
p.get_pixmap().save('/tmp/report05all.png')
