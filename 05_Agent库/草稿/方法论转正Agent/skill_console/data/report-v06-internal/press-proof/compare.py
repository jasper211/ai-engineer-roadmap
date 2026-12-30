import pymupdf as f,os
from pathlib import Path
from base64 import b64encode
html="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>富强财富 · 逐页对照</title><style>
[hidden]{display:none!important}body{background:#eae9e5;color:#27241f;font:15px/1.5 system-ui;margin:0}
header{position:sticky;top:0;z-index:2;padding:13px 3vw;background:#fff;border-bottom:1px solid #ccc;display:flex;align-items:center;gap:12px;flex-wrap:wrap}b{font-size:17px}nav{display:flex;gap:4px}button{background:#f2f1ed;border:0;cursor:pointer;border-radius:4px;padding:7px 12px;font:inherit;color:inherit}button[aria-pressed=true]{color:white;background:#942321}small{margin-left:auto;color:#655e57}main{display:flex;align-items:start;gap:1.4vw;padding:0 2vw 24px}figure{margin:0;flex:1;min-width:0}img{display:block;width:100%;box-shadow:0 2px 8px #0002;cursor:zoom-in}figcaption{padding:10px 0;font-weight:600}p{margin:16px 2vw 2px;color:#534d46}dialog{padding:0;border:0;width:min(1100px,96vw);max-height:96vh}dialog img{cursor:zoom-out}dialog::backdrop{background:#121110cc} @media(max-width:720px){main{display:block}small{display:none}button{padding:5px 8px;font-size:13px}header{gap:6px}}</style>
<header><b>富强财富 · 逐页对照</b><nav id="page"></nav><nav id="mode"></nav><small>R3 内部传阅　·　点击页面放大</small></header><p id="tip"></p><main>"""
for v,(title,path) in enumerate([('原报告',os.environ['P']),('上次试排 · v0.6','../comparison/report.pdf'),('本次重排 · 独立审阅稿','proof.pdf')]):
 d=f.open(path)
 assert len(d)==4
 html+='<figure><figcaption>'+title+'</figcaption>'
 for j,p in enumerate(d):
  jpg=p.get_pixmap(matrix=f.Matrix(2.35,2.35)).tobytes('jpeg',jpg_quality=91)
  html+=f'<img alt="{title} 第{j+1}页" src="data:image/jpeg;base64,'+b64encode(jpg).decode()+'">'
 html+='</figure>'
html+="""</main><dialog><img alt="放大阅读"></dialog><script>
let i=0,m=0
const $=s=>document.querySelector(s)
const captions=['刊头与首个标的。核查六项口径和三条传阅边界，保单张数单列。','收购与客户流失。比较试算、接待经过、顾问的四项失误与不同费率说法。','顾问训练。检查分阶段安排、材料缺口，以及样本比例与盲测参考值的区别。','分工和时间。检查七项行动、责任人、拟议期限与归档说明。']
const d=$('dialog')
d.onclick=()=>d.close()
function nav(id,items,active,fn){$(id).replaceChildren(...items.map((s,j)=>{let b=document.createElement('button');b.textContent=s;b.setAttribute('aria-pressed',j===active);b.onclick=()=>{fn(j);show();window.scrollTo(0,0)};return b}))}
function show(){
nav('#page',['第 1 页','第 2 页','第 3 页','第 4 页'],i,j=>i=j)
nav('#mode',['原稿与重排','三版同看','只看重排'],m,j=>m=j)
$('#tip').textContent=captions[i]
document.querySelectorAll('figure').forEach((f,k)=>{f.hidden=m===0?k===1:m===2?k!==2:false;f.querySelectorAll('img').forEach((img,j)=>{img.hidden=i!==j;img.onclick=()=>{d.firstChild.src=img.src;d.showModal();d.scrollTop=0}})})
}
show()
</script></html>"""
Path('compare.html').write_text(html)
