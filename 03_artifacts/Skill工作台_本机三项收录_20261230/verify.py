from register import D,Y,digest,home,sqlite3,json
import app
with sqlite3.connect('file:data/library.sqlite3?mode=ro',uri=True) as db:
 db.execute('attach database ? as old',((Y/'before/library.sqlite3').as_uri()+'?mode=ro',))
 for t in ('skills','materials','events'):
  assert len(db.execute(f'select * from main.{t} except select * from old.{t}').fetchall())==3
  assert not db.execute(f'select * from old.{t} except select * from main.{t}').fetchall()
  print(t,db.execute('select count(*) from '+t).fetchone()[0], 'originals preserved')
 assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
h=home/'.codex/skills'
files={str(p.relative_to(h)):digest(p) for slug in D for p in (h/slug).rglob('*') if p.is_file()}
assert files==json.loads((Y/'before/hash.json').read_text())
print('unchanged package files',len(files))
d=app.snapshot()
print(d['inventory'])
assert d['inventory']==dict(count=13,others=[])
for slug,b in D.items():
 group=[s for s in d['skills'] if s['body'].get('installation_result',{}).get('installed_path')==str(h/slug) and s['status']=='已接入']
 assert len(group)==1 and group[0]['directory']['tier']=='core' and group[0]['directory']['local']=='installed' and group[0]['body']['install_ready']==False
 print(slug,b['category'],group[0]['body']['revision'])
