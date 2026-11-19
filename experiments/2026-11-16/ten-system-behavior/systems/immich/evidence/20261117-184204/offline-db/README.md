# 红方块案例的离线数据库复核

这份数据来自 2026 年 11 月 17 日 18:42 那批 Immich 实验。只读打开原 Lima 磁盘上的 PostgreSQL 14 数据卷后，以该批上传响应返回的 11 个资产 UUID 为筛选条件，按系统目录确认表、列、类型和对应物理文件。用堆元组的事务标志与必要的提交状态区分有效行与旧行。读取范围包括业务表和系统元数据，导出内容限于合成图片对应的业务字段。原卷未启动。

[业务行及来源位置](business-rows.json)记录了 11 份资产、5 条仍在的相册关联和 11 份搜索向量。资产的最终状态是 8 份 active、3 份 trashed，与原测试针对各 ID 的最后一次 SQL 回读相符。每份向量都从该行的两个 TOAST 分块取回，包含 512 个小端 float32 值。测试脚本在相同像素中写入不同的 PNG 研究标记；11 份文件的 SHA-256 不同，取出的向量逐字节相同，因此共用一个 2,048 字节文件。

`search_events` 的 23 个结果来自原始 HTTP 返回，15 次返回资产、8 次返回空列表。每项保留原请求编号和返回顺序，便于与当时的资产操作核对。数据库保存的是停机后的状态；上传脚本在查询前等待向量写入，所以现有记录仍无法回答向量尚未生成时的即时搜索结果。

在本库根目录运行 `python3 -m unittest discover -s tests -p test_immich_volume_projection.py`，可逐项对照上传、SQL 回读、图片及搜索结果。如有该次卷的只读 PGDATA，可另运行 `python3 verify_pgdata.py /path/to/PGDATA`，从固定物理文件和行位置独立复查资产 ID、相册关联和向量原始字节。存储坐标中的 block 自 0 起、slot 自 1 起。[PostgreSQL 14 页和行布局](https://www.postgresql.org/docs/14/storage-page-layout.html) · [PostgreSQL TOAST 存储](https://www.postgresql.org/docs/14/storage-toast.html)
