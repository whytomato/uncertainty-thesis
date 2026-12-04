# 十个行为建模项目的源码

各目录保存实验工作副本所对应的上游提交。目录内保留上游文件内容、许可证与 Git 文件模式。报告记录与本地补丁可用来核对实验时的差异。

[带源码链接的行为建模报告](../../../reports/behavior-modeling/README.md) · [逐文件排除项、Git 对象及源码见证](versions.json) · [工作副本与实验改动说明](../README.md)

| 项目源码 | 上游提交 | 收录文件数 | 实验改动 |
| --- | --- | ---: | --- |
| [petclinic](petclinic/) | [`e8b747ab5227`](https://github.com/spring-petclinic/spring-petclinic-microservices/tree/e8b747ab522721076cacb5cf688eb8a54ba8c5c9) | 200 | [实验补丁](../local-changes/67add7b35fb7b67abfda0dcfe02af9ee614bdfc8e9c251999827108082c96bc3.patch) |
| [quarkus](quarkus/) | [`0d5a6a32dbfc`](https://github.com/quarkusio/quarkus-super-heroes/tree/0d5a6a32dbfc387f52be407a8f5a515881c9cf00) | 1,287 | 无已登记补丁 |
| [banking](banking/) | [`3d2cae717561`](https://github.com/briandenicola/online-banking-demo/tree/3d2cae7175610c4f9ba0904597e2340ab52db091) | 1,037 | [实验补丁](../local-changes/7954f8d5f9ff1d683b66e364a1ac15eeb4988fe1f41ac0b81f03d2ab3470e43e.patch) |
| [eshop](eshop/) | [`913acea66708`](https://github.com/dotnet/eShop/tree/913acea66708a59595351174cee9b29f37179d29) | 1,145 | [实验补丁](../local-changes/ebbd03bbb7c410229d0766f7db7f2b5da772058045a2894e3d7117ed230dea50.patch) |
| [otel](otel/) | [`85c2cb253ae3`](https://github.com/open-telemetry/opentelemetry-demo/tree/85c2cb253ae3519ef2b3a02984c32614106de5ea) | 612 | [实验补丁](../local-changes/818cf2afbae9208a1dc2b53a3aeb74b7dbce2859cd46dad58ea13c2884e52977.patch) |
| [aks-store](aks-store/) | [`3c3ba3bd999d`](https://github.com/Azure-Samples/aks-store-demo/tree/3c3ba3bd999d0b2d78eece1adac84b712b7d9c4f) | 343 | 无已登记补丁 |
| [onyx](onyx/) | [`5341a9f65925`](https://github.com/onyx-dot-app/onyx/tree/5341a9f6592554e2ea882a48ab8d184752633cea) | 9,747 | 无已登记补丁 |
| [weknora](weknora/) | [`f17ee8a8da90`](https://github.com/Tencent/WeKnora/tree/f17ee8a8da901bd658a4cb25f40b5fd41adbfdd7) | 5,867 | 无已登记补丁 |
| [wrenai](wrenai/) | [`c900cd8180c9`](https://github.com/Canner/WrenAI/tree/c900cd8180c9d9d36515300df9efc810c0a1e937) | 1,734 | [实验补丁](../local-changes/eaa268a4f89c00a2a7ab7c8259a493ecb010bec9f7b0b4a391c376f5b28128b9.patch) |
| [immich](immich/) | [`587f549f46f1`](https://github.com/immich-app/immich/tree/587f549f46f1cd1822a06e16dcccecef04ea4565) | 3,472 | 无已登记补丁 |

WrenAI 内含当时固定的 [wren-engine](wrenai/wren-engine/) 源码。Immich 的测试媒体独立存放，版本为 [`6742055402de`](https://github.com/immich-app/test-assets/tree/6742055402de1aa48f93d12ded7d18f4057f9d1f)。Onyx 的企业许可目录保留对应 Git 对象和上游入口。Banking 的协作历史与缓存、少量带密钥形式固定值的文件按路径记在版本清单中。

按记录应用 5 份补丁后，29 项历史源码 SHA-256 全部吻合。其中 eShop 的 `CatalogContextSeed.cs` 和 OTel 的 `tools.py` 在实验副本中有改动。
