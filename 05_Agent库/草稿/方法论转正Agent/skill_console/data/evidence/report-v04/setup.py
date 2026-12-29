from pathlib import Path
import json
s=Path('scripts/check.cjs')
t=s.read_text().replace('of d.pages.entries()', 'of d.pages.concat(d.appendix||[]).entries()')
s.write_text(t.rstrip()[:-1]+" require('./quality.cjs')(d)\n}\n")
s=Path('scripts/filing.cjs')
t=s.read_text().replace('let k=0','const mainCount=d.pages.length;d.pages=d.pages.concat(d.appendix);let k=0').replace("a+='<p>'+e(p.lead)","if(i>=mainCount)a+='<h3>专业附录　'+(i-mainCount+1)+'</h3>'\n a+='<p>'+e(p.lead)").replace(' if(b.flow)'," if(b.graph)a+=require('./visual.cjs')(b.graph,e)\n if(b.flow)").replace("cost:'资源投入'","priority:'优先次序',cost:'资源投入',cap:'投入上限'")
t=t.replace('}finally{',"""for(const [name,range] of [['brief','1-'+mainCount],['appendix',(mainCount+1)+'-'+d.pages.length]])await pg.pdf({path:f(name+'.pdf'),pageRanges:range,preferCSSPageSize:true,printBackground:true})
}finally{""")
s.write_text(t)
s=Path('examples/filing.json');d=json.loads(s.read_text());p=d['pages'][0];b,c=p['blocks']
p['evidence'][0].update(scope='两个模拟期间',limit='不能判断加班或因果',anchor='按时完成的份数')
for o in [b,c]:
 for k in ['lanes','stages','takeaway']:o.pop(k,None)
b.update(graph=dict(kind='compare',caption='图一　同一任务分别记录制作和复核时间',start='固定任务编号',upper='编辑登记用时',lower='复核登记用时',end='合并同案记录',meaning='两段人工用时分别核算。并发处理时，合计人时不能当作交付时长。'))
c['decision'].update(priority='先补计时，再判断是否扩围。',cap='仅用现有人手。工时上限待运营负责人核定，未核定前不启动。',cost='一次性调整台账，持续记录编辑和复核工时。费用及挤占的排期待核。')
d['inventory']=['任务登记','复核记录','自动扩围']
d['appendix']=[dict(lead='试点范围与取证方法。以下均为模拟方案，尚未执行。',blocks=[dict(heading='哪些环节继续使用，哪些需要补测',text='以同一任务编号配对。给编辑和复核人分别计时，另记等待、退回和返工。',caption='表一　业务环节与处置建议',table=[['环节','现状与缺口','处置及优先级','验证责任与条件'],['任务登记','有交付量，未记录难度','优先补记，沿用台账','编辑按派单记录复核'],['复核记录','无法分离返工时间','优先试测，单独计时','复核人检查缺失记录'],['自动扩围','缺少成本依据','暂缓，避免占用产能','运营负责人另行审议']],readout='只知道准时交付量，无法计算单位人工成本。'),dict(heading='决定是否继续观察',text='净节省人时按同类任务的原人工用时减试点人工用时，再乘业务量。若登记和返工已计入试点用时，不再重复扣除。',graph=dict(kind='gate',caption='图二　样本能否进入比较',start='检查配对条件',upper='难度和工时齐全',lower='缺失或不可比',yes='提交同类对照',no='补录后再审',meaning='只有同类样本才计算差异。保留缺失清单，防止只报告有利结果。'))],note='待确认具体样本数、工时上限及复议日期。',source='模拟交付记录及试点设计假设',evidence=[dict(claim='缺少工时记录',anchor='工时',source='facts.txt 第一行',status='模拟',basis='未登记人工时间',scope='模拟试点',limit='无成本结论',values=[])])]
s.write_text(json.dumps(d,ensure_ascii=False,indent=2))
