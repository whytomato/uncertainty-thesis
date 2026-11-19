from pathlib import Path
p=Path('work/illustrated.py');s=p.read_text()
s=s.replace("systems/otel/workflow/activity-overview.svg","../eshop-uml-behavior/diagrams/order-state-machine.svg")
s=s.replace('图2　OTel：冻结模型派生的业务活动总览','图2　eShop：订单生命周期状态机')
s=s.replace('加购、清空和结算可以重复组合。“结算并等待入账”包含后台等待过程，因此当前图能描述操作结束后的关系，不能单独说明请求返回到入账可见之间的变化。图内操作细节提示来自原图，本报告点击后放大原图。','订单经历提交、库存校验、库存确认、支付和发货；取消操作及库存不足产生不同分支。此图来自真实 Order 领域方法执行结果的学习，展示8条改变状态的转移；其余34条保态转移包含异常、无效顺序、重复操作和读取，未在图中展开。')
s=s.replace('另一个抽象边界：OTel 将数量2、3都记为“2+”，会隐藏原始记录中的数量变化。需要研究这类问题时，应保留数量差值与观测时刻，再学习并验证新版本。抽象丢失信息本身不能证明系统具有随机性。','两图的证据层次不同：Quarkus 展示已关联的服务交互，eShop 展示领域对象的状态变化。eShop 另有四条服务链实测，但尚未与领域模型合成统一的跨服务模型。')
s=s.replace('ten-system-behavior/systems 下的 Quarkus 消息序列图与 OTel 整体活动图','Quarkus 消息序列图与 eshop-uml-behavior 的订单状态机')
s=s.replace('交互图说明证据如何关联，活动图说明当前操作如何组织','交互图说明证据如何关联，状态机说明订单怎样随操作变化')
s=s.replace("html='<!doctype",'''css += """\n.figure-seq img{height:310px}.figure-act{display:grid;grid-template-columns:58% 42%;align-items:center;border:1px solid #dce5ed;padding:12px;gap:0}.figure-act img{height:430px;border:0}.figure-act figcaption{padding:0 12px;font-size:14px;line-height:1.9}.figure-act .caption-title{display:block;margin-bottom:14px} @media print{.figure-seq img{height:70mm}.figure-act img{height:93mm}.figure-act{padding:6px}.figure-act figcaption{font-size:9pt;line-height:1.7}} @media(max-width:520px){.figure-act{display:block}.figure-act img{height:auto}.figure-act figcaption{font-size:12px;padding:8px}.figure-seq img{height:auto}}"""
html='<!doctype''')
p.write_text(s)
