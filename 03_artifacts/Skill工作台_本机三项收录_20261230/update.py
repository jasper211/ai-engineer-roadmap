from register import D,Path,json
f=Path('layers.json')
layers=json.loads(f.read_text())
js=Path('app.js')
s=js.read_text()
for slug,b in D.items():
 sid='local-'+slug
 layers[sid]=dict(tier='core',reason=b['recommendation'])
 anchor="\n "+b['stage']+":{\n"
 assert s.count(anchor)==1
 s=s.replace(anchor,anchor+"  '"+sid+"':'"+b['recommendation']+"',\n")
s=s.replace(" W:['report-trial-v07',"," W:['report-trial-v07','local-ob-insurance-course','local-rw-macro-research',").replace(" R:['insurance-illustration-facts-candidate',"," R:['insurance-illustration-facts-candidate','local-ob-insurance-course',")
s=s.replace("const localNote=m.local==='check'?", "const localNote=local(s)&&b.installation_result?.method==='登记既有本机安装'?'已安装并收录。'+b.validation_scope:m.local==='check'?")
s=s.replace("if(b.source_url)links.append", "if(b.source_url&&!b.source_url.startsWith('/Users/'))links.append")
s=s.replace("if(!b.slug)d.append(facts(b,{purpose:'适用场景',workflow:'工作流程',examples:'原始示例'}));","if(!b.slug)d.append(facts(b,{purpose:'适用场景',workflow:'工作流程',...(b.examples===prompt?{}:{examples:'原始示例'})}));")
s=s.replace("if(installed(s))return texts", "if(s.directory.local==='check'&&registered(s))return '请只读核查「'+s.title+'」的本机入口、路径与登记信息，先不要重新安装或执行。';\n if(installed(s))return texts")
s=s.replace("if(b.source_url&&!b.source_url.startsWith('/Users/'))links.append","if(b.source_url&&b.installation_result?.method!=='登记既有本机安装')links.append")
s=s.replace("const score=s=>!term?0:name(s).toLowerCase()===term?0:", "const score=s=>!term?0:name(s).toLowerCase()===term||s.directory.entry===term?0:")
s=s.replace("s.picks.map(pickLabel),author(s)","s.picks.map(pickLabel),author(s)")
js.write_text(s);f.write_text(json.dumps(layers,ensure_ascii=False,indent=2)+'\n')
p=Path('test_layers.py')
s=p.read_text().replace('core=32','core=35').replace(' def test_install_identity(self):',""" def test_local_skill_layers(self):
  for slug in ('deck','rw-macro-research','ob-insurance-course'):
   self.assertEqual(LAYERS['local-'+slug]['tier'],'core')
 def test_install_identity(self):""")
p.write_text(s)
