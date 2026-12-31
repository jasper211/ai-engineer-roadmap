from pathlib import Path
import sqlite3, hashlib,json,os,sys
F=Path(__file__).resolve().parent
S=Path(os.environ['S']).resolve()
c=sqlite3.connect(f"file:{S}/data/library.sqlite3?mode=ro",uri=True)
before='--before' in sys.argv
if before:
 assert not (F/'原版/library.sqlite3').exists()
 with sqlite3.connect(F/'原版/library.sqlite3') as dst:c.backup(dst)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
roots=[Path.home()/p/'skills' for p in ('.codex','.agents')]
files={str(f):digest(f) for d in roots for f in d.glob('*/SKILL.md')}
print(len(files),[Path(f).parent.name for f in files])
snap=F/'local-before.json'
if before:snap.write_text(json.dumps(files,indent=2,ensure_ascii=False))
else:
 assert files==json.loads(snap.read_text())
 assert digest(S/'app.py')==digest(F/'原版/app.py')
 c.execute("attach database ? as old",(str(F/'原版/library.sqlite3'),))
 for t in ['materials','skills','events']:
  print(t,c.execute(f'select count(*) from old.{t}').fetchone()[0],c.execute(f'select count(*) from main.{t}').fetchone()[0])
  assert not c.execute(f'select * from old.{t} except select * from main.{t}').fetchall()
 print(c.execute('pragma integrity_check').fetchall())
print(c.execute('select status,count(*) from skills group by status').fetchall())
