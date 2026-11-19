from pathlib import Path
import json,xml.etree.ElementTree as E
from zipfile import ZipFile
w=Path('work/agent-topics')
with ZipFile('outputs/不确定性与微服务-论文调研扩充版-v2.pptx') as z:
 notes=['\n'.join(E.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml')).itertext()) for i in range(1,8)]
(w/'full-notes.json').write_text(json.dumps(notes,ensure_ascii=False))
p=w/'build-short.mjs';s=p.read_text()
a=s.index('for(let i=0;i<4;i++){');b=s.index("await(await PresentationFile.exportPptx(p))",a)
s=s[:a]+'''
const briefs=[
[
['PropUQ-MAS','EMNLP 2026 主会录用*','多 Agent 协作；编程、数学、医学问答。提供代码。','结合上游消息风险，改善错误识别。'],
['Runtime Uncertainty','WAISE 2026 工作坊','四个精算 Agent；保险建模与20组扰动数据。提供代码链接。','监测流程可靠程度，效果随模型变化。'],
['性能不确定性传播','JSS 2018 期刊','电商模型、JPetStore、WordCount。完整复现包未核实。','PCE降低计算成本，小样本下可能不够准确。']
],[
['SAUP','ACL 2025 主会','单 Agent 多步执行；HotpotQA、StrategyQA、MMLU。任务数据公开。','结合执行情境聚合不确定性，改善错误识别。'],
['Semantic Uncertainty','ICLR 2023 Spotlight','语言模型问答；TriviaQA、CoQA。代码与数据公开。','按答案含义计算语义熵，更能识别错误。'],
['不确定性感知的探索','ICST 2021','未知转移概率模型；SafeHome、TAS、电商与人工模型。材料公开。','不确定性可引导探索，策略效果因模型而异。']
],[
['MAST','NeurIPS 2025 基准赛道','7个多 Agent 框架；1,600多条公开标注轨迹，含编程、数学任务。','归纳出14类设计、协作及核验失败。'],
['Who&When','ICML 2025 主会','127个多 Agent 系统；公开失败记录，标注责任 Agent 与步骤。','责任 Agent 定位准确率53.5%，步骤定位仅14.2%。'],
['Eadro','ICSE 2023 主会','火车票、社交系统；故障注入后采集日志、指标与调用链。材料公开。','联合多类数据，改善异常检测与根因定位。']
],[
['DeathStarBench','ASPLOS 2019 主会','社交、电商等开源微服务与请求负载。侧重性能实验。','通信与系统栈影响性能，可复用应用及调用结构。'],
['Filibuster','SoCC 2021','8个小型程序与4个工业案例重实现。工具、案例公开。','发现案例集全部已知缺陷，可借鉴故障注入。'],
['EvoMaster RPC 测试','TOSEM 2023 期刊','2个人工 API、54个工业 API。工具开源，工业系统未完整公开。','提升覆盖率，在4个重点 API 中确认并修复41个缺陷。']
]];
const fullnotes=JSON.parse(await fs.readFile(W+'/full-notes.json','utf8'));
function box(s,text,x,y,width,height,size,color='#172B3A',fill='none',bold=false){const q=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width,height},fill,line:{fill:'none',width:0}});q.text=text;q.text.style={typeface:f,fontSize:size,color,bold,autoFit:'none'};return q;}
for(let i=0;i<4;i++){
 const s=p.slides.items[i],d=pages[i];
 for(const x of s.shapes.items)x.text='';
 box(s,`文献调研  /  0${i+1}`,44,28,1100,25,17,'#237A83');
 box(s,d[0],44,70,1190,62,39,'#142A3A', 'none',true);
 box(s,d[1],44,140,1190,40,22,'#536674');
 box(s,'论文与发表来源',60,196,300,30,18,'#536674');
 box(s,'研究对象 / Benchmark / 开放情况',378,196,480,30,18,'#536674');
 box(s,'论文结论',897,196,320,30,18,'#536674');
 briefs[i].forEach((r,j)=>{
  let y=235+j*132;
  box(s,'',44,y,1190,116,1,'#172B3A',j%2===0?'#F0F5F7':'#F8FAFB');
  box(s,r[0],60,y+16,295,40,25,'#172B3A','none',true);
  box(s,r[1],60,y+65,295,35,18,'#237A83');
  box(s,r[2],378,y+15,480,93,22);
  box(s,r[3],897,y+15,317,93,22);
 });
 box(s,d[3],44,651,1150,40,16,'#536674');
 box(s,String(i+1),1213,680,30,24,15,'#536674');
 s.speakerNotes.textFrame.setText(d[4].map(j=>fullnotes[j]).join('\\n\\n')+'\\n\\n原选题建议：Agent系统中信息不确定性的传播分析与关键核验点选择。候选方向与出处见完整版第7页。');
}
''' +s[b:]
s=s.replace('candidate-short.pptx','candidate-short-designed.pptx').replace('不确定性与微服务-4页精简版.pptx','不确定性与微服务-4页精排版.pptx').replace('validation-short.json','validation-short-designed.json')
(w/'build-short-designed.mjs').write_text(s)
