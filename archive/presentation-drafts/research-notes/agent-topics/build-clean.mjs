import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {PresentationFile,FileBlob} from '@oai/artifact-tool';
const B='/Users/whytomato/Documents/Codex/2026-09-09/diao',W=B+'/work/agent-topics',K='/Users/whytomato/.codex/plugins/cache/openai-primary-runtime/presentations/26.909.12148/skills/presentations';
const p=await PresentationFile.importPptx(await FileBlob.load(W+'/clean-template.pptx'));
const old=await PresentationFile.importPptx(await FileBlob.load(B+'/outputs/不确定性与微服务-论文调研扩充版-v2.pptx'));
const f='Arial Unicode MS';
function set(s,id,text,size){let x=s.shapes.items.find(x=>x.id===id);x.text=text;x.text.style={typeface:f,fontSize:size,color:'#111111',autoFit:'none'};return x;}
function add(s,text,y,h,size){let x=s.shapes.add({geometry:'textbox',position:{left:41.33,top:y,width:1197,height:h},fill:'none',line:{fill:'none',width:0}});x.text=text;x.text.style={typeface:f,fontSize:size,color:'#333333',autoFit:'none'};}
const pages=[
['直接研究不确定性传播的论文','多 Agent 传播与软件性能传播，都已有相关研究。',[
'PropUQ-MAS\nEMNLP 2026 主会录用*\n\n对象：多 Agent 协作。\n基准：MBPP-Plus、GSM8K、MedQA。代码公开。\n结论：考虑上游消息风险后，错误识别更好。',
'Runtime Uncertainty\nMonitoring\nWAISE 2026 工作坊\n\n对象：四个精算 Agent。\n基准：保险建模流程与20组扰动数据，提供代码链接。\n结论：可监测流程可靠程度，效果随模型变化。',
'性能不确定性传播（PCE）\nJSS 2018 期刊\n\n对象：软件性能。\n基准：电商模型、JPetStore、WordCount。完整复现包未核实。\n结论：降低传播计算成本，小样本下可能不够准确。'],
'* EMNLP 录用来自作者声明，正式论文集未核实。来源链接见备注。',[0,5]],
['不确定性的估计与测试','这三篇可提供估计方法和测试思路，但研究范围各不相同。',[
'SAUP\nACL 2025 主会\n\n对象：单 Agent 多步执行。\n基准：HotpotQA、StrategyQA、MMLU，任务数据公开。\n结论：结合执行情境聚合不确定性，改善错误识别。',
'Semantic Uncertainty\nICLR 2023 Spotlight\n\n对象：语言模型回答。\n基准：TriviaQA、CoQA 问答，代码与数据公开。\n结论：比较答案含义，比只比较措辞更能识别错误。',
'Uncertainty-aware\nExploration in MBT\nICST 2021\n\n对象：未知转移概率。\n基准：SafeHome、TAS、电商及9个人工模型。材料公开。\n结论：不确定性可引导探索，策略效果因模型而异。'],
'SAUP 可作为单 Agent 对照；语义熵可估计局部不确定性；ICST 研究未知行为探索。',[1,5]],
['顶会中的失败分析 benchmark','多 Agent 和微服务都有公开失败材料，可借鉴轨迹与故障标注。',[
'MAST\nNeurIPS 2025\n数据集与基准赛道\n\n对象：7个多 Agent 框架。\n基准：1,600多条公开标注轨迹，含编程、数学等任务。\n结论：归纳出14类设计、协作及核验失败。',
'Who&When\nICML 2025 主会\n\n对象：127个多 Agent 系统。\n基准：公开失败记录，标注责任 Agent 与出错步骤。\n结论：最佳责任 Agent 定位：53.5%\n出错步骤定位：14.2%',
'Eadro\nICSE 2023 主会\n\n对象：火车票、社交系统。\n基准：在开源系统注入故障，采集日志、指标、调用链。代码与数据公开。\n结论：联合多类数据，改善异常检测与根因定位。'],
'这些是失败分析与诊断研究，未提供不确定性逐步传播的真值标签。',[2,3]],
['微服务的系统基准与工业测试','可借用现成系统和测试工具，开展后续研究。',[
'DeathStarBench\nASPLOS 2019 主会\n\n对象：社交、电商等应用。\n基准：开源微服务与请求负载，侧重性能实验。\n结论：通信与系统栈影响性能和尾延迟。可复用调用结构。',
'Filibuster\nSoCC 2021\n\n对象：服务依赖故障。\n基准：8个小型程序与4个工业案例重实现。工具、案例公开。\n结论：发现案例集全部已知缺陷，可借鉴故障注入。',
'EvoMaster RPC 测试\nTOSEM 2023 期刊\n\n对象：工业 RPC 接口。\n基准：2个人工 API、54个工业 API\n工具开源\n工业系统未完整公开\n结论：提升覆盖率，在4个重点 API 中确认并修复41个缺陷。'],
'工业案例重实现不等同生产系统原件；以上三篇均非直接的不确定性传播 benchmark。',[3,4]]
];
for(let i=1;i<4;i++)p.slides.items[0].duplicate().moveTo(i);

