from pathlib import Path
import json
w=Path('work/agent-topics')
titles=[
['PropUQ-MAS: Propagation-Aware Uncertainty Quantification for LLM Multi-Agent Systems','Runtime Uncertainty Monitoring for LLM-Based Multi-Agent Systems Using Bayesian Networks','An Efficient Method for Uncertainty Propagation in Robust Software Performance Estimation'],
['Uncertainty Propagation on LLM Agent','Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation','Uncertainty-aware Exploration in Model-based Testing'],
['Why Do Multi-Agent LLM Systems Fail?','Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems','Eadro: An End-to-End Troubleshooting Framework for Microservices on Multi-Source Data'],
['An Open-Source Benchmark Suite for Microservices and Their Hardware-Software Implications for Cloud & Edge Systems','Service-Level Fault Injection Testing','White-Box Fuzzing RPC-Based APIs with EvoMaster: An Industrial Case Study']]
(w/'full-titles.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2))
s=(w/'build-short-designed.mjs').read_text()
s=s.replace("const fullnotes=", "const titles=JSON.parse(await fs.readFile(W+'/full-titles.json','utf8'));\nconst fullnotes=")
s=s.replace("box(s,'论文与发表来源',60,196,300,30,18", "box(s,'完整论文题名 / 发表来源',60,182,430,30,18")
s=s.replace("box(s,'研究对象 / Benchmark / 开放情况',378,196,480,30,18", "box(s,'研究对象 / Benchmark / 开放情况',525,182,410,30,17")
s=s.replace("box(s,'论文结论',897,196,320,30,18", "box(s,'论文结论',953,182,270,30,18")
s=s.replace('let y=235+j*132','let y=219+j*141')
s=s.replace('44,y,1190,116','44,y,1190,129')
s=s.replace("box(s,r[0],60,y+16,295,40,25,'#172B3A','none',true)","box(s,titles[i][j],60,y+10,440,95,20,'#172B3A','none',true)")
s=s.replace("box(s,r[1],60,y+65,295,35,18", "box(s,r[1],60,y+103,440,24,17")
s=s.replace("box(s,r[2],378,y+15,480,93,22)", "box(s,r[2],525,y+15,405,108,20)")
s=s.replace("box(s,r[3],897,y+15,317,93,22)","box(s,r[3],953,y+15,264,108,20)")
s=s.replace('完整题名与来源见备注。','来源链接见备注。')
s=s.replace('4页精排版-v2.pptx','4页完整版题名.pptx').replace('validation-short-designed-v2.json','validation-full-titles.json').replace('candidate-short-designed.pptx','candidate-full-titles.pptx')
(w/'build-full-titles.mjs').write_text(s)
