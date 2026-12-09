const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'..');
const {createDemo}=require('../web/runtime.js');
const sandbox={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(root,'docs/demo/bundle.js'),'utf8'),sandbox);
const bundle=JSON.parse(JSON.stringify(sandbox.window.CLARITY_BUNDLE));
const demo=createDemo(bundle);
const fixtures=JSON.parse(fs.readFileSync(path.join(root,'data/reflections.json')));
for(const r of fixtures){
 const actual=demo.classify(r.reflection_text,r.objective_selected,r.week);
 const expected=bundle.baseline.find(x=>x.id===r.record_id);
 const {id,synthetic,...fields}=expected;
 assert.deepEqual(actual,fields,r.record_id);
}
// The dashboard data (saved AI run if present, else rules) must aggregate the same in JS and Python.
const shown=bundle.live||bundle.baseline;
fs.writeFileSync('/tmp/cl_rows.json',JSON.stringify(shown));
const expected=JSON.parse(execFileSync('python3',['-c',"import json; from engine import aggregate; r=json.load(open('/tmp/cl_rows.json')); print(json.dumps([aggregate(r,w) for w in range(1,7)]))"],{cwd:root}));
for(let w=1;w<=6;w++)assert.deepEqual(demo.aggregate(shown,w),expected[w-1]);
(async()=>{
 assert.equal((await demo.api('/api/bootstrap')).live_available,false);
 await demo.api('/api/clear');
 assert.equal((await demo.api('/api/dashboard?week=1')).dashboard.eligible,null);
 const objective=bundle.context.find(c=>Number(c.week)===1).objective_id;
 for(let i=0;i<3;i++)await demo.api('/api/reflect',{text:'I cannot apply this concept to a company.',objective,week:1,mode:'baseline',consent:true});
 assert.equal((await demo.api('/api/dashboard?week=1')).dashboard.eligible,3);
 const r=await demo.api('/api/reflect',{text:'My email is fictional@example.com for this exercise.',objective,week:1,consent:true});
 assert.equal(r.route,'review');
 const item=(await demo.api('/api/review')).items[0];
 assert.equal(item.reason,'identifier');
 await assert.rejects(demo.api('/api/review',{id:item.id,decision:'approve',signal:'understood'}));
 await demo.api('/api/review',{id:item.id,decision:'exclude'});
 assert.equal((await demo.api('/api/review')).items.length,0);
 await demo.api('/api/action',{week:1,theme:'application practice',decision:'plan'});
 assert.equal((await demo.api('/api/dashboard?week=1')).actions.length,1);
 await demo.api('/api/reset');
 assert.equal((await demo.api('/api/dashboard?week=1')).actions.length,0);
 if(bundle.live){await demo.api('/api/load-live');assert.deepEqual((await demo.api('/api/dashboard?week=1')).dashboard,expected[0]);}
 else await assert.rejects(demo.api('/api/load-live'));
 assert.equal(JSON.stringify(await demo.api('/api/review')).includes('fictional@example.com'),false);
 console.log('PASS: 120 classifier comparisons, 6 weekly dashboard comparisons (JS = Python), browser submission/review/actions/reset flows.');
})().catch(e=>{console.error(e);process.exitCode=1;});
