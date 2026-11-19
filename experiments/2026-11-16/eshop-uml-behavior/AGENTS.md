# eShop UML 行为模型

先读 README.md、LATEST 与 ../ten-system-behavior/inventory.json。源码副本保持不变，任何适配器变化均须重新学习并冻结模型后运行新验证序列。状态转移不得手改，PlantUML 必须由 generate.py 生成。

活动图为领域命令行为的派生视图；序列图来自历史观察，不能把领域测试冒充整链测试，不能补画未观测的消息。当前未完成新服务链验收；不得只因有 8 张图就把系统标记 complete。领域输入范围、固定参数和事件缓冲清理见 README。

默认归档 smoke：python -m unittest discover -s tests -p 'test_*.py' -v。新领域实测：构建 Harness 后 python learn.py。整链扩展只启动本次隔离容器、端口和新数据库，不触碰历史业务库。
