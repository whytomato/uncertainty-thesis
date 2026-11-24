# 组件实验所用的定版源码

以下五个文件用于在本机执行原方法。原工程其余依赖、容器和模型权重未随文件导入。测试夹具单独保存在实验目录。取源位置、提交和归一化换行后的 SHA-256 在[运行入口](../../../experiments/2026-11-23-business-interventions/run.py)中，每次运行先核验。各上游 LICENSE 随附于 licenses/。

| 文件 | 取源位置 |
| --- | --- |
| immich.ts | [immich-app/immich · SmartInfoService](https://github.com/immich-app/immich/blob/587f549f46f1cd1822a06e16dcccecef04ea4565/server/src/services/smart-info.service.ts) |
| onyx.py | [onyx-dot-app/onyx · 项目文件接口](https://github.com/onyx-dot-app/onyx/blob/5341a9f6592554e2ea882a48ab8d184752633cea/backend/onyx/server/features/projects/api.py) |
| weknora.py | [Tencent/WeKnora · Markdown 表格处理](https://github.com/Tencent/WeKnora/blob/f17ee8a8da901bd658a4cb25f40b5fd41adbfdd7/docreader/parser/markdown_parser.py) |
| weknora_mcp.py | [Tencent/WeKnora · MCP 客户端](https://github.com/Tencent/WeKnora/blob/f17ee8a8da901bd658a4cb25f40b5fd41adbfdd7/mcp-server/weknora_mcp_server.py) |
| catalog.cs | [dotnet/eShop · CatalogItem](https://github.com/dotnet/eShop/blob/dc7ea499cd356924fb6689b3702964a5869dbae9/src/Catalog.API/Model/CatalogItem.cs) |

另存了四份 Immich Web 源码，原实验镜像标签为 v3.3.6。它们与上表 Immich 提交下的对应文件具有相同的 Git blob。文件按原名存于 immich-web，上传实验每次重算四个 blob ID。上游文件分别是 web/src/lib/utils/file-uploader.ts、web/src/lib/stores/upload.ts、web/src/routes/UploadAssetPreview.svelte、web/src/routes/UploadPanel.svelte。英文提示取自该标签的 i18n/en.json 中 asset_uploaded 和 upload_success 两项。[上游版本](https://github.com/immich-app/immich/tree/v3.3.6) · [原函数实验](../../../experiments/2026-11-23-immich-ui/upload_signals.cjs)

