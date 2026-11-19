from pathlib import Path
import json, subprocess
root=Path(__file__).resolve().parents[1]
repo=root/'work/repos/uncermaster-example'
p=root/'work/evidence/repository-snapshots.json'
data=json.loads(p.read_text())
meta=dict(local_name='uncermaster-example',url='https://github.com/man-zhang/microservices-projects.git',sha='35669066791845c3f3239c64fcb521f0600b89a3',commit_date=subprocess.check_output(['git','-C',str(repo),'log','-1','--format=%cI'],text=True).strip(),license_files=[],source_status='')
data=[x for x in data if x['local_name']!='uncermaster-example']+[meta]
p.write_text(json.dumps(data,ensure_ascii=False,indent=2))
p=root/'AGENTS.md'; s=p.read_text()
s=s.replace('优先电商与 healthcare，也可以含 AI／Agent。','明确以本地 healthcare 与 Zhang Man 论文配套电商为参照，寻找类似且能提取不确定性的 REST／微服务项目；可含 AI／Agent。不能把泛医疗或泛电商候选替代两个参照。')
s=s.replace('- 原 healthcare 用于已知问题对照。原电商仓库身份尚未确认，不要猜测对应关系。','- 两个参照：本地 `/Users/whytomato/Desktop/healthcare`；Man Zhang、Tao Yue、Andrea Arcuri 的 Fuzzing Microservices in Face of Intrinsic Uncertainties（2026，arXiv:2603.02551）第 5 节脚注 10 直接链接 `https://github.com/man-zhang/microservices-projects` 的 `ecommerce/`。固定提交为 `35669066791845c3f3239c64fcb521f0600b89a3`。电商是构造示例，仓库未实现 UncerMaster 框架；两者属于已知参考案例，不能作为完全未知的保留测试集。')
s=s.replace('- 后续优先：Medplum 真实 FHIR 与许可文本核查、eShop 数据库／消息边界、Petclinic AI 工具异常可达性。更新结论时同步 JSON、HTML 和复现记录。','- 后续优先核对两个参照的原始功能链、源码证据和受控实验，再评价外部候选是否补充新的不确定性来源／传播方式。先前 eShop、Astronomy Shop、Medplum 等仅是扩展候选。电商组件 smoke 入口为 `tests/run_uncermaster.py`，不代表完整部署。更新结论时同步 JSON、HTML 和复现记录。')
p.write_text(s)
p=root/'work/build_report.py';s=p.read_text()
insert=""" dict(id='uncermaster',repo='uncermaster-example',name='Zhang Man 论文配套电商（UncerMaster running example）',priority='指定参照：论文电商',domain='结算、支付、风控、订单确认、物流',protocol='REST 入口＋gRPC＋Kafka；共享 PostgreSQL',license='固定提交未发现 LICENSE 文件；公开可读不等于已确认再分发许可',
      reason='论文第 5 节脚注 10 直接链接该仓库，已建立论文与源码对应关系。它与本地 healthcare 共同作为后续选库参照。',
      uncertainty='汇率刷新／缓存／fallback 改变相同购物篮的报价；订单确认先保存再调用发货，存在部分执行与重试边界；物流记录可能缺少 trackingId；历史特征变化影响风控阈值决策。',
      boundary='UncerMaster 是论文提出的框架，仓库只实现简化电商示例。外部欺诈信号由用户固定种子生成；ensemble 也以固定种子构造，不能声称相同全部输入下逐次随机。论文中的概率示例是 hypothetical，不是本次测量结果。',
      validation='4 个新增组件 smoke：原 ExchangeRateService 的真实本地 HTTP 正常→503、缺失汇率、缓存；原 ExternalFraudClient 固定输入重复 100 次。执行结果见日志与 XML；未部署 Kafka／PostgreSQL／gRPC 全链。',
      next='验证订单确认的保存→RPC 失败→事件重放，比较持久化状态与调用方观察；与 healthcare 资源就绪信息的传播做对照。',
      evidence=[evidence('uncermaster-example','README.md','framework itself','示例与尚未实现的框架的边界',4), evidence('uncermaster-example','ecommerce/checkout-service/src/main/kotlin/com/example/ecommerce/checkout/ExchangeRateService.kt','return try','实时汇率失败后固定 fallback，缺少币种时返回 1',10),evidence('uncermaster-example','ecommerce/order-confirmation-service/src/main/kotlin/com/example/ecommerce/orderconfirmation/OrderConfirmationService.kt','if (repository.existsByOrderId','先存在性检查再写确认；RPC 在写入之后',50),evidence('uncermaster-example','ecommerce/shipping-service/src/main/kotlin/com/example/ecommerce/shipping/ShippingGrpcService.kt','val dispatchResult','dispatch status 未用于响应；trackingId 可为空',24),evidence('uncermaster-example','ecommerce/fraud-service/src/main/kotlin/com/example/ecommerce/fraud/ExternalFraudClient.kt','val random','固定用户种子使同输入信号可重复',3),evidence('uncermaster-example','ecommerce/fraud-service/src/main/kotlin/com/example/ecommerce/fraud/FraudScoringEngine.kt','baseSeed =','固定 ensemble 种子和手设权重；不代表训练或校准证据',10)]),
"""
s=s.replace('candidates = [\n','candidates = [\n'+insert)
s=s.replace("priority='首选：电商主案例'","priority='扩展：故障控制与遥测'")
s=s.replace("priority='首选：REST＋AI 对照'","priority='扩展：REST＋AI 对照'")
s=s.replace("priority='首选研究内容；许可文本待核'","priority='扩展：转院业务；许可待核'")
s=s.replace("priority='优先：业务状态不确定性'","priority='扩展：业务状态不确定性'")
s=s.replace("selection='eShop 用于业务状态变化；Astronomy Shop 用于受控故障与遥测；Petclinic 用于 REST 信息丢失。Medplum 为医疗扩展，仍待真实 FHIR 验证和许可文本核查。'","selection='本地 healthcare 与 Zhang Man 论文配套 ecommerce 为指定参照；其他仓库为补充候选，按可提取来源、传播链和证据质量比较。'")
s=s.replace("next_batch=['Petclinic AI 工具 Jackson 异常的实际可达性','Medplum 真实 FHIR 服务和许可文件核查','eShop PostgreSQL／RabbitMQ 边界实验','补充与现有电商项目的身份对应；尚未找到原电商仓库身份']","paper_reference=dict(authors=['Man Zhang','Tao Yue','Andrea Arcuri'],title='Fuzzing Microservices in Face of Intrinsic Uncertainties',year=2026,venue='arXiv preprint',id='2603.02551',url='https://arxiv.org/html/2603.02551v1',locator='Section 5, footnote 10',repository='https://github.com/man-zhang/microservices-projects'),\n    next_batch=['指定电商订单确认保存与 RPC 失败后的重放实验','healthcare 原工具状态如何影响 Agent 下游决策','按两个参照重新比较外部候选；暂缓泛项目扩展']")
s=s.replace('eShop 适合研究库存确认随时间失效和消息重放；Astronomy Shop 提供故障控制与遥测；Petclinic 提供最小的 REST 信息丢失案例。新增实测提高了 eShop 的优先级。Medplum 的转院流程最接近原 healthcare，仍需真实 FHIR 服务验证和许可文本核查。','明确的两个参照是本地 healthcare，以及 Zhang Man 论文配套的 ecommerce。后续寻找业务链和不确定性传播方式与它们相关的外部项目。此前检索的 eShop、Astronomy Shop、Medplum 等保留为扩展候选，不再代替原参照。')
s=s.replace('累计检查 9 个公开候选，其中 6 个下载并固定到提交版本，另复查原 healthcare。已执行 65 个上游测试和 15 个新增 smoke 用例，共 80 个。','本报告列出论文电商及 9 个扩展候选，其中 7 个纳入固定提交证据表，另复查本地 healthcare。前两轮执行 80 个测试；本轮增加论文电商 4 个组件 smoke。')
s=s.replace('<nav><a href="#criteria">','<nav><a href="#anchors">两个指定参照</a><a href="#uncermaster">论文电商</a><a href="#criteria">')
anchor='''<section id="anchors"><h2>两个指定参照及论文对应关系</h2><p>本地参照为 <code>/Users/whytomato/Desktop/healthcare</code>。论文参照为 Man Zhang、Tao Yue、Andrea Arcuri，<i>Fuzzing Microservices in Face of Intrinsic Uncertainties</i>，2026，arXiv:2603.02551；<a href="https://arxiv.org/html/2603.02551v1#S5">第 5 节脚注 10</a>直接链接作者仓库的 <code>ecommerce/</code>。本轮固定提交为 <code>35669066791845c3f3239c64fcb521f0600b89a3</code>。</p><p>论文电商的 REST 入口是 Checkout 与 Payment，内部有 gRPC 与 Kafka，并使用共享 PostgreSQL。它是构造的说明示例，不能当成已实现的 UncerMaster 平台或工业验证。</p><p>比较重点是业务证据如何随调用和事件变化：healthcare 中资源服务不可用却产生就绪载荷；电商中实时汇率失败却产生数值报价、订单已保存但发货尚未完成。前者已有 HTTP 组件复现；后者的汇率路径本轮实测，订单重放链仍是待验证的源码推断。</p><p>这两个系统都已被用于研究设计，应作为开发和解释案例。外部仓库才可用于按项目隔离的泛化评价，且须排除同源代码泄漏。Fraud 的固定种子、确定性校验失败可作负对照，检验提取器是否过度识别不确定性。</p></section>'''
s=s.replace('<section id="criteria">',anchor+'\n<section id="criteria">')
s=s.replace('本轮没有定位到此前电商项目的确切仓库身份，未把新检索到的电商项目冒充为原项目。','论文电商身份现已由论文脚注与作者仓库相互核对，见上方两个指定参照。')
s=s.replace('先围绕两个独立项目建立小型开发集，再以医疗项目作跨领域保留集。','先以本地 healthcare 和论文电商建立开发与解释样本，再从独立的外部候选中保留评价项目。两个已知案例都不作为完全未知的保留集。')
s=s.replace('1. repository-candidates.json 固定了 6 个上游仓库','1. repository-candidates.json 固定了 7 个上游仓库')
s=s.replace('- 原电商项目的仓库身份仍未找到；不要推断。','- 论文电商已定位：Man Zhang 等（2026）arXiv:2603.02551 第 5 节脚注 10，man-zhang/microservices-projects/ecommerce。\n- 优先执行指定电商的订单确认部分进展／重放边界，再以 healthcare 比较；泛项目扩展暂缓。')
s=s.replace('上游代码未修改。Medplum npm lock','8. 论文电商：python3 tests/run_uncermaster.py；隔离 Maven 工程复制两个原始类，校验字节一致。\n   3 个真实 loopback HTTP 用例＋1 个固定信号重复用例，不运行完整分布式系统。\n上游代码未修改。Medplum npm lock')
s=s.replace('<tr><td>Medplum 上游测试</td>','<tr><td>指定论文电商 smoke</td><td>4 / 4 通过</td><td>原汇率服务＋真实 loopback HTTP；固定用户欺诈信号，非整套系统</td></tr><tr><td>Medplum 上游测试</td>')
s=s.replace('此前开题记录仅用于确定研究边界，本轮未重新综述相关论文。','开题记录用于确定研究边界；本轮额外核对 Zhang 等（2026）论文第 5 节与作者源码，不是对 UncerMaster 的实现或评价。')
s=s.replace("verified='仓库 README 核查；未下载、未运行'),\n dict(name='Sock Shop'","verified='已下载待审；尚未实测，暂缓优先级'),\n dict(name='Sock Shop'")
p.write_text(s)