const briefs=[
[
['PropUQ-MAS','EMNLP 2026 主会录用*','多 Agent 协作\nMBPP-Plus、GSM8K、MedQA\n代码公开','结合上游消息风险，改善错误识别。'],
['Runtime Uncertainty','WAISE 2026 工作坊','四个精算 Agent\n保险建模与20组扰动数据\n提供代码链接','监测流程可靠程度，效果随模型变化。'],
['性能不确定性传播','JSS 2018 期刊','电商模型、JPetStore、WordCount。完整复现包未核实。','PCE降低计算成本，小样本下可能不够准确。']
],[
['SAUP','ACL 2025 主会','单 Agent 多步执行\nHotpotQA、StrategyQA、MMLU\n任务数据公开','结合执行情境聚合不确定性，改善错误识别。'],
['Semantic Uncertainty','ICLR 2023 Spotlight','语言模型问答；TriviaQA、CoQA。代码与数据公开。','按答案含义计算语义熵，更能识别错误。'],
['不确定性感知的探索','ICST 2021','未知转移概率模型；SafeHome、TAS、电商与人工模型。材料公开。','不确定性可引导探索，策略效果因模型而异。']
],[
['MAST','NeurIPS 2025 基准赛道','7个多 Agent 框架\n1,600多条公开标注轨迹\n涵盖编程、数学等任务','归纳出14类设计、协作及核验失败。'],
['Who&When','ICML 2025 主会','127个多 Agent 系统；公开失败记录，标注责任 Agent 与步骤。','责任 Agent 定位：53.5%\n出错步骤定位：14.2%'],
['Eadro','ICSE 2023 主会','火车票、社交系统；故障注入后采集日志、指标与调用链。材料公开。','联合多类数据，改善异常检测与根因定位。']
],[
['DeathStarBench','ASPLOS 2019 主会','社交、电商等开源微服务与请求负载。侧重性能实验。','通信与系统栈影响性能，可复用应用及调用结构。'],
['Filibuster','SoCC 2021','8个小型程序与4个工业案例重实现。工具、案例公开。','发现案例集全部已知缺陷，可借鉴故障注入。'],
['EvoMaster RPC 测试','TOSEM 2023 期刊','2个人工 API、54个工业 API\n工具开源\n工业系统未完整公开','提升覆盖率，在4个重点 API 中确认并修复41个缺陷。']
]];
const titles=JSON.parse(await fs.readFile(W+'/full-titles.json','utf8'));
const origPages=[...pages],origBriefs=[...briefs],origTitles=[...titles];
pages.splice(0,4,
 ['拟选题：Agent 系统中的信息不确定性传播分析','','','','',[]],
 ['选题依据：已有不确定性传播研究','已有工作提供方法基础，需进一步核实其适用范围与局限。',null,'* EMNLP 录用来自作者声明。Agent 传播方法可作直接对照，性能传播可作方法参照。',[0,5]],
 ['选题依据：Agent 执行与失败数据','从执行过程研究问题，有可借鉴的任务数据与失败轨迹。',null,'失败定位标签可提供参照，但不等同于每一步的不确定性传播标签。',[1,2]],
 ['验证对象参考：软件系统与测试工具','微服务可作为方法参照，论文研究对象仍以 Agent 系统为主。',null,'可借鉴系统调用结构与独立结果检查；无需把研究范围限定在微服务。',[3,4]]
);
briefs.splice(0,4,[],origBriefs[0],[origBriefs[1][0],origBriefs[2][0],origBriefs[2][1]],[origBriefs[2][2],origBriefs[3][0],origBriefs[3][2]]);
titles.splice(0,4,[],origTitles[0],[origTitles[1][0],origTitles[2][0],origTitles[2][1]],[origTitles[2][2],origTitles[3][0],origTitles[3][2]]);
const fullnotes=JSON.parse(await fs.readFile(W+'/full-notes.json','utf8'));
function box(s,text,x,y,width,height,size,color='#172B3A',fill='none',bold=false){const q=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width,height},fill,line:{fill:'none',width:0}});q.text=text;q.text.style={typeface:f,fontSize:size,color,bold,autoFit:'none'};return q;}
for(let i=0;i<4;i++){
 const s=p.slides.items[i],d=pages[i];
 for(const x of s.shapes.items)x.text='';
 box(s,`开题选题  /  0${i+1}`,44,28,1100,25,17,'#237A83');
 if(i===0){
 box(s,d[0],44,72,1190,70,35,'#142A3A','none',true);
 box(s,'研究范围：单 Agent 多步骤与多 Agent 协作中的信息依赖',44,145,1190,42,24,'#536674');
 const lines=[
 ['为什么研究','已有工具能生成和执行测试，但仍需分析：当需求、证据或工具返回信息不完整时，后续步骤如何沿用或纠正这些信息，最终结果受到什么影响。'],
 ['拟研究的问题','识别不确定信息的来源，追踪它经过哪些步骤影响结果；进一步考察共享证据、审核和修订是否改变这种影响。具体创新点需与已有传播方法比较后确定。'],
 ['从什么对象开始','优先考虑有独立测试用例的代码任务，设置单 Agent 与多 Agent 工作流。借鉴已有任务和失败轨迹，记录消息与工具结果，避免只凭 Agent 自报置信度判断。']
 ];
 lines.forEach((r,j)=>{const y=220+j*137;box(s,'',44,y,1190,120,1,'#172B3A',j%2===0?'#F0F5F7':'#F8FAFB');box(s,r[0],63,y+25,210,50,27,'#237A83','none',true);box(s,r[1],300,y+18,906,95,24);});
 box(s,'当前为选题阶段：先确认问题与现有工作的差别，再收敛研究内容。',44,654,1150,34,18,'#536674');
 box(s,'1',1195,671,40,24,15,'#536674');
 s.speakerNotes.textFrame.setText(fullnotes[6]+'\n研究动机与方向为选题建议，尚未通过实验验证。优先复现已有方法，不将人工设定的传播关系当作真实传播标签。');
 continue;
 }
 box(s,d[0],44,70,1190,62,39,'#142A3A', 'none',true);
 box(s,d[1],44,140,1190,40,22,'#536674');
 box(s,'完整论文题名 / 发表来源',60,182,430,30,18,'#536674');
 box(s,'研究对象 / Benchmark / 开放情况',525,182,410,30,17,'#536674');
 box(s,'论文结论',953,182,270,30,18,'#536674');
 briefs[i].forEach((r,j)=>{
  let y=219+j*141;
  box(s,'',44,y,1190,129,1,'#172B3A',j%2===0?'#F0F5F7':'#F8FAFB');
  box(s,titles[i][j],60,y+10,440,95,20,'#172B3A','none',true);
  box(s,r[1],60,y+103,440,24,17,'#237A83');
  box(s,r[2],525,y+15,405,108,20);
  box(s,r[3],953,y+15,264,108,20);
 });
 box(s,d[3],44,651,1150,40,16,'#536674');
 
 box(s,String(i+1),1195,671,40,24,15,'#536674');
 s.speakerNotes.textFrame.setText(d[4].map(j=>fullnotes[j]).join('\n\n')+'\n\n原选题建议：Agent系统中信息不确定性的传播分析与关键核验点选择。候选方向与出处见完整版第7页。');
}
await(await PresentationFile.exportPptx(p)).save(W+'/candidate-clean.pptx');
const {finalizePresentation}=await import(pathToFileURL(K+'/container_tools/artifact_tool_utils.mjs'));
const out=B+'/outputs/开题选题-不确定性传播-已清理模板.pptx';
await finalizePresentation({explicitTotalSlideCount:4,workspaceDir:B,candidatePath:W+'/candidate-clean.pptx',finalPath:out,pythonExecutable:'/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:K+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:K+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],fontPolicy:{basis:'design',families:[f]},verifyArtifactToolImport:true,receiptPath:W+'/validation-clean.json'});
const v=await PresentationFile.importPptx(await FileBlob.load(out));for(let i=0;i<4;i++){const b=await v.export({slide:v.slides.items[i],format:'png',scale:1});await fs.writeFile(W+`/short-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}console.log(out);
