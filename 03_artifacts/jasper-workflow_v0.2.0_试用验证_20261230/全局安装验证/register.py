import json,hashlib,os,sys,shutil
from pathlib import Path
S,I,J,D=[Path(os.environ[k]) for k in ['S','INST','JW','DEST']]
sys.path.insert(0,str(S))
import app
sid='jasper-workflow-trial-v020'
ev=json.loads((I/'window.json').read_text())
commands=ev['commands']
assert len(commands)==2
for a,(route,primary) in zip(commands,[('ob','ob-insurance-course'),('deck','deck')]):
    r=a['result']
    assert a['exitCode']==0 and str(D/'scripts/workflow.py') in a['command']
    assert r['status']=='preview' and r['version']=='0.2.0' and r['route']==route and r['recommendation']['primary']==primary
assert json.loads((I/'manifest.json').read_text())=={str(f.relative_to(D.parent)):hashlib.sha256(f.read_bytes()).hexdigest() for f in D.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
assert (I/'baseline.txt').read_text().count('PASS')==38 and (I/'scenarios.txt').read_text().count('PASS')==26
before=I/'before'
for t in ['app.js','layers.json']:
 assert (S/t).read_bytes()==(before/t).read_bytes()
assert (J/'index.html').read_bytes()==(before/'index.html').read_bytes()
with app.db() as c:
 row=c.execute('select status,body from skills where id=?',(sid,)).fetchone()
 b=json.loads(row['body']);assert row['status']=='已确认 · 待执行' and b['revision']=='0.2.0'
assert hashlib.sha256(Path(b['package_path']).read_bytes()).hexdigest()==b['package_sha256']
stamp=app.now()
proof='http://127.0.0.1:8769/evidence/jasper-workflow-v020/index.html'
scope='已全局安装。新任务窗口能识别并显式调用 $jasper-workflow，OB 和 Deck 两次流程预览均通过。'
checks='\n'.join((I/k).read_text() for k in ('structure.txt','baseline.txt','scenarios.txt'))
(J/'installed-checks.txt').write_text('全局安装目录复测 · '+stamp+'\n'+checks)
shutil.copyfile(I/'manifest.json',J/'installed-manifest.json')
data={'执行方式':ev['scope'],'核验时间':stamp,'结果':[]}
for a in commands:
 r=a['result']
 data['结果'].append(dict(task=r['task'],exitCode=a['exitCode'],version=r['version'],status=r['status'],route=r['route'],primary=r['recommendation']['primary'],plan=r['plan']))
(J/'window-preview.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
page=(before/'index.html').read_text().replace('试用与验证','全局安装与验证').replace('试用 · 未全局安装','Codex 已全局安装 · 试用版').replace('同一份保险 PDF，按用途选入口','新任务窗口可调用 $jasper-workflow')
page=page.replace('</h1>', '''</h1>
<p>全局目录 <code>~/.codex/skills/jasper-workflow/</code>。8 个文件均与原始 v0.2.0 压缩包一致。原包保留试用版标识。</p>
<blockquote>$jasper-workflow 请根据交付目标推荐合适的 Skill，列出执行顺序、证据和需要我确认的事项。先预览，不执行下游任务。</blockquote>
<section><h2>新窗口调用验证</h2>
<p>新建了一个不关联项目的 Codex 任务。只提供技能名，未提供路径。任务从启动清单识别技能并读取全局入口，两次 plan 均返回 preview，退出码为 0。</p>
<table><tr><th>任务</th><th>首选能力</th></tr>
<tr><td>OB 产品手册和条款</td><td>ob-insurance-course</td></tr>
<tr><td>录音逐字稿做提案 PPT</td><td>deck</td></tr></table>
<p>本次验证了点名调用和流程选择。未测试不点名时的自动触发，未读取真实材料、写入 OB 或生成 PPT。</p>
<nav><a href="window-preview.json">新窗口结果</a><a href="installed-checks.txt">安装后 64 项检查</a><a href="installed-manifest.json">文件校验清单</a><a href="/#installed">本机已安装</a></nav></section>
<section><h2>保险资料的选用示例</h2></section>''',1).replace('跨步骤任务如何试用','其他环境如何试用原包').replace('下载 v0.2.0 试用包','下载 v0.2.0 原包')
(J/'index.html').write_text(page)
meta=json.loads((S/'layers.json').read_text())
meta[sid]['reason']='按交付目标编排任务，保留证据和确认记录。安装与验证见条目详情。'
(S/'layers.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
t=(S/'app.js').read_text()
t=t.replace("const localNote=local(s)&&b.installation_result?.method===","const localNote=installed(s)&&registered(s)&&b.installation_result?.new_window_verified?b.validation_scope:local(s)&&b.installation_result?.method===")
t=t.replace("link(b.source_url,b.source_url.includes('/evidence/')?","link(b.source_url,b.installation_result?.new_window_verified?'查看安装与调用验证':b.source_url.includes('/evidence/')?")
t=t.replace("if(trial(s)&&['jasper-workflow-trial-v020','insurance-illustration-facts-candidate'].includes(s.id))","if(trial(s)&&s.id==='insurance-illustration-facts-candidate')")
assert t.count('new_window_verified')==2
(S/'app.js').write_text(t)
result=dict(id=sid,revision='0.2.0',success=True,verified=True,new_window_verified=True,method='Skill Installer · 已核对的本地包',installed_path=str(D),evidence=proof,package_sha256=b['package_sha256'],verified_at=stamp)
assert app.record_result(result)=='已接入'
with app.db() as c:
 c.execute('BEGIN IMMEDIATE')
 b=json.loads(c.execute('select body from skills where id=?',(sid,)).fetchone()[0])
 b.update(title='Jasper Workflow｜统一工作流 jasper-workflow v0.2.0',status='已接入',installation_status='Codex 用户级全局安装 · v0.2.0 试用版',validation_scope=scope,verification='8 个文件与原包一致，结构验证、38 项基础检查和 26 项场景测试通过。'+scope,verified_at=stamp,summary='在新任务窗口用 $jasper-workflow 选择工作流程，组织已有技能并保留证据。已通过 OB 资料和录音提案两次调用预览。',examples='$jasper-workflow 请根据本次交付目标选择合适的 Skill，列出执行顺序、需要保留的证据和人工确认事项。先预览，暂不执行下游操作。',limitations='本次验证了点名调用与流程预览。未测试自动触发和真实项目成品。下游技能、资料及授权按任务核对。',compatibility='本机 Codex 可按名称调用。其他环境可下载原包，按路径使用。',install_ready=False,source_skill_path=b['skill_path'],skill_path=str(D/'SKILL.md'),evidence=proof)
 c.execute('update skills set title=?,body=?,updated=? where id=?',(b['title'],json.dumps(b,ensure_ascii=False),app.now(),sid))
 c.execute('update materials set note=? where id=?',('v0.2.0 原包保留 · Codex 已全局安装，新窗口显式调用通过',sid))
 assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
print('recorded',sid,stamp)
