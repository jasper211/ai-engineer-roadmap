import os,hashlib,json,sqlite3
from pathlib import Path
def sha(v):return hashlib.sha256(v).hexdigest()
files=[f for base in ['data/evidence','data/uploads','data/report-v06-internal','data/report-v07-internal'] for f in Path(base).rglob('*') if f.is_file()]
files+=[f for b in ('.codex','.agents') for f in (Path.home()/b/'skills').glob('*/SKILL.md') if f.parent.name[0]!='.']
d={str(f):sha(f.read_bytes()) for f in files}
with sqlite3.connect('file:data/library.sqlite3?mode=ro',uri=True) as c:
 for t in ['skills','materials','events']:
  a=c.execute('select * from '+t+' order by id').fetchall()
  print(t,len(a));d[t]=sha(json.dumps(a).encode())
print('files',len(files))
fp=Path(os.environ['Z'])/'before/hashes.json'
if fp.exists():assert d==json.loads(fp.read_text());print('all unchanged')
else:fp.write_text(json.dumps(d,ensure_ascii=False,indent=2))
