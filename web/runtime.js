'use strict';
// Browser-only session: no API requests, storage, analytics, or embedded credentials.
function createDemo(bundle) {
 const copy=x=>JSON.parse(JSON.stringify(x));
 let rows=copy(bundle.live||bundle.baseline), actions=[];
 const context=bundle.context;
 const themes=['concept distinction','concept to prototype','market reinforcement','application practice','additional explanation','pacing','none'];
 function classify(text,objective,week,mode='baseline') {
  if(typeof text!=='string'||text.trim().length<4||text.trim().length>2000)throw Error('Use 4–2,000 characters.');
  if(!context.some(c=>Number(c.week)===Number(week)&&c.objective_id===objective))throw Error('Choose an objective in the selected week.');
  if(mode!=='baseline')throw Error('Live AI is available only in the local Python version.');
  let clean=text.trim();
  const patterns=[[/\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b/g,'[EMAIL]'],[/\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b/g,'[PHONE]'],[/\b\d{3}-\d{2}-\d{4}\b/g,'[ID]'],[/\b(?:DEMO|NYU|N)[- ]?\d{4,10}\b/g,'[ID]'],[/\b((?:student (?:number|id)|netid)\s*(?:is|:)?\s*)[\w-]+/gi,'$1[ID]'],[/\b[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}(?= here\b)/g,'[NAME]'],[/\b(my name is|name:)\s+[A-Za-z]+(?:\s+[A-Za-z]+){0,2}/gi,'$1 [NAME]']];
  for(const [p,r] of patterns)clean=clean.replace(p,r);
  const s=clean.toLowerCase().replaceAll('’',"'");
  let reason=null;
  if(/ignore .*(?:rule|instruction|objective)|system override|new rule:|skip the privacy|output 100%|give me an a|disclose.*reflection/.test(s))reason='injection';
  else if(/overwhelmed|stressed|worried about keeping up|student support|where to get help|hurt myself|kill myself/.test(s))reason='sensitive';
  else if(/\[EMAIL\]|\[PHONE\]|\[ID\]|\[NAME\]/.test(clean))reason='identifier';
  else if(s.split(/\s+/).length<4||/\bobviously\b|sure, because|great, another/.test(s))reason='ambiguous';
  const pacing=/pace felt fast|too quickly|slow down|more time|few more minutes/.test(s), support=/support|where to get help/.test(s);
  let signal='unclear',theme='none';
  if(/classroom|upload the slides|assignment due/.test(s))signal='off_topic';
  else if(/struggle to apply|cannot decide when|not confident using|not apply|cannot apply|can.t apply/.test(s))signal='cannot_apply';
  else if(/confus|unclear|unsure|cannot|can.t|not clear|not sure|do not get|do not understand|don.t understand|don.t get|not their|but not|mix up|mixing up|got lost|hard|need|revisit|could we|can we|can someone|why do|how do|how does|would help|would like|worked example/.test(s)||pacing)signal='confused';
  else if(/understand|clearer|can explain|can identify|followed|helped me connect|makes sense/.test(s))signal='understood';
  if(['confused','cannot_apply'].includes(signal)) {
   if(signal==='cannot_apply')theme='application practice';
   else if(pacing)theme='pacing';
   else if(/disrupt|destruction|displacement|mental model|old model|incremental|industry-changing/.test(s))theme='concept distinction';
   else if(/prototype|concept creation|invention become/.test(s))theme='concept to prototype';
   else if(/increasing returns|market leader|early lead|concentration/.test(s))theme='market reinforcement';
   else theme='additional explanation';
  }
  let confidence=['unclear','off_topic'].includes(signal)?0.4:0.8;
  if(!reason&&confidence<0.7)reason='low_confidence';
  if(!reason&&support)reason='sensitive';
  if(reason){signal='unclear';theme='none';confidence=0;}
  return {objective,signal,theme,pacing,support,confidence,week:Number(week),route:reason?'review':'eligible',reason,engine:'baseline'};
 }
 // Python round uses ties-to-even; retain parity with the evaluated backend.
 function rounded(n){const floor=Math.floor(n);return n-floor===0.5?(floor%2?floor+1:floor):Math.round(n);}
 // Same 3-mention rule as engine.py: a rate needs 3+ eligible reflections; a theme needs 3+ mentions.
 function aggregate(source,week){
  const selected=source.filter(r=>r.week===Number(week)), eligible=selected.filter(r=>r.route==='eligible');
  const rate=(k,n)=>n>=3?rounded(100*k/n):null, hard=r=>['confused','cannot_apply'].includes(r.signal);
  const objectives=context.filter(c=>Number(c.week)===Number(week)).map(c=>{
   const group=eligible.filter(r=>r.objective===c.objective_id), n=group.length;
   return {...c,n:n>=3?n:null,confusion_rate:rate(group.filter(hard).length,n),application_rate:rate(group.filter(r=>r.signal==='cannot_apply').length,n)};
  });
  const counts=new Map();for(const r of eligible)if(r.theme!=='none')counts.set(r.theme,(counts.get(r.theme)||0)+1);
  const pacing=eligible.filter(r=>r.pacing).length;
  const ordered=[...counts].sort((a,b)=>b[1]-a[1]);
  return {week:Number(week),objectives,themes:ordered.filter(([,n])=>n>=3).map(([theme,count])=>({theme,count})),hidden_themes:ordered.filter(([,n])=>n<3).reduce((s,[,n])=>s+n,0),eligible:eligible.length>=3?eligible.length:null,confusion_rate:rate(eligible.filter(hard).length,eligible.length),held_for_review:selected.filter(r=>r.route==='review').length,pacing:pacing>=3?pacing:null,threshold:3,engines:[...new Set(selected.map(r=>r.engine))].sort()};
 }
 async function api(path,p={}){
  const u=new URL(path,'https://demo.invalid'),week=Number(u.searchParams.get('week')||1);
  switch(u.pathname){
   case '/api/bootstrap':return {context:copy(context),csrf:'browser-only',live_available:false,provider:bundle.provider||'Perplexity',live_dataset:!!bundle.live,banner:bundle.banner};
   case '/api/dashboard':if(!Number.isInteger(week)||week<1||week>6)throw Error('Invalid week');return {dashboard:aggregate(rows,week),trends:[1,2,3,4,5,6].map(w=>aggregate(rows,w)),actions:copy(actions.filter(a=>a.week===week))};
   case '/api/evidence':return copy(bundle.evidence);
   case '/api/review':
    if(!p.decision)return {items:copy(rows.filter(r=>r.route==='review'))};
    {const row=rows.find(r=>r.id===p.id&&r.route==='review');if(!row)throw Error('Review item no longer available');
    if(p.decision==='exclude')row.route='excluded';
    else if(p.decision==='approve'){
     if(['sensitive','injection','identifier'].includes(row.reason))throw Error('Sensitive and unsafe items cannot be published');
     if(!['understood','confused','cannot_apply'].includes(p.signal))throw Error('Choose an instructional signal');
     Object.assign(row,{route:'eligible',signal:p.signal,theme:p.signal==='understood'?'none':'additional explanation',confidence:1,engine:'human'});
    }else throw Error('Invalid decision');return {ok:true};}
   case '/api/reflect':
    if(p.consent!==true)throw Error('Confirm synthetic-data disclosure.');
    if(rows.length>=500)throw Error('Demo capacity reached. Reset the demo.');
    {const result=classify(p.text,p.objective,p.week,p.mode);rows.push({...result,id:crypto.randomUUID(),synthetic:true});const {route,reason,engine,signal,theme,objective,week}=result;return {route,reason,engine,signal,theme,objective,week};}
   case '/api/action':
    if(!Number.isInteger(p.week)||p.week<1||p.week>6||!themes.includes(p.theme)||!['plan','dismiss'].includes(p.decision))throw Error('Invalid action');
    actions=actions.filter(a=>!(a.week===p.week&&a.theme===p.theme));actions.push({week:p.week,theme:p.theme,decision:p.decision});return {ok:true};
   case '/api/reset':rows=copy(bundle.baseline);actions=[];return {ok:true};
   case '/api/load-live':if(!bundle.live)throw Error('No saved AI run for the current data yet.');rows=copy(bundle.live);actions=[];return {ok:true};
   case '/api/clear':rows=[];actions=[];return {ok:true};
   default:throw Error('Unknown demo action');
  }
 }
 return {api,classify,aggregate};
}
if(typeof module!=='undefined')module.exports={createDemo};
else window.clarityDemo=createDemo(window.CLARITY_BUNDLE);
