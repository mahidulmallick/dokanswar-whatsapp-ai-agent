// usage: node exinspect.js <exec.json>  — prints per-node outputs of an n8n execution
const fs=require('fs'); const {parse}=require('/home/claude/n8nrt/node_modules/flatted');
const raw=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const d=typeof raw.data==='string'?parse(raw.data):raw.data;
const rd=d.resultData; if(rd.error) console.log('EXEC ERROR',rd.error.message);
for (const [node,runs] of Object.entries(rd.runData)) for (const r of runs) {
  const items=(r.data&&r.data.main)||[];
  const s=items.map((o,i)=>`out${i}:`+(o||[]).map(it=>JSON.stringify(it.json).slice(0,+process.argv[3]||220)+(it.binary?' +bin':'')).join(' || ')).join('  ');
  console.log('•',node,r.error?('ERROR '+r.error.message):'',s);
}
