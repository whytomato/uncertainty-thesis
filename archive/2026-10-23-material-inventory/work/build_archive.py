from pathlib import Path
import hashlib
import json
import shutil
from urllib.parse import quote

BASE = Path('/Users/whytomato')
OUT = Path('/Users/whytomato/Documents/Codex/2026-10-23/ni/outputs/uncertainty-research')
DESKTOP = BASE / 'Desktop/论文'
COD = BASE / 'Documents/Codex'
LATEST = COD / '2026-10-20/z/outputs'
EARLY = COD / '2026-09-09/diao/outputs'
PROPOSAL = COD / '2026-09-24/wo/outputs'
manifest = []
by_hash = {}

def source_label(p):
    return str(p.relative_to(BASE))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def add(src, dest, category, status, deduplicate=False):
    sha = digest(src)
    if deduplicate and sha in by_hash:
        row = by_hash[sha]
        if source_label(src) not in row['sources']:
            row['sources'].append(source_label(src))
        return row['path']
    dst = OUT / dest
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and digest(dst) != sha:
        raise ValueError(f'Conflicting destination: {dest}')
    shutil.copy2(src, dst)
    row = dict(path=dest, category=category, status=status, bytes=src.stat().st_size,
               sha256=sha, sources=[source_label(src)], transformation='none')
    manifest.append(row)
    by_hash.setdefault(sha, row)
    return dest

def write(name, text):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')

def link(label, target):
    return f'[{label}]({quote(target, safe="/.-")})'

OUT.mkdir(parents=True, exist_ok=True)

# Keep the complete report package, including its historical evidence and scripts.
for src in sorted(LATEST.rglob('*')):
    if src.is_file() and '__pycache__' not in src.parts and src.suffix != '.pyc':
        add(src, 'reports/repository-screening/2026-10-21/' + str(src.relative_to(LATEST)),
            'repository-screening', 'snapshot-2026-10-21')

for src in sorted((COD / '2026-10-08/restapi-ai-agent/outputs').iterdir()):
    if src.is_file():
        add(src, 'archive/repository-screening/2026-10-08/' + src.name,
            'repository-screening', 'historical')

for src in sorted(PROPOSAL.glob('*.html')):
    add(src, 'proposal/' + src.name, 'proposal', 'research-draft')

add(DESKTOP / '开题选题-不确定性传播.pptx', 'proposal/开题选题-不确定性传播.pptx',
    'topic-selection', 'topic-draft')
for src in sorted(DESKTOP.glob('*.pptx')):
    if src.name != '开题选题-不确定性传播.pptx':
        add(src, 'presentations/' + src.name, 'presentation', 'desktop-selection')

paper_specs = [
    (DESKTOP/'Uncertainty_Modeling_for_SysML_v2(1).pdf', 'modeling/psum-sysml-v2.pdf',
     'Integrating PSUM-Based Uncertainty Modeling into SysML v2', 'Man Zhang; Yunyang Li; Tao Yue', 52,
     'PSUM 与 SysML v2 的不确定性表达；按本地稿件首页题名登记。'),
    (DESKTOP/'uncertest_jss_full.pdf', 'testing/uncertest-jss.pdf',
     'Uncertainty-wise Test Case Generation and Minimization for Cyber-Physical Systems',
     'Man Zhang; Shaukat Ali; Tao Yue', 39, '不确定环境下的测试生成与最小化。'),
]
pdfdir = COD/'2026-09-09/diao/work/se-research'
paper_specs += [
    (pdfdir/'icse2012.pdf', 'modeling/partial-models-icse2012.pdf',
     'Partial Models: Towards Modeling and Reasoning with Uncertainty',
     'Michalis Famelis; Rick Salay; Marsha Chechik', 11, '部分模型中的不确定性表示与推理。'),
    (pdfdir/'re2012-complete.pdf', 'modeling/requirements-partial-models-re2012.pdf',
     'Managing Requirements Uncertainty with Partial Models',
     'Rick Salay; Marsha Chechik; Jennifer Horkoff', 10, '需求不确定性、模型细化与追踪关系；使用完整文件。'),
    (pdfdir/'ifm2019.pdf', 'testing/hyppotest-ifm2019.pdf',
     'HYPpOTesT: Hypothesis Testing Toolkit for Uncertain Service-based Web Applications',
     'Matteo Camilli; Angelo Gargantini; Rosario Madaudo; Patrizia Scandurra', 8, '服务系统测试与参数不确定性。'),
    (pdfdir/'icst2021.pdf', 'testing/uncertainty-aware-exploration-icst2021.pdf',
     'Uncertainty-aware Exploration in Model-based Testing',
     'Matteo Camilli; Angelo Gargantini; Patrizia Scandurra; Catia Trubiani', 11, '不确定性感知的模型测试探索。'),
    (pdfdir/'metric2020.pdf', 'testing/metric-model-based-hypothesis-testing.pdf',
     'Model-based Hypothesis Testing of Uncertain Software Systems',
     'Matteo Camilli; Angelo Gargantini; Patrizia Scandurra', 28,
     'METRIC 方法。原文件名含 2020，但首页有期刊模板日期；此处不据文件名确认发表年份。'),
]
papers=[]
for src, dest, title, authors, pages, note in paper_specs:
    add(src, 'papers/' + dest, 'paper', 'local-manuscript')
    papers.append(dict(path=dest, title=title, authors=authors, pages=pages, note=note))

