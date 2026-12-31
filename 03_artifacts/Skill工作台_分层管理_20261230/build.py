from pathlib import Path
import os,csv,json,sqlite3
z=Path(os.environ['Z'])
r=list(csv.DictReader((Path(os.environ['X'])/'156项取舍审阅.csv').open(encoding='utf-8-sig')))
db=sqlite3.connect((z/'before/library.sqlite3').as_uri()+'?mode=ro',uri=True)
titles=dict(db.execute('select id,title from skills'))
assert len(titles)==len(r)==156 and titles=={x['工作台 ID']:x['条目'] for x in r}
key={int(x['序号']):x['工作台 ID'] for x in r}
parent={6:34,25:7,28:30,29:30,46:47,48:47,68:50,**{i:57 for i in range(51,57)}}
related={151:84,71:70,90:102,155:41,8:43,35:43,42:34,24:58,67:50,62:97,144:79,118:58,117:58,59:58,106:58,108:40,147:23,19:7,20:45,22:7,26:33,38:39}
tiers=dict(zip(['主入口','按需查阅','相近备选','规则库','归入详情','实验区','暂停选型','待核来源'],['core','special','alt','rule','linked','early','paused','pending']))
out={}
for x in r:
 n=int(x['序号'])
 o={'tier':tiers[x['建议去向']],'reason':x['取舍依据']}
 if n in parent:o['parent']=key[parent[n]]
 if n in related:o['related']=key[related[n]]
 if n in (49,68):o['entry']='oxr-document-parser' if n==49 else 'grilling'
 if n==68:o['dependency']=True
 if n in (6,25,28,29,46,48,68):o['role']={6:'旧版',25:'版本跟踪',28:'服务',29:'备忘',46:'字段核查',48:'扩展样本',68:'依赖'}[n]
 if n in range(51,57):o['role']='v0.'+str(n-50)
 out[key[n]]=o
(z/'preview/layers.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
