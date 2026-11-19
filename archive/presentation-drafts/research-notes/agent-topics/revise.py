from pathlib import Path
p=Path('work/agent-topics/build.mjs');s=p.read_text()
a=s.index('let s=p.slides.items[0];');b=s.index('s=p.slides.items[1];')
s=s[:a]+'''let s=p.slides.items[0];
set(s,'533','已有的多 Agent 不确定性传播研究',42);
add(s,'SAUP（ACL 2025）研究单 Agent 多步骤。以下两篇直接研究多 Agent，可借鉴其协作结构。',145,48,23);
set(s,'7','PropUQ-MAS（2026.08 预印本）\\n\\n结构：串行角色接力、专家汇总、网状通信。\\n任务：MBPP-Plus 编程题、GSM8K 数学题、MedQA 医学问答。\\n方法：结合本地不确定性与上游消息风险，估计各步骤的可靠程度。\\n结论：改善错误识别。可借鉴执行图和公开代码，需审视独立性及消息采纳程度的估计。',24);
set(s,'8','Runtime Uncertainty Monitoring\\n（2026.07 预印本，贝叶斯网络方法）\\n\\n结构：中央协调器调度数据准备、建模、审核和解释四个 Agent。\\n任务：保险精算建模，原始数据与 20 组扰动数据。\\n方法与结论：估计流程可靠程度，但效果随模型变化。可借鉴业务流程；反馈循环未完整建模。',24);
set(s,'532','1',16);
add(s,'两者均提供代码链接。任务数据集本身不限定 Agent 数量，协作结构由执行系统决定。',628,28,19);
s.speakerNotes.textFrame.setText('来源与范围\\nSAUP：单Agent多步不确定性聚合。https://aclanthology.org/2025.acl-long.302/\\nPropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems，2026-08-22预印本。https://arxiv.org/html/2608.22130v1\\n代码：https://github.com/yaokunliu/PropUQ-MAS\\n§4与附录C：MBPP-Plus、GSM8K、MedQA；串行、层级、去中心化结构。效果是错误识别与选择性预测指标，不能等同任务成功率提升。传播公式包含独立性假设，边采纳概率由模型自报近似，不是真实因果传播标签。\\nRuntime Uncertainty Monitoring for LLM-Based Multi-Agent Systems Using Bayesian Networks，2026.07预印本。https://arxiv.org/html/2607.25877v1\\n论文提供的代码与数据链接：https://github.com/bart-custers/actuarial_agents\\n§3—6：中央协调器与四个角色，用token log-probability与贝叶斯网络表示流程依赖。每个后端原始数据10次运行，20组扰动数据。概念验证，不证明输出正确。模型仅采用各阶段最终接受输出，未完整表示反复修订和反馈循环。');
''' +s[b:]
s=s.replace('先在单 Agent 中识别值得核验的步骤，再研究多 Agent 消息交接是否改变结论。','可从 PropUQ-MAS 的协作结构或精算工作流出发，保留单 Agent 作为对照。')
s=s.replace('同一批代码任务，设置规划、编写和审核角色。','沿用 PropUQ-MAS 的代码任务与协作结构，控制共享证据。')
s=s.replace('τ²-bench 工具交互任务，也可扩展已有电商场景。','精算多 Agent 工作流，或 τ²-bench 工具交互任务。')
s=s.replace('已有传播研究需作为对照。上述基准仍需补充过程记录与干预，候选创新点有待查重。','已有多 Agent 传播研究可直接作为对照；共享证据与动态修订等切入点仍需查重验证。')
s=s.replace('优先以单Agent建立方法，再以多Agent验证跨步骤与跨主体的适用性。','可直接从已有多Agent工作流开展研究，并使用单Agent作为对照。新增直接相关工作：PropUQ-MAS，https://arxiv.org/html/2608.22130v1；Runtime Uncertainty Monitoring，https://arxiv.org/html/2607.25877v1。')
s=s.replace('agent-uncertainty-research-topics-final.pptx','agent-uncertainty-research-with-mas-studies.pptx').replace('validation-final.json','validation-mas-studies.json').replace('candidate.pptx','candidate-mas.pptx').replace('/slide-${i+1}.png','/mas-slide-${i+1}.png')
Path('work/agent-topics/build-mas.mjs').write_text(s)
