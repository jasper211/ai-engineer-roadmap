from html import escape as e
R='#b01612'; B='#151515'; M='#706861'
def svg(h,*items):
 return f'<svg viewBox="0 0 480 {h}" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="hatch{h}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><path d="M0 0V7" stroke="#ce6c67" stroke-width="1.4"/></pattern></defs>'+''.join(items)+'</svg>'
def t(x,y,s,size=11,color=B,anchor='middle',bold=False):
 return f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-weight="{700 if bold else 400}">{e(str(s))}</text>'
def line(x,y,u,v,c=B,dash='',w=1.3):
 return f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>'
def box(x,y,w,h,c=B,fill='white'):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{c}" stroke-width="1.4" fill="{fill}"/>'
def bars(items,ref):
 a=[line(40,18,40,139),line(40,139,464,139),t(33,142,0,10,M,'end'),t(33,22,'1,350',10,M,'end')]
 for i,(label,n) in enumerate(items):
  x=104+i*138;h=121*n/1350;c=B if not i else R
  a+=[box(x-25,139-h,50,h,c,'url(#hatch168)' if i==1 else 'white'),t(x,133-h,f'{n:,}',12,c,bold=True),t(x,157,label,11,c)]
 y=139-ref/1350*121
 return svg(168,*a,line(40,y,464,y,R,'5 4'),t(33,y+3,ref,10,R,'end'),t(458,y-6,'会谈参考线',10,R,'end'))
def waterfall(items,total):
 assert sum(v for _,v in items)==total
 a=[line(26,131,466,131),t(240,16,'持有期结束时按约定价格转手的假设',11,R),line(76,12,140,12,R),line(340,12,404,12,R)]
 z=0
 for i,(lab,v) in enumerate([*items,('净支出',total)]):
  x=76+i*110;y0=131-z*.405;z=z+v if i<3 else v;y=131-z*.405
  if i==3:y0=131
  a+=[box(x-26,min(y,y0),52,abs(y-y0),R if i==2 else B,'url(#hatch158)' if i==2 else B if i==3 else 'white'),t(x,min(y,y0)-6,f'{v:+}' if i in (1,2) else v,12,R if i==2 else B,bold=True),t(x,149,lab,11,R if i==2 else B)]
  if i<3:a+=[line(x+26,y,x+84,y,M,'4 3')]
 return svg(158,*a)
def steps(rows):
 a=[]
 for i,(k,txt) in enumerate(rows):
  x=7+i*24;y=7+48*i;c=R if i==3 else B
  if i:a+=[line(x-14,y-16,x-14,y+16,c),line(x-14,y+16,x-3,y+16,c),t(x-5,y+20,'▸',11,c)]
  a+=[box(x,y,470-x,33,c),box(x,y,74,33,c,c if i==3 else 'white'),t(x+37,y+21,k,11,'white' if i==3 else M),t(x+83,y+21,txt,10.8,c,'start',i==3)]
 return svg(192,*a)
def scale(low,high,ref):
 a=[]
 for i,(title,tag,amount) in enumerate([('计划书底表与小册子','已接入 / 待补',''),('线上对话中值得标注的比例',f'{low}%–{high}%','range'),('专家盲测参考值 · 待确认',str(ref)+'%','point')]):
  y=14+i*48;c=R if i else B
  a+=[t(12,y,title,11,c,'start'),t(467,y,tag,11,c,'end',True)]
  if not i:a+=[line(12,y+9,467,y+9,M)]
  else:
   a+=[line(12,y+17,467,y+17,'#aaa')]
   for j in range(21):a.append(line(12+j*22.75,y+17,12+j*22.75,y+(5 if j%5==0 else 11),M))
   if i==1:a+=[box(12+4.55*low,y+6,4.55*(high-low),11,R,R)]
   else:a+=[line(12+4.55*ref,y+3,12+4.55*ref,y+20,R,'',3)]
 return svg(144,*a)
def roles(root,branches,end):
 a=[box(75,5,330,34),t(240,26,root,11,B,bold=True),line(240,39,240,50),line(82,50,398,50)]
 for i,(k,name,l1,l2) in enumerate(branches):
  x=82+i*158;c=R if i==1 else B
  a+=[line(x,50,x,61,c),box(x-73,61,146,95,c),line(x-73,84,x+73,84,c),t(x,77,k,11,c),t(x,103,name,10.7,c,bold=True),t(x,124,l1,10.4),t(x,143,l2,10.4)]
 return svg(209,*a,box(9,171,462,31),t(240,191,end,10.4))
def timeline(rows):
 a=[line(7,30,471,30),t(471,34,'▸',12,R)]
 for i,(dt,k,r,s) in enumerate(rows):
  x=64+117*i;c=R if i in (0,3) else B
  a+=[t(x,17,dt,11,c,bold=True),f'<circle cx="{x}" cy="30" r="6" stroke="{c}" stroke-width="1.5" fill="white"/><circle cx="{x}" cy="30" r="3" fill="{c}"/>',box(x-55,46,110,85,c),t(x,65,k,11,B,bold=True),t(x,88,r,10.5),line(x-55,101,x+55,101,c),t(x,120,s,10.5,c)]
 return svg(144,*a)