# Older presentation variants stay in the historical collection; exact copies get one entry.
for src in sorted(EARLY.iterdir()):
    if src.suffix == '.pptx':
        add(src, 'archive/presentation-drafts/source-2026-09-09/' + src.name,
            'presentation', 'historical-version-not-certified-final', deduplicate=True)
    elif src.suffix == '.md':
        add(src, 'reports/literature/' + src.name, 'literature-review', 'historical-research-notes')

# Record desktop copies as additional provenance, without duplicating their bodies.
for src in sorted((DESKTOP/'开题').glob('*.html')):
    sha=digest(src)
    if sha not in by_hash:
        raise ValueError(f'Desktop report has an unhandled variant: {src}')
    if source_label(src) not in by_hash[sha]['sources']:
        by_hash[sha]['sources'].append(source_label(src))

write('catalog/manifest.json', json.dumps({'schema_version':1,'archived_on':'2026-10-23',
    'scope':'Copies of identified local research documents and complete report dependencies; generated navigation is excluded from this checksum inventory.',
    'files':manifest}, ensure_ascii=False, indent=2)+'\n')

write('papers/README.md', '# 论文原文\n\n共 7 篇，均来自已找到的本地文件。题名、作者和页数按文件内容核对；归档不等于重新验证论文结论或发表状态。\n\n'
    + '\n\n'.join(f"## {p['title']}\n\n{p['authors']}。{p['pages']} 页。\n\n{link('PDF 原文', p['path'])} · {p['note']}" for p in papers)
    + '\n\n其他仅有链接的文献保留在 [文献调研](../reports/literature/) 中，不将网页链接标为已下载全文。论文版权归原作者或权利人，仓库不对论文另行授予开源许可。\n')

write('proposal/选题记录.md', '''# 选题记录

整理日期：2026-10-23。以下是已归档材料之间的对照，不是正式定题审批记录。

| 材料 | 材料明确写出的研究方向 | 归档定位 |
| --- | --- | --- |
| [选题 PPT](开题选题-不确定性传播.pptx) | Agent 系统中的信息不确定性传播；包含单 Agent 多步骤与多 Agent 协作。原稿注明选题阶段。 | 保留为独立选题记录，不改写成 SysML v2 题目。 |
| [开题相关调研](sysmlv2-uncertainty-proposal-review-2026-10.html) | 给定代码、需求文档和数据，识别不确定性来源、影响与传播关系，生成有依据的 SysML v2 模型。正文日期为 2026-10-08。 | 开题背景、相关工作、潜在贡献与验证方案的阅读入口。 |
| [研究方案](sysmlv2-uncertainty-thesis-report.html)与[补充调研](sysmlv2-uncertainty-research-report-2026-10.html) | 从工程资料生成不确定性模型，以 SysML v2 表达。 | 相关研究草稿，保留原文。 |
| [2026-10-21 选库报告](../reports/repository-screening/2026-10-21/restapi-uncertainty-research.html) | 为自动生成不确定性模型筛选源码材料，首批候选为 Petclinic、Quarkus Super Heroes、Spring AI Travel Agent。 | 当前找到的较新选库记录；报告明确自动提取和模型生成尚未实现。 |

这两条研究思路存在交集，但研究对象、输出和评价方式并不完全相同。现有材料不足以认定其中一个已是最终获批题目，因此仓库使用较宽的名称 `uncertainty-research`。

后续更新时，把新的定题说明、日期和依据写入本文件；原稿保留。不要仅按文件名里的 final、最新版或文件修改时间判定正式版本。

研究边界以原文为准：SysML v2 是表达语言；已有源码可以支持调用、分支和状态关系，概率、传播强度和运行行为需要另外的证据。报告中的方案与已执行实验分别阅读，历史运行日志不代表本次重新实测。
''')

