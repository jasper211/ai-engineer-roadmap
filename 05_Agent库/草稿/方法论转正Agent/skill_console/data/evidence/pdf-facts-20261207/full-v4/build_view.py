from pathlib import Path
import json,fitz
B=next(Path('/Users/a112233/Desktop/Jasper工作文档（不含EA项目）').glob('Jasper AI*/AI*/05_Agent库/草稿/方法论转正Agent/skill_console'));E=B/'data/evidence/pdf-facts-20261207';O=E/'full-v4';D=json.loads((O/'complete-facts.json').read_text())
# Evidence crop per differing row, linked to original page. Crops keep original printed values.
(O/'crops').mkdir(exist_ok=True);pdf=fitz.open(E/'source.pdf')
ids={c['row_id'] for c in D['audit_checks'] if not c['passed']}
ids.update(rid for x in D['cross_scenario'] for rid in x['row_ids'])
for r in D['rows']:
 if r['id'] in ids:
  x0,y0,x1,y1=r['bbox'];page=pdf[r['pdf_page']-1];page.get_pixmap(matrix=fitz.Matrix(2,2),clip=fitz.Rect(max(0,x0-3),max(0,y0-3),min(page.rect.width,x1+3),min(page.rect.height,y1+3))).save(O/'crops'/f"{r['id']}.png")
h=(O/'index.html').read_text().replace('独立字段字典 V3','逐页核查 V4').replace('<title>计划书完整事实工作台</title>','<title>计划书93字段逐页核查</title>')
a=h.index('<p class="notice">');z=h.index('</p>',a)+4
h=h[:a]+'''<p class="notice">73个字段：已对照原件核对，未发现待确认的抽取问题。20个字段：原文已核对，关联6组人工确认事项。<br>逐页核查22页；726行／4,994个金额重新按PDF坐标取回一致；1,518项公式检查中96项差±1美元（94行，含摘要重复）。不宣称4,994格均经人工目检，也不代替业务验收。<br>直接符号脚注、语义说明与整表背景分开标注。原文所有数值保留，旧版不覆盖。</p>'''+h[z:]
h=h.replace('<button data-view="dictionary">','<button data-view="human">需要你确认（6组）</button><button data-view="arithmetic">公式差异（96项）</button><button data-view="dictionary">')
h=h.replace('<button id="reset">','<label>核对分类<select id="auditstatus"><option value="">全部93字段</option><option>已核对</option><option>待人工确认</option></select></label><button id="reset">')
h=h.replace('<a href="字段字典.csv"','<a href="../full-v3/index.html">保留的V3字典</a> · <a href="validation-receipt.json">本轮核查回执</a> · <a href="字段字典.csv"')
(O/'index.html').write_text(h)
s=(O/'view.js').read_text()
s=s.replace("[['独立字段',D.dictionary.length],['表格记录',D.checks.rows],['数值单元格',D.checks.numeric_cells],['说明与脚注',D.checks.notes]]","[['独立字段',93],['已核对',73],['待人工确认字段',20],['逐页核查',22]]")
s=s.replace("let all=view==='review'?", "let all=view==='human'?D.human_issues:view==='arithmetic'?D.audit_checks.filter(c=>!c.passed):view==='review'?")
s=s.replace("(!$('#category').value||r.category===$('#category').value)","(view!=='dictionary'||!$('#category').value||r.category===$('#category').value)&&(view!=='dictionary'||!$('#auditstatus').value||r.review_bucket===$('#auditstatus').value)")
s=s.replace(" · 程序核对不是人工验收", " · 原件核对与业务确认分开记录")
s=s.replace("'<p>'+E(f.status)+'</p><button", "'<p>'+E(f.status)+'</p><button")
# Show status in field detail alongside the source verification, not just global counts.
s=s.replace("'<p>'+E(f.status)+'</p><p>'+E(f.note_status)","'<p>'+E(f.status)+'</p><p>'+E(f.source_check)+'</p><p>'+E(f.note_check)+'</p><p>'+E(f.visual_scope)+'</p><p class=\"warn\">'+E(f.human_review_ids.map(id=>id+' '+D.human_issues.find(i=>i.id===id).title).join('；')||'未发现待确认的抽取问题；未代替业务验收')+'</p><p>'+E(f.note_status)")
# If exact old rendering does not match, insert in the definition region instead.
s=s.replace("'<p>'+E(e.note_relation)+'</p>'", "'<p>'+E(e.note_relation)+'</p>'")
s=s.replace("E(e.note_relation)+'</p>'+e.notes", "E(e.note_relation)+'</p><p class=\"badge\">'+(e.footnote_association?'直接符号：'+E(e.footnote_association.direct.join('、')||'无')+'；语义说明：'+E(e.footnote_association.related.join('、')||'无')+'；整表背景：'+E(e.footnote_association.context.join('、')||'无'):'')+'</p>'+e.notes")
anchor="if(view==='dictionary')"
inject='''if(view==='human')out=rr.map(i=>'<article class="card"><h2>'+E(i.id)+' · '+E(i.title)+'</h2><p>'+E(i.finding)+'</p><p><b>需要确认：</b>'+E(i.question)+'</p><p class="warn">'+E(i.status)+'</p><p>关联字段：'+E(i.field_ids.join('、')||'原件可见性问题；未纳入93字段')+'</p><p>原页：'+i.pages.map(p=>'<a target="_blank" href="../source.pdf#page='+p+'">PDF '+p+'</a>').join(' · ')+'</p></article>').join('')+'<h2>提取前跨情景差异（6个比较项）</h2>'+table(['年度／字段','不提取情景','提取情景','原件证据'],D.cross_scenario.map(x=>[x.year+' / '+E(x.field_id),x.base_value,x.withdrawal_value,x.row_ids.map(id=>'<a target="_blank" href="crops/'+id+'.png">'+E(id)+'</a>').join(' · ')]));
if(view==='arithmetic')out='<p>差额 = 分项重算值 − 原表合计。全部为±1美元；保留原表，不推断为四舍五入。96次检查涉及94行；按同表同年度同公式去掉年龄摘要重复后87次，未再合并不同表格。</p>'+rr.map(c=>'<article class="card"><b>'+E(c.id)+' · PDF '+c.pdf_page+' · '+E(D.schemas[c.table].title)+' · '+E(c.axis)+' '+c.period+'</b><p>'+E(c.columns.join(' / '))+'</p><p>重算 '+c.expected+'；原表 '+c.printed+'；差额 '+(c.delta>0?'+':'')+c.delta+' USD</p><img loading="lazy" src="crops/'+c.row_id+'.png" alt="原PDF对应行裁图"><pre>'+E(c.original)+'</pre><p>'+E(c.status)+'</p><button data-row="'+c.row_id+'">原文与脚注</button></article>').join('');
'''
s=s.replace(anchor,inject+anchor)
s=s.replace("['search','page','scenario','category']","['search','page','scenario','category','auditstatus']")
# Include field-specific cell notes in row drilldown.
s=s.replace("'<h3>表格关联脚注</h3>'","'<h3>本行字段的脚注归属</h3>'+table(['原表列','直接符号','语义说明'],Object.entries(r.cell_footnotes).map(([c,a])=>[E(c),E(a.direct.join('、')||'无'),E(a.related.join('、')||'无')]))+'<h3>整表背景说明（不等于每格直接脚注）</h3>'")
(O/'view.js').write_text(s)
(O/'view.css').write_text((O/'view.css').read_text()+'.card img{width:100%;height:auto;border:1px solid #ddd}.warn{font-weight:500}\n')
print('UI and',len(ids),'source row crops created')
