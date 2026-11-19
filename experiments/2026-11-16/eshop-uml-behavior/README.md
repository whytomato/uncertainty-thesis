# eShop 订单业务 UML 行为模型

打开 report.html。活动图、状态机图和序列图的可编辑 PlantUML 源文件、SVG、PNG 位于 diagrams/。采用 UML 2.x，不使用 SysML v2，不把 PlantUML 文本宣称为 UML XMI 工具互操作模型。

当前是可验证的订单领域模型及历史整链交互视图，**不是完整服务链建模验收完成**。十系统总范围和缺口见 ../ten-system-behavior/。

## 本次真实执行

复制本机 eShop 的 Ordering.Domain 原始 C# 文件，逐文件保存哈希，未修改业务逻辑。在独立 .NET 10 进程中编译执行。测试适配器通过反射发现改变订单状态的公开方法，每次重置创建新的 Order 和固定商品，不手写状态转移表。

AALpy 2.0.0 L* 学到 6 个状态、42 条转移。输出抽象是原方法返回后的 OrderStatus、领域异常类别、产生的领域事件类别。消息、Description、总价和前后状态仍保留在 raw.jsonl / queries.jsonl。事件缓冲在每一步前清空，以观察本步产生的事件；没有模拟事件消费者。7 类输入包括 6 个状态方法和 Read。商品固定为 ID 1、单价 10、数量 2；库存拒绝参数为 [1]。不预测任意商品、金额、身份或并发。

冻结模型后，执行 250 条未参与学习的新序列，共 4,263 步，覆盖 42 条转移，0 反例。数据没有回灌。模型哈希和计划在 LATEST 指向的 evidence 子目录。学习与验证使用同一版本适配器；这是领域级有限测试，不是整套微服务等价性证明。

值得保留的实际行为：Paid 后取消抛出 OrderingDomainException；重复取消已经 Cancelled 的订单仍产生 OrderCancelledDomainEvent；库存拒绝的取消方法把 AwaitingValidation 改为 Cancelled，却没有产生领域事件。没有把这些行为按理想流程修改。

## 三种 UML 图

- 状态机：直接遍历学习结果，主图展示 8 条改变状态的边；保态、异常、重复操作在完整 42 条转移表中保留。没有擅自给 Shipped 或 Cancelled 增加终结节点。
- 活动图：按每个命令的学习结果生成分支，guard 是实测的当前订单状态集合，action 是响应、后状态和产生的事件。这是命令业务行为的活动视图，不是假装由源码 AST 推出的实际控制流，不推断未测试的库存金额条件。
- 序列图：直接读取 2026-11-09 已通过的整链事件记录，包含认证、目录、购物车、提交订单、状态轮询与独立 SQL 回查。相同结果连续轮询仅折叠显示，原记录序号保留。没有观测到的内部 RabbitMQ 消息不补画。历史购物车是前次失败尝试创建的，本次复用，不增加一次虚构写入。

## 已补齐的新整链证据

2026-11-17 在独立新 PostgreSQL、Redis、RabbitMQ 和原应用二进制中执行四条新序列：提交后取消、支付后发货、库存不足拒绝、模拟支付失败。四个订单最终 SQL 状态与 API 一致；原始事件 UUID 匹配到 18 次跨服务投递。数据在 `../ten-system-behavior/systems/eshop/LATEST` 指向的证据目录，执行脚本为该目录上层 `live.py`，消息提取为 `extract_interactions.py`。本次设置宽限期为 0、轮询周期为 1 秒，并显式切换原模拟支付器的成功配置；这些是实验配置，不宣称真实扣款。模型的 250 条领域验证与四条服务链验证分别报告。原数据库未使用，新进程和容器已关闭，新数据卷与失败尝试保留。

## 复现

需要已有 .NET 10 SDK，设置 ESHOP_DOTNET，或使用 learn.py 中已验证的本机 SDK 路径。依赖的两份 MediatR DLL 和原始源码已保留。Python 使用 aalpy==2.0.0。

```
$ESHOP_DOTNET build harness/Harness.csproj --ignore-failed-sources
python learn.py
python generate.py
java -Djava.awt.headless=true -jar /path/to/plantuml-1.2025.4.jar -charset UTF-8 -tsvg diagrams/*.puml
python -m unittest discover -s tests -p 'test_*.py' -v
python tests/check_diagrams.py
```

浏览器检查需要 Playwright 和本机 Chrome。所有本次领域进程、整链进程和容器已退出，端口关闭经过检查。历史源码与数据库保持原样。

方法参考：OMG UML 2.5.1 https://www.omg.org/spec/UML/2.5.1 ，AALpy https://github.com/DES-Lab/AALpy ，PlantUML https://plantuml.com/ 。
