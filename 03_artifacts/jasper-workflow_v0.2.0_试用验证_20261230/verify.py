from pathlib import Path
import os,sqlite3,json,hashlib,sys
V,S=[Path(os.environ[k]) for k in ('V','S')]
sys.path.insert(0,str(S))
import app
with sqlite3.connect((S/'data/library.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
 db.execute('attach database ? as old',((V/'before/library.sqlite3').as_uri()+'?mode=ro',))
 for t in ['skills','events','materials']:
    a=db.execute('select * from old.'+t+' except select * from main.'+t).fetchall()
    if t=='skills':
        assert {x[0] for x in a}=={'local-ob-insurance-course','insurance-illustration-facts-candidate'}
        for row in a:
            b=json.loads(db.execute('select body from main.skills where id=?',(row[0],)).fetchone()[0])
            for k,v in json.loads(row[5]).items():
                if k not in {'examples','summary','stage','label','workflow','recommendation','purpose','inputs_outputs','tags'}:assert b[k]==v,k
    else:assert not a
    print(t,db.execute('select count(*) from main.'+t).fetchone()[0],len(a),'edited, 0 removed')
 for b, in db.execute("select body from skills where id in ('jasper-workflow-trial-v010','jasper-workflow-trial-v020','insurance-illustration-facts-candidate')"):
    b=json.loads(b);p=Path(b['package_path'])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==b['package_sha256']
    print(p.name,b['package_sha256'])
 assert db.execute('pragma integrity_check').fetchone()==('ok',)
a=app.snapshot()
assert a['inventory']=={'count':13,'others':[]}
assert sum(s['status']=='已接入' for s in a['skills'])==11
print('Local entries 13, registered 11')
