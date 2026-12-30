// Fixed A4 geometry. No external assets or untrusted SVG.
module.exports=(g,e)=>{
 const line=d=>'<path d="'+d+'" stroke="#8f443b" stroke-width="1.5" fill="none"/>'
 const box=(x,y,t,accent=false)=>'<rect x="'+x+'" y="'+y+'" width="160" height="38" rx="3" fill="'+(accent?'#8d3027':'#f6f3ed')+'"/><text x="'+(x+80)+'" y="'+(y+24)+'" text-anchor="middle" font-size="14" fill="'+(accent?'white':'#292723')+'">'+e(t)+'</text>'
 let s=box(4,39,g.start,true)+line('M164 58 H196 V24 H235 M196 58 V92 H235 M228 20 L235 24 L228 28 M228 88 L235 92 L228 96')
 s+=box(236,5,g.upper)+box(236,73,g.lower)
 if(g.kind==='compare')s+=line('M396 24 H432 V92 H396 M432 58 H470 M463 54 L470 58 L463 62')+box(471,39,g.end,true)
 else s+=line('M396 24 H470 M396 92 H470 M463 20 L470 24 L463 28 M463 88 L470 92 L463 96')+box(471,5,g.yes)+box(471,73,g.no)
 return '<figure><small>'+e(g.caption)+'</small><svg style="width:100%;display:block" viewBox="0 0 636 116">'+s+'</svg><figcaption>'+e(g.meaning)+'</figcaption></figure>'
}
