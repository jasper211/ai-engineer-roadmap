const check=require('./check.cjs'),assert=require('node:assert/strict')
const sample=()=>structuredClone(require('../examples/press.json'))
const pages=check(sample())
assert.equal(pages.length,2)
assert(pages.join('').includes('净支出')&&!pages.join('').includes('物料二十'))
for(const [fn,re] of [
 [d=>d.pages[0].columns.pop(),/两栏/],
 [d=>d.pages[0].covers.pop(),/未映射/],
 [d=>d.expectedActions++,/原始任务/],
 [d=>d.pages[0].columns[0][4].widths[0]++,/表宽/],
 [d=>d.pages[0].columns[0][4].rows[1].pop(),/行列/],
 [d=>d.pages[0].columns[1][4].nodes=[],/缺行/],
 [d=>d.pages[0].columns[1][4].nodes[0][0]='两成',/手写/],
 [d=>d.headline='成本45万',/手写/],
 [d=>delete d.pages[0].credit,/空白/],
 [d=>delete d.running,/空白/],
 [d=>d.pages[1].columns[1][3].ids.pop(),/未列全/],
 [d=>d.pages[0].columns[0][0].also=['invalid'],/来源缺失/],
 [d=>d.layout='foo',/未知版式/]
]){const d=sample();fn(d);assert.throws(()=>check(d),re);console.log('PRESS PASS',re)}
