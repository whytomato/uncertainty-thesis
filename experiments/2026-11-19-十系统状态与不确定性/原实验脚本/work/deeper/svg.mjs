import fs from 'node:fs';import path from 'node:path';
import {instance} from '../../../../2026-11-16/new-chat/work/uml-workflow-tools/node_modules/@viz-js/viz/dist/viz.js';
const engine=await instance();
const dir='outputs/状态与不确定性/图源';
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.dot'))){
 const result=engine.renderString(fs.readFileSync(path.join(dir,f),'utf8'),{engine:'dot',format:'svg'});
 fs.writeFileSync(path.join(dir,f.replace('.dot','.svg')),result);
}
