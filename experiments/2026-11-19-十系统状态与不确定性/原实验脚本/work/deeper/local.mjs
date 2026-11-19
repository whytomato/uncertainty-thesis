import fs from 'node:fs';
import {instance} from '../../../../2026-11-16/new-chat/work/uml-workflow-tools/node_modules/@viz-js/viz/dist/viz.js';
const viz=await instance();
const root='outputs/状态与不确定性';
const data=JSON.parse(fs.readFileSync(root+'/状态与边.json'));
const maps={};
for(const [k,m] of Object.entries(data)){
 const dot=fs.readFileSync(root+'/图源/'+k+'-full.dot','utf8').split('\n');
 maps[k]={};
 for(const s of m.knownStates){
  const neighbors=new Set([s.id]), edges=new Set();
  m.knownEdges.forEach((e,i)=>{if(e.from===s.id){edges.add('e'+i);neighbors.add(e.to);}});
  const nodeids=new Set(m.knownStates.flatMap((n,i)=>neighbors.has(n.id)?['n'+i]:[]));
  const lines=dot.filter(l=>{const id=l.match(/\[id="([^"]+)"/);return !id||edges.has(id[1])||nodeids.has(id[1]);});
  maps[k][s.id]=viz.renderString(lines.join('\n'),{engine:'dot',format:'svg'}).split('<svg')[1].replace(/^/,'<svg');
 }
}
fs.writeFileSync('work/deeper/local-graphs.json',JSON.stringify(maps));
