# 方法实现

[downstream_actions.py](downstream_actions.py) 从单项干预的有序事件中判断哪个结果改变了后续调用，核对调用条件并筛掉窗口内仅复制的字段。[三系统复验与模型](../experiments/2026-11-25-action-effects/README.md)

[discover_outcome_predicates.py](discover_outcome_predicates.py) 从已记录的标量响应生成等值命题，对每组候选区分字段分别检查反例、覆盖与两侧见证。[Petclinic、Quarkus 实验与复算](../experiments/2026-11-25-predicate-transfer/README.md)

[observation_model.py](observation_model.py) 按操作前可见字段对布尔输出分组，寻找能区分冲突见证的补读字段，生成带见证的 SysML v2 / PSUM 扩展模型。[Onyx、eShop 实验与 WSE 验证器运行方法](../experiments/2026-11-25-psum-decisions/README.md)

[locate_record_branch.py](locate_record_branch.py) 从运行输出检索源码文件、输出语句和条件，并能比较同一动作的分支轨迹。[七库实测和复算命令](../experiments/2026-11-25-record-localization/README.md)

保存毕设方法的实现与可运行入口。研究脚本随各次实验保存在[实验目录](../experiments/README.md)。此目录目前没有独立发布的通用算法包。

[immich_search_model.py](immich_search_model.py) 读取固定 Immich 样本的搜索观测与事件摘录，生成带证据引用的 SysML v2 动作流程。只依赖 Python 标准库。输入、输出、复跑命令与证据边界见[实验记录](../experiments/2026-11-23-immich-search/README.md)。