write('README.md', '''# 不确定性研究资料库

归档开题与选题记录、论文原文、文献调研、代码仓库筛选报告和汇报材料。归档日期：2026-10-23。仓库由 `whytomato` 持有，以私有仓库保存。

## 从这里开始

1. [选题记录](proposal/选题记录.md)：对照 Agent 信息传播与自动生成不确定性模型两条思路。
2. [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究缺口和验证方案。
3. [代码仓库筛选报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：16 页报告、10 个候选仓库、源码快照和已有运行证据。
4. [论文索引](papers/README.md)：7 篇可读取的论文全文。
5. [完整文件目录](catalog/文件目录.md)：每个归档文件的分类、状态与来源索引。

## 分类

| 目录 | 内容 |
| --- | --- |
| [proposal/](proposal/) | 开题报告、选题 PPT、选题记录 |
| [papers/](papers/) | 按建模、测试分类的论文 PDF |
| [reports/literature/](reports/literature/) | 文献、传播方法和基准调研笔记 |
| [reports/repository-screening/2026-10-21/](reports/repository-screening/2026-10-21/) | 完整选库报告及原有脚本、测试和证据 |
| [presentations/](presentations/) | 桌面“论文”文件夹中选存的 3 份汇报 PPT；不据此宣称最终版 |
| [archive/](archive/) | 较早选库报告与其他 PPT 版本，保留历史差异 |
| [catalog/manifest.json](catalog/manifest.json) | 文件来源、字节数、SHA-256 与状态 |

## 阅读 HTML 报告

GitHub 文件页面显示 HTML 源码。克隆仓库后，在仓库根目录运行：

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

然后打开 <http://127.0.0.1:8000/reports/repository-screening/2026-10-21/restapi-uncertainty-research.html>。也可以下载仓库后直接用浏览器打开 HTML。报告附页、源码快照和证据文件保持原有相对路径。

## 归档规则

- 原论文、PPT、HTML 和已有研究笔记按字节原样保存；重复来源记录在清单中。为保持报告包独立可读，包内引用的论文副本及原始 ZIP 仍保留。
- 目录中的日期遵从原报告标记；历史 PPT 文件夹的日期仅表示来源任务目录日期，不代表发表或定稿日期。
- 不完整的 `re2012.pdf` 未纳入，采用已验证可读取的 `re2012-complete.pdf`；缓存、临时渲染、外部项目完整克隆和无关资料未纳入。详见[归档说明](catalog/归档说明.md)。
- 旧报告里的绝对路径与运行脚本作为历史记录保留。阅读可离线完成；重跑业务实验仍需部署原环境，不保证在新机器直接运行。
- 新材料按内容分类并补充来源、版本说明和校验值；不能把计划、模拟数据或历史测试结果改称新完成的研究结果。
- 论文及源码快照保留各自权利归属。仓库未为第三方资料统一授予许可证。

## 验证归档

```sh
python3 -m unittest discover -s tests -v
```

检查文件清单及哈希、归档覆盖、HTML/Markdown 本地链接与锚点、PPTX/ZIP 完整性、论文基本格式和常见密钥模式。GitHub Actions 会在后续提交时执行相同检查。本次归档检查不代替原研究的业务验收或论文复现实验。
''')

write('AGENTS.md', '''# 研究归档维护约定

本仓库保存研究资料；先读 README、proposal/选题记录.md 和 catalog/归档说明.md。

- 原始论文、幻灯片、报告和历史证据不能静默改写。需要修改时新增版本，说明依据和与原稿的差别。
- 选题记录有两条思路，尚不能根据现有资料认定最终获批题目。不得依赖聊天记忆替代仓库中的来源记录。
- 区分原文事实、研究设想、源码分析、历史实验和本轮实际验证。缺乏证据的概率、置信度与传播权重保持未知。
- 文献全文放 papers/；报告放 reports/；开题与选题放 proposal/；汇报放 presentations/；被替代版本放 archive/。
- 新增或移动资料后同步 catalog/manifest.json 与 catalog/文件目录.md。记录源文件、字节数、SHA-256、用途与版本状态。生成的导航文档和维护测试不进入资料清单。
- 保留报告所需附页、图片、源码快照和证据；不要把只有首页的 HTML 当成完整报告。
- 不提交凭据、缓存或无关工作文件。第三方文件保留权利归属；不因仓库私有就修改其许可证。
- 运行 `python3 -m unittest discover -s tests -v`。未经明确请求，不运行历史脚本启动服务、安装环境、调用外部模型或改动原始资料目录。
- 当前仓库归属 whytomato。推送前确认认证账号与 remote；不要因 GitHub CLI 当前账号改变而误用其他账号的 SSH 身份。
''')

