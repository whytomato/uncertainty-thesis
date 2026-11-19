import { instance } from '../../../work/uml-workflow-tools/node_modules/@viz-js/viz/dist/viz.js';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const viz=await instance();
for(const s of JSON.parse(fs.readFileSync(path.join(root,'inventory.json'),'utf8')).systems){
 const folder=path.join(root,'systems',s.system,'workflow');
 for(const kind of ['overview','expanded']){
  const dot=fs.readFileSync(path.join(folder,`activity-${kind}.dot`),'utf8');
  fs.writeFileSync(path.join(folder,`activity-${kind}.svg`),viz.renderString(dot,{format:'svg',engine:'dot'}));
 }
 const full=fs.readFileSync(path.join(folder,'activity-expanded.svg'),'utf8').replace(/^[\s\S]*?<svg/,'<svg');
 const audit=JSON.parse(fs.readFileSync(path.join(folder,'audit.json'),'utf8'));
 const body=`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${s.system} 整体业务活动</title><style>body{font:16px/1.6 -apple-system,'PingFang SC',sans-serif;margin:24px;color:#203746}header{max-width:1000px}button,a{margin-right:14px}button{padding:8px 16px}#canvas{height:75vh;overflow:auto;border:1px solid #bacbd5;margin-top:18px;background:#fff}#canvas svg{display:block;max-width:none}aside{padding:15px;background:#f5f8fa}button:focus-visible{outline:3px solid #bc792f}</style><header><h1>${s.system}：整体业务活动图</h1><p>从冻结模型的 ${audit.transitions} 条转移生成业务层视图，得到 ${audit.business_view_states} 个上下文和 ${audit.business_view_transitions} 条业务转移。只读查询经自动投影省略，原记录不变。接收请求后按当前上下文选择已验证分支，执行后回到真实后继状态。回路允许继续交互；没有人为添加业务终态。</p><p>这里展示业务操作层的整体行为。框内操作可能包含等待后台完成，尚未恢复的内部阶段见分页报告。组合路径由模型预测，不能把每条边有证据解释为所有路径都实测过。</p><button id="fit">适合窗口</button><button id="actual">实际大小</button><button id="plus">放大</button><button id="minus">缩小</button><a href="activity-overview.svg">操作层总览</a><a href="activity.uml">UML 源模型</a><a href="activity.json">节点与结果</a><a href="audit.json">证据审计</a><output id="scale"></output></header><div id="canvas">${full}</div><aside>菱形用于合并或选择控制流；绿色框是业务操作；等待请求框标出模型上下文。箭头上的条件是收到的操作请求，不代表服务会自动执行下一业务。UML 源模型保留节点类型、守卫条件和所有转移。</aside><script>const svg=document.querySelector('svg'),box=document.querySelector('#canvas'),view=svg.viewBox.baseVal;let zoom=1;function draw(){svg.style.width=view.width*zoom+'px';svg.style.height=view.height*zoom+'px';document.querySelector('#scale').value=Math.round(zoom*100)+'%'}function fit(){zoom=Math.min(1,(box.clientWidth-16)/view.width);draw()}document.querySelector('#fit').onclick=fit;document.querySelector('#actual').onclick=()=>{zoom=1;draw()};document.querySelector('#plus').onclick=()=>{zoom=Math.min(4,zoom*1.4);draw()};document.querySelector('#minus').onclick=()=>{zoom=Math.max(.02,zoom/1.4);draw()};fit();</script></html>`;
 fs.writeFileSync(path.join(folder,'viewer.html'),body);
 console.log(s.system,'whole activity SVGs rendered');
}
