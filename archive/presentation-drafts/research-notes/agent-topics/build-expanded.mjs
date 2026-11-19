import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const B='/Users/whytomato/Documents/Codex/2026-09-09/diao',W=B+'/work/agent-topics',K='/Users/whytomato/.codex/plugins/cache/openai-primary-runtime/presentations/26.909.12148/skills/presentations';
const p=await PresentationFile.importPptx(await FileBlob.load(W+'/selected-template.pptx'));
const font='Arial Unicode MS';
function set(s,id,text,size){const x=s.shapes.items.find(x=>x.id===id);x.text=text;x.text.style={typeface:font,fontSize:size,color:'#111111',autoFit:'none'};return x;}
function add(s,text,y,h,size=23){let x=s.shapes.add({geometry:'textbox',position:{left:41.33,top:y,width:1197.33,height:h},fill:'none',line:{fill:'none',width:0}});x.text=text;x.text.style={typeface:font,fontSize:size,color:'#333333',autoFit:'none'};}
let s=p.slides.items[0];
set(s,'533','已有的多 Agent 不确定性传播研究',42);
add(s,'SAUP（ACL 2025）研究单 Agent 多步骤。以下两篇直接研究多 Agent，可借鉴其协作结构。',145,48,23);
set(s,'7','PropUQ-MAS\nEMNLP 2026 主会录用（作者声明）\n\n结构：串行角色接力、专家汇总、网状通信。\n任务：MBPP-Plus 编程题、GSM8K 数学题、MedQA 医学问答。\n方法：结合本地不确定性与上游消息风险，估计各步骤的可靠程度。\n结论：改善错误识别。可借鉴执行图和公开代码，需审视独立性及消息采纳程度的估计。',24);
set(s,'8','Runtime Uncertainty Monitoring\nWAISE 2026 工作坊，Springer 论文集\n\n结构：中央协调器调度数据准备、建模、审核和解释四个 Agent。\n任务：保险精算建模，原始数据与 20 组扰动数据。\n方法与结论：估计流程可靠程度，但效果随模型变化。可借鉴业务流程；反馈循环未完整建模。',24);
s.speakerNotes.textFrame.setText('');
set(s,'532','1',16);
add(s,'两者均提供代码链接。任务数据集本身不限定 Agent 数量，协作结构由执行系统决定。',628,28,19);
s.speakerNotes.textFrame.setText('发表状态核对（2026-09-15）：PropUQ-MAS，arXiv v3及作者主页注明EMNLP 2026 Main录用，未核实正式ACL Anthology出版页。https://arxiv.org/abs/2608.22130；https://yaokunliu.github.io/。Runtime Uncertainty Monitoring已列入WAISE 2026，Springer SAFECOMP 2026 Workshops，LNCS16869，pp736–748，电子版2026-09-02出版。https://link.springer.com/book/10.1007/978-3-032-35506-5?page=4\n来源与范围\nSAUP：单Agent多步不确定性聚合。https://aclanthology.org/2025.acl-long.302/\nPropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems，2026-08-22预印本。https://arxiv.org/html/2608.22130v1\n代码：https://github.com/yaokunliu/PropUQ-MAS\n§4与附录C：MBPP-Plus、GSM8K、MedQA；串行、层级、去中心化结构。效果是错误识别与选择性预测指标，不能等同任务成功率提升。传播公式包含独立性假设，边采纳概率由模型自报近似，不是真实因果传播标签。\nRuntime Uncertainty Monitoring for LLM-Based Multi-Agent Systems Using Bayesian Networks，2026.07预印本。https://arxiv.org/html/2607.25877v1\n论文提供的代码与数据链接：https://github.com/bart-custers/actuarial_agents\n§3—6：中央协调器与四个角色，用token log-probability与贝叶斯网络表示流程依赖。每个后端原始数据10次运行，20组扰动数据。概念验证，不证明输出正确。模型仅采用各阶段最终接受输出，未完整表示反复修订和反馈循环。');
s=p.slides.items[1];set(s,'533','硕士论文候选选题与验证对象',42);set(s,'532','2',16);
add(s,'优先考虑：Agent 系统中信息不确定性的传播分析与关键核验点选择',150,48,29);
add(s,'可从 PropUQ-MAS 的协作结构或精算工作流出发，保留单 Agent 作为对照。\n贡献应落在可验证的分析或选择方法上，GPT 等工具可用于实现和执行。',215,86,24);
set(s,'534','方向一：传播分析\n\n定位哪些信息缺口影响最终结果，以及影响发生在哪一步。\n\n验证对象：带测试用例的代码任务，可用 EvalPlus 改造为 Agent 流程。',24);
set(s,'3','方向二：协作可靠性\n\n分析共享同一证据时，多 Agent 的一致判断是否可靠。\n\n验证对象：沿用 PropUQ-MAS 的代码任务与协作结构，控制共享证据。',24);
set(s,'2','方向三：关键核验点\n\n在有限调用预算下，选择补充证据或复核判断的位置。\n\n验证对象：精算多 Agent 工作流，或 τ²-bench 工具交互任务。',24);
for (const id of ['534','3','2']) { const x=s.shapes.items.find(x=>x.id===id); x.text=String(x.text).replaceAll('\n\n','\n'); x.text.style={typeface:font,fontSize:24,color:'#111111',autoFit:'none'}; }
add(s,'已有多 Agent 传播研究可直接作为对照；共享证据与动态修订等切入点仍需查重验证。',634,26,18);
s.speakerNotes.textFrame.setText('推荐属于研究规划判断，尚未经可行性实验验证。三个方向是候选切入点，不要求硕士论文同时完成。可直接从已有多Agent工作流开展研究，并使用单Agent作为对照。新增直接相关工作：PropUQ-MAS，https://arxiv.org/html/2608.22130v1；Runtime Uncertainty Monitoring，https://arxiv.org/html/2607.25877v1。\nSAUP, ACL 2025，已有多步不确定性聚合研究，不能把提出传播概念本身当作创新：https://aclanthology.org/2025.acl-long.302/\nEvalPlus：代码生成评测与扩展测试。不是现成的不确定性传播标注数据集，需建立Agent执行流程和记录：https://github.com/evalplus/evalplus\nτ²-bench：工具、用户与Agent交互任务，使用时固定版本和领域。不是直接给定传播真值的基准：https://github.com/sierra-research/tau2-bench\n多Agent同源证据问题是待验证假设。记录可观察的消息和工具输出，并用独立测试或任务状态判断结果，不能仅依赖Agent自报置信度。');

