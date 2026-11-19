# Lima 实验卷的 SQLite 读回

2026 年 11 月 19 日从本地三份关闭的 Lima 磁盘镜像读取 rootless Docker 的数据卷。常见 SQLite 文件名且文件头有效的 20 份数据库都位于 real-business-lab。16 份业务数据库按原测试选取表和列，有现存 WAL 或 journal 时一同读取。每个导出给出库内行数、与当次实验记录逐字段相同的行、原始事件路径和序号。完整数据库中的认证、会话、连接配置及调度数据仍在本地。[镜像路径、文件及字节摘要](inventory.json)

WrenAI、Kanboard、FreshRSS、Linkding、Mealie、Memos、Navidrome 和 Vikunja 的导出共有 109 条按原查询字段与历史记录匹配的行。不同查询投影可能指向同一实体。一次 Linkding 失败运行在写后状态快照之前结束，归档按该次 HTTP 请求的合成 URL 和标签回读到 1 个书签、2 个标签。现存库反映实验结束后保留的状态；初次归档里的逐步运行记录用于追溯先后顺序。

两份 Linkding tasks.sqlite3 和两份 Paperless celerybeat-schedule.db 保存后台任务。历史实验未用这些表验证业务对象，四份均只记录文件路径和摘要。个别失败运行没有足够的历史业务行可与库中现状匹配，导出只列原测试业务表的行数。卷外容器可写层、其他数据库格式和自定义无扩展名的文件不在本次 SQLite 检索范围。
