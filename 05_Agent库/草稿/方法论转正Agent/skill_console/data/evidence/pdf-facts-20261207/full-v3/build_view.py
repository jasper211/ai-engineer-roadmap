exec(open('/tmp/pdf_dictionary_v3.py').read().split('for x in D[\'facts\']:')[0])
h=(O/'index.html').read_text().replace('完整抽取 V2','独立字段字典 V3').replace('永明计划书，逐项可追溯。','93个独立字段，逐页可追溯。').replace('<button data-view="facts">基础字段</button>','<button data-view="dictionary">独立字段字典</button><button data-view="excluded">缺失与派生项</button><button data-view="facts">旧版基础字段</button>')
h=h.replace('<p class="notice">','<p class="notice">字段计数：主体与产品12、保费与保障20、文档与披露8、年度价值指标17、条款假设与风险36。不同年度／情景不重复计数。最低名义金额数值与计算所得7%不计入93项。<br>')
h=h.replace('<button id="reset">','<label>字段类别<select id="category"><option value="">全部类别</option></select></label><button id="reset">')
h=h.replace('<a href="complete-facts.json"','<a href="字段字典.csv" download>字段字典CSV</a> · <a href="field-dictionary.json" download>字段字典JSON</a> · <a href="../full-v2/index.html">保留的V2</a> · <a href="complete-facts.json"')
(O/'index.html').write_text(h)
s=(O/'view.js').read_text().replace("let view='facts'","let view='dictionary'")
s=s.replace("[['基础字段',D.checks.facts]","[['独立字段',D.dictionary.length]")
s=s.replace("function table(headers,rows)","for(const c of [...new Set(D.dictionary.map(f=>f.category))])$('#category').add(new Option(c,c));\nfunction table(headers,rows)")
s=s.replace("let all=view==='review'?D.rows.filter(r=>r.issues.length):D[view]","let all=view==='review'?D.rows.filter(r=>r.issues.length):view==='excluded'?D.dictionary_excluded:D[view]")
s=s.replace("(!p||r.pdf_page==p)","(!p||r.pdf_page==p||r.pages?.includes(Number(p))||r.evidence?.some(e=>e.pdf_page==p))&&(!$('#category').value||r.category===$('#category').value)")
s=s.replace("if(view==='facts')",'''if(view==='dictionary')out=table(['字段ID／类别','独立字段与定义','取值／单位／适用范围','原文位置／核对状态'],rr.map(f=>[E(f.id)+'<br>'+E(f.category),'<strong>'+E(f.field)+'</strong><p>'+E(f.definition)+'</p>',E(f.value)+'<br><span class="badge">'+E(f.unit)+' · '+E(f.scope)+'</span>','PDF '+E(f.pages.join('、'))+'<p>'+E(f.status)+'</p><button data-field="'+f.id+'">查看字段证据</button>']));
if(view==='excluded')out=rr.map(f=>'<article class="card"><h2>'+E(f.field)+'</h2><p>'+E(f.value??'未披露')+'</p><p class="warn">'+E(f.reason)+'</p>'+ (f.evidence||[]).map(e=>'<pre>'+E(e.original)+'</pre>'+links(e)).join('')+'</article>').join('');
if(view==='facts')''')
s=s.replace("E(r.visual_status)+'<br>'+links(r)","E(r.page_check||r.visual_status)+'<br>对应 '+r.field_count+' 个字段：'+E(r.field_ids?.join('、'))+'<br>'+links(r)")
s=s.replace("document.querySelectorAll('[data-row]').forEach(b=>b.onclick=()=>detail(b.dataset.row));}","document.querySelectorAll('[data-row]').forEach(b=>b.onclick=()=>detail(b.dataset.row));document.querySelectorAll('[data-field]').forEach(b=>b.onclick=()=>fieldDetail(b.dataset.field));}")
s=s.replace("['search','page','scenario']","['search','page','scenario','category']")
pos=s.index("document.querySelectorAll('nav button').forEach(b=>b.onclick")
s=s[:pos]+'''function fieldDetail(id){const f=D.dictionary.find(x=>x.id===id),a=$('#detail');a.hidden=false;a.innerHTML='<button id="close">关闭</button><h2>'+E(f.id)+' · '+E(f.field)+'</h2><p>'+E(f.definition)+'</p><p><b>取值：</b>'+E(f.value)+'</p><p>'+E(f.status)+'</p><p>'+E(f.note_status)+'</p>'+f.evidence.map(e=>'<article class="card"><b>'+E(loc(e))+'</b>'+links(e)+'<pre>'+E(e.original)+'</pre><p class="badge">'+E(e.text_check)+'；'+E(e.visual_check)+'</p><p>'+E(e.note_relation)+'</p>'+e.notes.map(id=>{let n=D.notes.find(n=>n.id===id);return '<details><summary>'+E(id)+' · '+E(loc(n))+'</summary><pre>'+E(n.original)+'</pre>'+links(n)+'</details>'}).join('')+'</article>').join('')+(f.observations?'<h3>全部原表取值（含独立标记的年龄摘要）</h3>'+table(['页／表／情景','时间轴','原表列／值','证据'],f.observations.map(o=>[E(o.pdf_page)+' / '+E(D.schemas[o.table].title)+' / '+E(o.scenario),E(o.axis)+' '+o.period,E(o.column)+' = '+E(o.value),'<button data-observation="'+o.row_id+'">原文与脚注</button>'])):'');$('#close').onclick=()=>a.hidden=true;document.querySelectorAll('[data-observation]').forEach(b=>b.onclick=()=>detail(b.dataset.observation));}
''' +s[pos:]
(O/'view.js').write_text(s)
(O/'view.css').write_text((O/'view.css').read_text()+'\naside{width:min(850px,97vw)}td:nth-child(2){min-width:200px}td p{margin:6px 0}aside .scroll{max-height:55vh}\n')
print(O)
