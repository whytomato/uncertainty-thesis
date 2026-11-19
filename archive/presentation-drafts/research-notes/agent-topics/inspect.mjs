import fs from 'node:fs/promises';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const p=await PresentationFile.importPptx(await FileBlob.load('/Users/whytomato/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-simple-light-mode/assets/reference.pptx'));
let b=await p.export({format:'png',montage:true,scale:0.2});await fs.writeFile('work/agent-topics/template.png',new Uint8Array(await b.arrayBuffer()));
for(let i of [4,5]) {let s=p.slides.items[i];console.log('SLIDE',i+1); for(let x of s.shapes.items) console.log(x.id,JSON.stringify(x.position),String(x.text),JSON.stringify(x.text.style));let b=await p.export({slide:s,format:'png',scale:1});await fs.writeFile(`work/agent-topics/template-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}
