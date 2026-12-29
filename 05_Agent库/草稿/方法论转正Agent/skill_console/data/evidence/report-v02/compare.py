import pymupdf as f,glob,json,collections,hashlib
a=[];s=f.open();t=s.new_page(width=840,height=1192)
for j,path in enumerate([glob.glob('/Users/a112233/Library/Containers/com.tencent.WeWorkMac/Data/Documents/Profiles/*/Caches/Files/2026-12/da7af*/*pdf')[0],glob.glob('/Users/a112233/.gemini/antigravity/brain/32a8147a*/*Executive*.pdf')[0]]):
 d=f.open(path);print(d.metadata['producer'])
 for p in d:
  i=j*7+p.number;x=i%4*210;y=i//4*298;t.show_pdf_page(f.Rect(x,y,x+210,y+297),d,p.number)
  v=[z for b in p.get_text('dict')['blocks'] for l in b.get('lines',[]) for z in l['spans'] if z['text'].strip()]
  a.append([j,p.number+1,len(''.join(z['text'].strip() for z in v)),round(min(z['bbox'][0] for z in v)),collections.Counter(round(z['size'],1) for z in v).most_common(2),hashlib.sha256(open(path,'rb').read()).hexdigest()])
  print(a[-1][1:5],p.get_text()[:65].replace('\n',' '))
json.dump(a,open('metrics.json','w'));t.get_pixmap().save('compare.png')
