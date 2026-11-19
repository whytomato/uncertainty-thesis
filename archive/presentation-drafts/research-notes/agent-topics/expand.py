from pathlib import Path
import json
w=Path('work/agent-topics')
D=[
['单 Agent 与语言模型的不确定性','ACL、ICLR 主会论文：分别研究多步执行与单次回答的可靠程度。',
'SAUP\nACL 2025 主会\n\n对象：单 Agent 的多步推理与行动。\nBenchmark：HotpotQA、StrategyQA、MMLU，涵盖检索问答与知识推理。\n开放情况：任务数据公开，完整实验代码未核实。非工业部署案例。\n结论：结合执行情境聚合步骤不确定性，改善错误识别。可作为单 Agent 对照。',
'Semantic Uncertainty\nICLR 2023 主会，Spotlight\n\n对象：语言模型生成的答案。\nBenchmark：TriviaQA 知识问答、CoQA 多轮阅读问答，重复采样同一问题。\n开放情况：代码与实验数据公开。\n结论：按答案含义分组计算语义熵，比只看措辞差异更能识别错误。可作为局部不确定性估计方法。',
'SAUP 涉及多步骤聚合。Semantic Uncertainty 研究单次回答，不直接研究跨 Agent 传播。',
['https://aclanthology.org/2025.acl-long.302/','https://arxiv.org/abs/2302.09664','https://github.com/lorenzkuhn/semantic_uncertainty']],
['多 Agent 失败研究已有顶会 benchmark','NeurIPS、ICML 2025 正式论文：可借鉴执行轨迹和失败标注。',
'MAST：Why Do Multi-Agent LLM Systems Fail?\nNeurIPS 2025，数据集与基准赛道\n\n对象：7 个多 Agent 框架。\nBenchmark：1,600 多条标注轨迹，覆盖编程、数学和通用 Agent 任务。\n开放情况：数据、分类体系与标注器公开，属于研究任务集。\n结论：归纳出 14 类失败，涉及系统设计、协作偏差和任务核验。',
'Who&When：Which Agent Causes Task Failures and When?\nICML 2025 主会\n\n对象：127 个多 Agent 系统的失败记录。\nBenchmark：标注由哪个 Agent、在哪一步造成任务失败。代码与数据公开。\n结论：最佳方法定位责任 Agent 的准确率为 53.5%，定位步骤仅 14.2%。\n用途：可借鉴失败定位任务与人工标注。',
'两者研究失败分析，不提供每条消息的不确定性传播真值。不能直接称为传播 benchmark。',
['https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html','https://proceedings.mlr.press/v267/zhang25cq.html','https://github.com/mingyin1/Agents_Failure_Attribution']],
['微服务研究：可运行系统与故障数据','ICSE、ASPLOS 正式论文：提供服务依赖、运行数据和可复用的实验对象。',
'Eadro\nICSE 2023 主会\n\n对象：Train Ticket 火车票系统、Social Network 社交网络系统。\nBenchmark：部署开源系统，分别注入 162、72 次故障，采集日志、指标与调用链。\n开放情况：代码与数据公开，属于研究环境中的故障注入。\n结论：联合多类数据改善异常检测与根因定位。每次只向一个服务注入故障。',
'DeathStarBench\nASPLOS 2019 主会\n\n对象：社交、媒体、电商、银行与物联网等端到端应用。\nBenchmark：可运行微服务、请求负载和服务调用关系，侧重性能实验。\n开放情况：开源基准套件，并非企业生产系统原件。\n结论：服务间通信与系统栈显著影响性能和尾延迟。适合复用应用及调用结构。',
'Eadro 研究故障诊断，DeathStarBench 提供系统基座；两者均未直接标注不确定性传播。',
['https://zbchern.github.io/papers/icse23c.pdf','https://github.com/BEbillionaireUSD/Eadro','https://people.csail.mit.edu/delimitrou/papers/2019.asplos.microservices.pdf','https://github.com/delimitrou/DeathStarBench']],
['微服务测试：工业案例与公开边界','SoCC 会议论文与 TOSEM 期刊论文：已有工具能生成测试，但任务和能力范围各不相同。',
'Filibuster：Service-Level Fault Injection Testing\nACM SoCC 2021\n\n对象：服务依赖故障下的容错行为。\nBenchmark：8 个小型程序，加 4 个按 Audible、Expedia 等公开案例重建的应用。\n开放情况：工具与案例公开，工业案例经过重实现。\n结论：发现案例集中的全部已知缺陷。可借鉴故障注入与结果检查。',
'White-Box Fuzzing RPC-Based APIs with EvoMaster\nTOSEM 2023，软件工程期刊\n\n对象：工业 RPC 接口自动测试。\nBenchmark：2 个人工 API、4 个重点工业 API，另在 50 个工业 API 上应用。\n开放情况：工具开源，工业系统因保密未完整公开。\n结论：提高代码覆盖率，4 个重点 API 中确认并修复 41 个真实缺陷。',
'这两篇可支撑测试工具与案例选择；其结果不能直接证明已解决信息不确定性的传播分析。',
['https://rohan.padhye.org/files/filibuster-socc21.pdf','https://github.com/filibuster-testing/filibuster','https://arxiv.org/abs/2208.12743','https://doi.org/10.1145/3585009','https://github.com/anonymous-authorxyz/fuzzing-rpc']],
['从此前调研保留的软件不确定性研究','这两篇更贴近“不确定性”本身，分别研究未知行为探索和性能不确定性传播。',
'Uncertainty-aware Exploration in Model-based Testing\nICST 2021\n\n对象：转移概率未知的系统行为模型。\nBenchmark：SafeHome、TAS、电商模型，以及 9 个人工模型。\n开放情况：实现与实验材料公开，业务模型不等同生产系统。\n结论：利用不确定性引导探索，不同策略在业务模型与人工模型上各有优势。',
'An Efficient Method for Uncertainty Propagation in Robust Software Performance Estimation\nJSS 2018，期刊论文\n\n对象：不确定输入对软件性能的影响。\nBenchmark：电商排队模型、JPetStore、Kafka/Storm WordCount。\n开放情况：含开源系统，完整复现包未核实。\n结论：多项式混沌展开可降低传播计算成本，但部分小样本场景近似较差。',
'PCE 论文直接计算性能不确定性传播。ICST 论文侧重学习未知概率，属于相关测试方法。',
['https://cs.unibg.it/gargantini/research/papers/ICST_2021_uncert.pdf','https://github.com/SELab-unimi/mbt-module','https://doi.org/10.5281/zenodo.4095279','https://pooyanjamshidi.github.io/resources/papers/uncertainty-propagation.pdf','https://arxiv.org/abs/1801.04644']]
]
(w/'expanded-content.json').write_text(json.dumps(D,ensure_ascii=False,indent=2))
s=(w/'build-publication.mjs').read_text().split("await(await PresentationFile.exportPptx(p))")[0]
s+='''\nconst rows=JSON.parse(await fs.readFile(W+'/expanded-content.json','utf8'));
const topic=p.slides.items[1];
for(const [idx,row] of rows.entries()){
 const c=p.slides.items[0].duplicate();c.moveTo(idx+1);
 // Duplicated shapes retain template ids.
 set(c,'533',row[0],42);set(c,'7',row[2],24);set(c,'8',row[3],24);set(c,'532',String(idx+2),16);
 for(const x of c.shapes.items){if(Math.abs(x.position.top-145)<1){x.text=row[1];x.text.style={typeface:font,fontSize:23,color:'#333333',autoFit:'none'};}if(Math.abs(x.position.top-628)<1){x.text=row[4];x.text.style={typeface:font,fontSize:19,color:'#333333',autoFit:'none'};}}
 c.speakerNotes.textFrame.setText(row[0]+'\\n核对日期：2026-09-15。会议、期刊与工作坊分别标注。未将故障数据等同为不确定性传播标签。\\n'+row[5].join('\\n'));
}
topic.moveTo(6);set(topic,'532','7',16);
await(await PresentationFile.exportPptx(p)).save(W+'/candidate-expanded.pptx');
const {finalizePresentation}=await import(pathToFileURL(K+'/container_tools/artifact_tool_utils.mjs'));
const out=B+'/outputs/不确定性与微服务-论文调研扩充版.pptx';await finalizePresentation({explicitTotalSlideCount:7,workspaceDir:B,candidatePath:W+'/candidate-expanded.pptx',finalPath:out,pythonExecutable:'/Users/whytomato/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',integrityValidatorPath:K+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:K+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:W+'/validation-expanded.json'});
const v=await PresentationFile.importPptx(await FileBlob.load(out));for(let i=0;i<7;i++){const b=await v.export({slide:v.slides.items[i],format:'png',scale:1});await fs.writeFile(W+`/expanded-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}console.log(out);
'''
(w/'build-expanded.mjs').write_text(s)
links='# 不确定性与微服务论文链接\n\n与7页PPT对应。核对日期：2026-09-15。\n\n## 第1页：直接多Agent传播研究\n\n- [PropUQ-MAS](https://arxiv.org/abs/2608.22130)：EMNLP 2026主会录用为作者声明，正式论文集尚未核实。\n- [Runtime Uncertainty Monitoring](https://arxiv.org/html/2607.25877v1)：WAISE 2026工作坊，[Springer论文集](https://link.springer.com/book/10.1007/978-3-032-35506-5?page=4)。\n'
for i,r in enumerate(D):
 links+='\n## 第'+str(i+2)+'页：'+r[0]+'\n\n'+r[2]+'\n\n'+r[3]+'\n\n'+r[4]+'\n\n'+ '\n'.join('- [来源 '+str(j+1)+']('+u+')' for j,u in enumerate(r[5]))+'\n'
Path('outputs/论文链接-扩充版.md').write_text(links)
