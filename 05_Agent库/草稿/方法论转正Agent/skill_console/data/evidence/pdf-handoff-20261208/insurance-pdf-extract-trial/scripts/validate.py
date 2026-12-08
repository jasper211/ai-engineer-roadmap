#!/usr/bin/env python3
"""Validate traceability, never certify insurance semantics."""
import argparse,datetime,hashlib,json,re,sys
from pathlib import Path

def norm(s):return re.sub(r'\s+','',s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(run):
 errors=[];pending=[]
 def read(n):return json.loads((run/n).read_text(encoding='utf-8'))
 try:
  m=read('manifest.json');raw=read('raw.json');fields=read('fields.json');notes=read('notes.json');coverage=read('coverage.json');reviews=read('reviews.json')
  if sha(run/'source.pdf')!=m['source_sha256']:errors.append('source hash mismatch')
  if sha(run/'raw.json')!=m['raw_sha256']:errors.append('raw evidence changed')
  pages={p['page']:p for p in raw['pages']};blocks={b['id']:(p['page'],b) for p in raw['pages'] for b in p['blocks']}
  if set(pages)!=set(range(1,m['pages']+1)):errors.append('raw pages incomplete')
  for p in pages.values():
   if not (run/p['image']).is_file():errors.append(f'missing image page {p["page"]}')
  def unique(rows,label):
   ids=[r['id'] for r in rows]
   if len(ids)!=len(set(ids)):errors.append(f'duplicate {label} IDs')
   return set(ids)
  fids=unique(fields,'field');nids=unique(notes,'note');unique(reviews,'review')
  required={'id','name','raw_value','normalized_value','unit','currency','conditions','exceptions','evidence','note_links','status','review'}
  def evidence(r):
   ev=r.get('evidence',[])
   if not ev:errors.append(r['id']+': no evidence')
   for e in ev:
    if e.get('block_id') not in blocks:errors.append(r['id']+': unknown block');continue
    if not isinstance(e.get('quote'),str) or not norm(e['quote']) or norm(e['quote']) not in norm(blocks[e['block_id']][1]['text']):errors.append(r['id']+': quote mismatch')
   if r.get('status') not in ['verified','needs_review']:errors.append(r['id']+': invalid status')
   if r.get('status')=='verified':
    rv=r.get('review') or {};required_review=['reviewer','checked_at','method','evidence_ids']
    if not all(rv.get(k) for k in required_review) or rv.get('result')!='pass':errors.append(r['id']+': verified without review record')
    elif not {e['block_id'] for e in ev}<=set(rv['evidence_ids']):errors.append(r['id']+': review does not cover evidence')
   else:pending.append(r['id'])
  for f in fields:
   if not required<=set(f):errors.append(f.get('id','?')+': missing field keys')
   evidence(f)
   for link in f.get('note_links',[]):
    if link.get('note_id') not in nids or link.get('relation') not in ['direct','semantic','context'] or not link.get('basis'):errors.append(f['id']+': invalid note link')
    if link.get('status') not in ['verified','needs_review']:errors.append(f['id']+': invalid note link status')
    if link.get('status')!='verified':pending.append(f['id']+': note link pending')
  for n in notes:evidence(n)
  if len(coverage)!=len(pages) or {x['page'] for x in coverage}!=set(pages):errors.append('coverage pages incomplete/duplicate')
  for c in coverage:
   if not set(c.get('linked_field_ids',[]))<=fids or not set(c.get('linked_note_ids',[]))<=nids:errors.append(f'coverage {c["page"]}: unknown linked ID')
   if c.get('status')=='reviewed':
    if not c.get('reviewer') or not c.get('checked_at') or not c.get('comment'):errors.append(f'page {c["page"]}: reviewed without explanation')
   elif c.get('status')=='pending':pending.append(f'page {c["page"]}')
   else:errors.append(f'page {c["page"]}: invalid coverage status')
  for r in reviews:
   if not set(r.get('field_ids',[]))<=fids or not set(r.get('note_ids',[]))<=nids or not set(r.get('pages',[]))<=set(pages):errors.append(r['id']+': invalid issue reference')
   if r.get('status')=='open':pending.append(r['id'])
   elif r.get('status')!='resolved':errors.append(r['id']+': invalid issue state')
  if not fields:pending.append('no semantic fields; capture is not extraction completion')
  result={'schema_valid':not errors,'errors':errors,'pending':pending,'field_count':len(fields),'verified_field_count':sum(f.get('status')=='verified' for f in fields),'notes':len(notes),'reviewed_pages':sum(c.get('status')=='reviewed' for c in coverage),'business_acceptance':False,'semantic_completeness_certified':False,'status':'invalid' if errors else 'needs_review' if pending else 'structural_checks_passed','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 except Exception as e:result={'schema_valid':False,'errors':[str(e)],'status':'invalid','business_acceptance':False}
 (run/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',required=True,type=Path);a=p.parse_args();r=validate(a.run);print(json.dumps(r,ensure_ascii=False));sys.exit(1 if not r['schema_valid'] else 2 if r.get('pending') else 0)
