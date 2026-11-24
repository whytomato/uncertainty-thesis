# 方法实现

保存毕设方法的实现与可运行入口。研究脚本随各次实验保存在[实验目录](../experiments/README.md)。此目录目前没有独立发布的通用算法包。

[immich_search_model.py](immich_search_model.py) 读取固定 Immich 样本的搜索观测与事件摘录，生成带证据引用的 SysML v2 动作流程。只依赖 Python 标准库。输入、输出、复跑命令与证据边界见[实验记录](../experiments/2026-11-23-immich-search/README.md)。
