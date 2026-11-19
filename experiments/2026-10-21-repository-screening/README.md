# 10 月 20–21 日选库与实验

从[选库报告](outputs/restapi-uncertainty-research.html)可进入十个候选系统的分析。[固定版本](outputs/repositories.json)、[源码引用](outputs/source-index.json)、[原测试](outputs/tests)和[实验记录](outputs/evidence)保留在同一目录结构中。[复现说明](outputs/reproduce.txt) 记录当时的环境和命令。工作目录中另一份 Petclinic 重试结果和用例输出保存在 [work/evidence](work/evidence)。

在 `outputs/tests` 目录可离线核查来源、排名和导航。

```sh
python3 -B -m unittest test_report_catalog test_report_navigation test_research_design -v
```

[附件清单](archive-files.json) 列出保留在原机的服务和构建日志、宿主机软件信息以及压缩副本。归档报告中涉及这些附件的链接、原始报告和归档版的 SHA-256 一并列出。历史测试与校验结果保留各自日期和适用范围。
