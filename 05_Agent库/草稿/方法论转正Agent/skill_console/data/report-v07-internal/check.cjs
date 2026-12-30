const d=JSON.parse(require('fs').readFileSync('input.json'));const check=require('../evidence/report-v07/report-trial/scripts/check.cjs')
for(let i=0;i<60;i++)try{check(d);break}catch(e){console.log(e.message);break}
