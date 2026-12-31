import tempfile,unittest
from collections import Counter
from pathlib import Path
from directory_layers import describe, LAYERS

class TestLayers(unittest.TestCase):
 def test_map(self):
  self.assertEqual(Counter(m['tier'] for m in LAYERS.values()),dict(core=33,special=36,alt=28,rule=24,early=9,paused=14,pending=2,linked=14))
  for k,m in LAYERS.items():
   if m['tier']=='linked': self.assertEqual(LAYERS[m['parent']]['tier'],'special' if m['parent']=='insurance-illustration-facts-candidate' else 'core')
   if 'related' in m:self.assertIn(m['related'],LAYERS)
 def test_local_skill_layers(self):
  for slug in ('deck','rw-macro-research','ob-insurance-course'):
   self.assertEqual(LAYERS['local-'+slug]['tier'],'core')
 def test_workflow_layers(self):
  self.assertEqual(LAYERS['jasper-workflow-trial-v010']['parent'],'jasper-workflow-trial-v020')
  self.assertEqual(LAYERS['jasper-workflow-trial-v020']['tier'],'core')
  for key in ('insurance-illustration-facts-candidate','oxr-document-parser-trial-20261210'):
   self.assertEqual(LAYERS[key]['tier'],'special')
 def test_install_identity(self):
  with tempfile.TemporaryDirectory() as p:
   h=Path(p)
   s=[dict(id=i,status='备选',body={}) for i in ['mattpocock-grilling','other']]
   for folder in ['.codex','.agents']:
    f=h/folder/'skills/grilling/SKILL.md';f.parent.mkdir(parents=True)
    f.write_text('---\nname: unexpected\n---')
    self.assertEqual(describe(s,h)['count'],int(folder=='.agents'))
    f.write_text('---\nname: grilling\n---')
    describe(s,h)
    self.assertEqual(s[0]['directory']['local'],'dependency' if folder=='.codex' else 'check')
    self.assertNotIn('local',s[1]['directory'])
   s[1].update(status='已接入',body={'installation_result':{'installed_path':str(f.parent)}})
   describe(s,h);self.assertEqual(s[1]['directory']['local'],'installed')
   f.write_text('')
   describe(s,h);self.assertEqual(s[1]['directory']['local'],'check')
