import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const B='/Users/whytomato/Documents/Codex/2026-09-09/diao',W=B+'/work/agent-topics',K='/Users/whytomato/.codex/plugins/cache/openai-primary-runtime/presentations/26.909.12148/skills/presentations';
const p=await PresentationFile.importPptx(await FileBlob.load(W+'/selected-template.pptx'));
const font='Arial Unicode MS';
function set(s,id,text,size){const x=s.shapes.items.find(x=>x.id===id);x.text=text;x.text.style={typeface:font,fontSize:size,color:'#111111',autoFit:'none'};return x;}
function add(s,text,y,h,size=23){let x=s.shapes.add({geometry:'textbox',position:{left:41.33,top:y,width:1197.33,height:h},fill:'none',line:{fill:'none',width:0}});x.text=text;x.text.style={typeface:font,fontSize:size,color:'#333333',autoFit:'none'};}
let s=p.slides.items[0];
set(s,'533','Agent 系统中的不确定性研究对象',42);
add(s,'研究重点：证据不足或相互冲突时，判断有多可靠，以及后续步骤如何使用这些判断。',145,45,24);
set(s,'7','单 Agent 内部\n\n观察记忆、计划与工具调用中的信息依赖。\n\n例：检索材料不足，形成暂定结论；写入记忆后，后续计划把它当作已确认事实。\n\n研究问题：哪些步骤保留了疑点，哪些步骤消除了疑点，哪些步骤产生了缺乏依据的确信？',25);
set(s,'8','多 Agent 之间\n\n观察消息交接与多个判断的汇总过程。\n\n例：检索 Agent 给出待核实结论，规划 Agent 直接采纳，审核 Agent 又引用同一来源。\n\n研究问题：多个 Agent 的一致意见有多少独立证据？同源信息会不会造成过度自信？',25);
set(s,'532','1',16);
add(s,'范围：可观察的执行过程与消息，不涉及模型内部神经网络。以上为候选研究场景。',607,45,20);
s.speakerNotes.textFrame.setText('候选研究方向，不声称已证明存在新的研究空白。单Agent内部指执行过程中的记忆、计划、工具调用与显式产物，不把输出解释文本当作完整真实推理。认知不确定性与预测错误不同，重复输出一致也不能证明可靠。\n已有工作：SAUP已研究Agent多步骤不确定性聚合。https://aclanthology.org/2025.acl-long.302/\n概念基础：用户提供 Integrating PSUM-Based Uncertainty Modeling into SysML v2，第5页认知不确定性定义，以及第22—27页的依赖与传播示例。');
s=p.slides.items[1];set(s,'533','硕士论文候选选题与验证对象',42);set(s,'532','2',16);
add(s,'优先考虑：Agent 系统中信息不确定性的传播分析与关键核验点选择',150,48,29);
add(s,'先在单 Agent 中识别值得核验的步骤，再研究多 Agent 消息交接是否改变结论。\n贡献应落在可验证的分析或选择方法上，GPT 等工具可用于实现和执行。',215,86,24);
set(s,'534','方向一：传播分析\n\n定位哪些信息缺口影响最终结果，以及影响发生在哪一步。\n\n验证对象：带测试用例的代码任务，可用 EvalPlus 改造为 Agent 流程。',24);
set(s,'3','方向二：协作可靠性\n\n分析共享同一证据时，多 Agent 的一致判断是否可靠。\n\n验证对象：同一批代码任务，设置规划、编写和审核角色。',24);
set(s,'2','方向三：关键核验点\n\n在有限调用预算下，选择补充证据或复核判断的位置。\n\n验证对象：τ²-bench 工具交互任务，也可扩展已有电商场景。',24);
for (const id of ['534','3','2']) { const x=s.shapes.items.find(x=>x.id===id); x.text=String(x.text).replaceAll('\n\n','\n'); x.text.style={typeface:font,fontSize:24,color:'#111111',autoFit:'none'}; }
add(s,'已有传播研究需作为对照。上述基准仍需补充过程记录与干预，候选创新点有待查重。',634,26,18);
s.speakerNotes.textFrame.setText('推荐属于研究规划判断，尚未经可行性实验验证。三个方向是候选切入点，不要求硕士论文同时完成。优先以单Agent建立方法，再以多Agent验证跨步骤与跨主体的适用性。\nSAUP, ACL 2025，已有多步不确定性聚合研究，不能把提出传播概念本身当作创新：https://aclanthology.org/2025.acl-long.302/\nEvalPlus：代码生成评测与扩展测试。不是现成的不确定性传播标注数据集，需建立Agent执行流程和记录：https://github.com/evalplus/evalplus\nτ²-bench：工具、用户与Agent交互任务，使用时固定版本和领域。不是直接给定传播真值的基准：https://github.com/sierra-research/tau2-bench\n多Agent同源证据问题是待验证假设。记录可观察的消息和工具输出，并用独立测试或任务状态判断结果，不能仅依赖Agent自报置信度。');
await(await PresentationFile.exportPptx(p)).save(W+'/candidate.pptx');
const {finalizePresentation}=await import(pathToFileURL(K+'/container_tools/artifact_tool_utils.mjs'));
const out=B+'/outputs/agent-uncertainty-research-topics-final.pptx';await finalizePresentation({explicitTotalSlideCount:2,workspaceDir:B,candidatePath:W+'/candidate.pptx',finalPath:out,pythonExecutable:'/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:K+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:K+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:W+'/validation-final.json'});
const v=await PresentationFile.importPptx(await FileBlob.load(out));for(let i=0;i<2;i++){const b=await v.export({slide:v.slides.items[i],format:'png',scale:1});await fs.writeFile(W+`/slide-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}console.log(out);