write('catalog/归档说明.md', '''# 归档说明

## 来源与范围

本轮读取了桌面“论文”目录，以及以下研究任务的输出：`2026-09-09/diao`、`2026-09-24/wo`、`2026-10-08/restapi-ai-agent`、`2026-10-20/z`。另外纳入 `diao/work/se-research` 中可读取的 5 篇相关 PDF。

清单的 `sources` 是相对于原用户目录的来源路径，用于追溯，不是新机器上的运行路径。SHA-256 对应归档文件的实际字节。`transformation: none` 表示未经内容修改。

桌面开题目录中的两个 SysML 报告与 `wo/outputs` 相同；桌面的选库首页与 2026-10-21 完整包首页相同。已合并重复来源，并纳入完整报告包，补齐桌面副本缺少的附页和证据。部分 PPT 也按相同 SHA-256 合并来源；不同内容即便名称含 final 也作为独立历史版本保存。

## 排除项及原因

| 材料 | 原因与处置 |
| --- | --- |
| `Documents/Codex/2026-09-09/diao/work/se-research/re2012.pdf` | PDF 读取报错 `Stream has ended unexpectedly`；使用同目录可读取的 10 页 `re2012-complete.pdf`，原文件未删除。 |
| 各目录 `__pycache__/`、`.pyc` | Python 缓存，无归档价值。 |
| 过程截图、临时渲染、工作目录中的 PPT candidate 和 before 备份 | 已收录产出目录中的版本，本轮不把编辑过程缓存当作研究交付。报告中引用的证据截图仍保留。 |
| `wo/outputs/uncertainty-demo/` | 构造演示代码和数据，不属于本轮论文与报告归档；不作为真实研究实测成果。 |
| 外部项目完整克隆与 robot_localization 等工作树 | 本轮归档研究材料，报告已包含所引用源码快照及提交号；不复制开发环境。 |

未全盘扫描云盘、邮件、浏览器下载记录等位置，因此这里说明的是已找到并核实的本地材料范围，不声称覆盖所有研究资料。

## 版本和使用边界

- `desktop-selection` 表示用户在桌面论文目录选存的材料，不能据此推断已正式定稿。
- `research-draft`、`topic-draft` 是研究与选题草稿；`historical` 等状态表示保留历史版本，不覆盖当前阅读入口。
- 完整报告包中的日志、测试脚本、哈希清单和 ZIP 均作为原产出保存；其测试结果只对应原报告记录的环境和时间。
- 报告脚本中原有绝对路径没有迁移修改。此仓库提供材料可读性和完整性，不承诺无环境准备即可复现所有历史实验。
- 未下载只有文献链接而无本地全文的论文；相应链接和调研摘要仍在原笔记中。
''')

groups={}
for row in manifest:
    groups.setdefault(row['category'],[]).append(row)
lines=['# 文件目录','','共 '+str(len(manifest))+' 个归档文件。生成的 README、索引和维护测试不计入；报告包内为保持链接保留的副本计入。原始来源与校验值见 [manifest.json](manifest.json)。','']
for category, rows in groups.items():
    lines += ['## '+category,'','| 文件 | 状态 | 大小 |','| --- | --- | --- |']
    for r in rows:
        lines.append('| '+link(r['path'],'../'+r['path'])+' | '+r['status']+' | '+str(r['bytes'])+' B |')
    lines.append('')
write('catalog/文件目录.md','\n'.join(lines)+'\n')
write('.gitignore','__pycache__/\n*.py[cod]\n.DS_Store\n.venv/\n.env\n.env.*\n')
write('.github/workflows/archive-check.yml','''name: Archive integrity
on: [push, pull_request]
permissions:
  contents: read
jobs:
  archive:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check archive integrity
        run: python3 -m unittest discover -s tests -v
''')
print(json.dumps({'files':len(manifest),'bytes':sum(r['bytes'] for r in manifest),'papers':len(papers),'categories':{k:len(v) for k,v in groups.items()}},ensure_ascii=False))
