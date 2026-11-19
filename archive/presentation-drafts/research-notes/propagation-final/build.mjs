import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile,FileBlob} from '@oai/artifact-tool';
const B='/Users/whytomato/Documents/Codex/2026-09-09/diao', W=B+'/work/propagation-final';
const K='/Users/whytomato/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations';
const F='Arial Unicode MS';
const ds=JSON.parse(await fs.readFile(W+'/content.json','utf8'));
const p=Presentation.create({slideSize:{width:1280,height:720}});const owners=[];
function tx(sl,t,x,y,w,h,size=27,color='#263F4D',bold=false){let z=sl.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});z.text=t;z.text.style={typeface:F,fontSize:size,color,bold,autoFit:'none',verticalAlignment:'middle'};}
for(let i=0;i<ds.length;i++){let d=ds[i],sl=p.slides.add();sl.background.fill='#FBFCFC';tx(sl,d.title,60,35,1160,72,43,'#14384E',true);tx(sl,d.sub,60,113,1160,64,d.sub.length>70?21:24,'#52727F');
if(d.table){owners.push(i+1);let v=d.table,n=v.length,c=v[0].length,h=420;let widths=c===4?[200,230,230,500]:[230,465,465];let t=sl.tables.add({rows:n,columns:c,left:60,top:187,width:1160,height:h,values:v,columnWidths:widths});for(let r=0;r<n;r++){t.rows[r].height=r===0?52:(h-52)/(n-1);for(let j=0;j<c;j++){let ce=t.getCell(r,j);ce.fill=r===0?'#163A50':r%2?'#FFFFFF':'#EDF3F4';ce.text.style={typeface:F,fontSize:22,color:r===0?'#FFFFFF':'#263F4D',bold:r===0};}}t.cells.block({row:0,column:0,rowCount:n,columnCount:c}).assign({margins:{left:13,right:10,top:6,bottom:6},anchor:'center'});}
if(d.rows)d.rows.forEach(([label,body],k)=>{tx(sl,label,60,181+k*83,255,72,26,'#087383',true);tx(sl,body,340,181+k*83,875,78,26)});
if(d.extra)tx(sl,d.extra,60,530,1160,69,25);
tx(sl,d.bottom,60,615,1160,56,22,'#80512A');tx(sl,String(i+1).padStart(2,'0'),1175,681,50,25,18,'#708590');sl.speakerNotes.textFrame.setText((d.notes||'')+'\n\n来源\n'+d.sources.join('\n'));}
await fs.writeFile(W+'/content.json',JSON.stringify(ds,null,2));
await(await PresentationFile.exportPptx(p)).save(W+'/candidate.pptx');
const {finalizePresentation}=await import(pathToFileURL(K+'/container_tools/artifact_tool_utils.mjs'));
const out=B+'/outputs/uncertainty-propagation-revised-8slides.pptx';await finalizePresentation({explicitTotalSlideCount:8,workspaceDir:B,candidatePath:W+'/candidate.pptx',finalPath:out,pythonExecutable:'/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:K+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:K+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...owners.flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:owners,fontPolicy:{basis:'design',families:[F]},verifyArtifactToolImport:true,receiptPath:W+'/validation-final.json'});
let v=await PresentationFile.importPptx(await FileBlob.load(out));for(let i=0;i<v.slides.items.length;i++){let b=await v.export({slide:v.slides.items[i],format:'png',scale:1});await fs.writeFile(W+`/slide-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));console.log('Rendered',i+1);}