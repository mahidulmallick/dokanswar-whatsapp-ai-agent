// Builds the updated workflow but keeps the live data (profile, AI key, orders) and the live Settings values.
const fs=require('fs');
const [,,livePath,newPath,outPath]=process.argv;
let live=JSON.parse(fs.readFileSync(livePath,'utf8')); if(Array.isArray(live)) live=live[0];
const out=JSON.parse(fs.readFileSync(newPath,'utf8'));
out.id=live.id; out.staticData=live.staticData||null;
const S='⚙️ Settings';
const ls=live.nodes.find(n=>n.name===S), ns=out.nodes.find(n=>n.name===S);
if(ls&&ns){const lv=Object.fromEntries(ls.parameters.assignments.assignments.map(a=>[a.name,a.value]));
  for(const a of ns.parameters.assignments.assignments) if(lv[a.name]!==undefined && lv[a.name]!=='') a.value=lv[a.name];}
fs.writeFileSync(outPath,JSON.stringify(out)); console.log('merged; staticData kept:', !!out.staticData, 'nodes:', out.nodes.length);