const rows=JSON.parse(await fs.readFile(W+'/expanded-content.json','utf8'));
const topic=p.slides.items[1];
for(const [idx,row] of rows.entries()){
 const c=p.slides.items[0].duplicate();c.moveTo(idx+1);
 // Duplicated shapes retain template ids.
 set(c,'533',row[0],42);set(c,'7',row[2],23);set(c,'8',row[3],23);set(c,'532',String(idx+2),16);
 for(const x of c.shapes.items){if(Math.abs(x.position.top-145)<1){x.text=row[1];x.text.style={typeface:font,fontSize:23,color:'#333333',autoFit:'none'};}if(Math.abs(x.position.top-628)<1){x.text=row[4];x.text.style={typeface:font,fontSize:19,color:'#333333',autoFit:'none'};}}
 c.speakerNotes.textFrame.setText(row[0]+'\n核对日期：2026-09-15。会议、期刊与工作坊分别标注。未将故障数据等同为不确定性传播标签。\n'+row[5].join('\n'));
}
topic.moveTo(6);set(topic,'532','7',16);
await(await PresentationFile.exportPptx(p)).save(W+'/candidate-expanded.pptx');
const {finalizePresentation}=await import(pathToFileURL(K+'/container_tools/artifact_tool_utils.mjs'));
const out=B+'/outputs/不确定性与微服务-论文调研扩充版-v2.pptx';await finalizePresentation({explicitTotalSlideCount:7,workspaceDir:B,candidatePath:W+'/candidate-expanded.pptx',finalPath:out,pythonExecutable:'/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:K+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:K+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:W+'/validation-expanded-v2.json'});
const v=await PresentationFile.importPptx(await FileBlob.load(out));for(let i=0;i<7;i++){const b=await v.export({slide:v.slides.items[i],format:'png',scale:1});await fs.writeFile(W+`/expanded-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}console.log(out);
