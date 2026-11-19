from pathlib import Path
w=Path('work/agent-topics');s=(w/'build-full-titles.mjs').read_text()
needle="const fullnotes=JSON.parse"
pos=s.index(needle)
s=s[:pos]+'''const origPages=[...pages],origBriefs=[...briefs],origTitles=[...titles];
pages.splice(0,4,
 ['拟选题：Agent 系统中的信息不确定性传播分析','','','','',[]],
 ['选题依据：已有不确定性传播研究','已有工作提供方法基础，需进一步核实其适用范围与局限。',null,'本选题可直接借鉴 Agent 传播方法；软件性能传播提供跨领域的方法参照。',[0,5]],
 ['选题依据：Agent 执行与失败数据','从执行过程研究问题，有可借鉴的任务数据与失败轨迹。',null,'失败定位标签可提供参照，但不等同于每一步的不确定性传播标签。',[1,2]],
 ['验证对象参考：软件系统与测试工具','微服务可作为方法参照，论文研究对象仍以 Agent 系统为主。',null,'可借鉴系统调用结构与独立结果检查；无需把研究范围限定在微服务。',[3,4]]
);
briefs.splice(0,4,[],origBriefs[0],[origBriefs[1][0],origBriefs[2][0],origBriefs[2][1]],[origBriefs[2][2],origBriefs[3][0],origBriefs[3][2]]);
titles.splice(0,4,[],origTitles[0],[origTitles[1][0],origTitles[2][0],origTitles[2][1]],[origTitles[2][2],origTitles[3][0],origTitles[3][2]]);
''' +s[pos:]
s=s.replace("box(s,`文献调研  /  0${i+1}`", "box(s,`开题选题  /  0${i+1}`")
needle="box(s,d[0],44,70"
pos=s.index(needle)
s=s[:pos]+'''if(i===0){
 box(s,d[0],44,72,1190,70,35,'#142A3A','none',true);
 box(s,'研究范围：单 Agent 多步骤与多 Agent 协作中的信息依赖',44,145,1190,42,24,'#536674');
 const lines=[
 ['为什么研究','已有工具能生成和执行测试，但仍需分析：当需求、证据或工具返回信息不完整时，后续步骤如何沿用或纠正这些信息，最终结果受到什么影响。'],
 ['拟研究的问题','识别不确定信息的来源，追踪它经过哪些步骤影响结果；进一步考察共享证据、审核和修订是否改变这种影响。具体创新点需与已有传播方法比较后确定。'],
 ['从什么对象开始','优先考虑有独立测试用例的代码任务，设置单 Agent 与多 Agent 工作流。借鉴已有任务和失败轨迹，记录消息与工具结果，避免只凭 Agent 自报置信度判断。']
 ];
 lines.forEach((r,j)=>{const y=220+j*137;box(s,'',44,y,1190,120,1,'#172B3A',j%2===0?'#F0F5F7':'#F8FAFB');box(s,r[0],63,y+25,210,50,27,'#237A83','none',true);box(s,r[1],300,y+18,906,95,24);});
 box(s,'当前为选题阶段：先确认问题与现有工作的差别，再收敛研究内容。',44,654,1150,34,18,'#536674');
 s.speakerNotes.textFrame.setText(fullnotes[6]+'\\n研究动机与方向为选题建议，尚未通过实验验证。优先复现已有方法，不将人工设定的传播关系当作真实传播标签。');
 continue;
 }
 '''+s[pos:]
s=s.replace('4页完整版题名.pptx','开题选题-不确定性传播-4页修订版.pptx').replace('validation-full-titles.json','validation-proposal.json').replace('candidate-full-titles.pptx','candidate-proposal.pptx')
s=s.replace('本选题可直接借鉴 Agent 传播方法；软件性能传播提供跨领域的方法参照。','* EMNLP 录用来自作者声明。Agent 传播方法可作直接对照，性能传播可作方法参照。')
(w/'build-proposal.mjs').write_text(s)
