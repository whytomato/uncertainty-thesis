from pathlib import Path
from urllib.parse import urlsplit, unquote, quote
import hashlib, json, shutil, re, html, os

BASE=Path('/Users/whytomato/Documents/Codex/2026-10-23/ni')
ROOT=BASE/'outputs/uncertainty-research'
FULL=BASE/'work/full-archive'
if not FULL.exists():
    shutil.move(ROOT,FULL)
ROOT.mkdir(parents=True,exist_ok=True)
old=json.loads((FULL/'catalog/manifest.json').read_text())['files']
selected=[r for r in old if (
    r['category'] in {'proposal','topic-selection','presentation','literature-review','paper'}
    or (r['category']=='repository-screening' and Path(r['path']).suffix=='.html'))]
kept={r['path'] for r in selected}
pdf_hashes={r['sha256']:r['path'] for r in selected if r['category']=='paper'}
old_by_path={r['path']:r for r in old}
omitted=[]
manifest=[]

def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,t):
    dst=ROOT/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8')
def relative(p,source):return quote(os.path.relpath(ROOT/p,(ROOT/source).parent),safe='/.-')

for entry in selected:
    row=dict(entry)
    src=FULL/row['path'];data=src.read_bytes();changes=[]
    if src.suffix=='.html':
        text=data.decode('utf-8')
        def replace(match):
            original=html.unescape(match.group(3));url=urlsplit(original)
            if url.scheme or url.netloc or not url.path:return match.group(0)
            path=((ROOT/row['path']).parent/unquote(url.path)).resolve().relative_to(ROOT).as_posix()
            if path in kept:return match.group(0)
            item=old_by_path.get(path)
            if item and item['sha256'] in pdf_hashes:
                new=relative(pdf_hashes[item['sha256']],row['path'])
                if url.fragment:new+='#'+url.fragment
                reason='relocated-paper'
            else:
                noteid='e-'+hashlib.sha256(path.encode()).hexdigest()[:12]
                new=relative('catalog/local-evidence.html',row['path'])+'#'+noteid
                reason='local-only-evidence'
                omitted.append({'id':noteid,'path':path})
            changes.append({'from':original,'to':new,'reason':reason})
            extra=' data-archive-local-only="true"' if reason=='local-only-evidence' else ''
            return match.group(1)+'='+match.group(2)+html.escape(new,quote=True)+match.group(2)+extra
        text=re.sub(r'\b(href|src)\s*=\s*([\'"])(.*?)\2',replace,text,flags=re.I)
        # A runtime-evidence screenshot is explicitly labeled as local-only, never a broken image.
        def image_notice(m):
            target=re.search(r'\bsrc="([^"]+)"',m.group(0)).group(1)
            return f'<p><a href="{target}">原报告运行截图［本地证据，未上传］</a></p>'
        text=re.sub(r'<img\b[^>]*data-archive-local-only[^>]*>',image_notice,text,flags=re.I)
        assert not re.search(r'<(?:script|link)\b[^>]*data-archive-local-only',text,re.I),row['path']
        if changes:
            note=relative('catalog/local-evidence.html',row['path'])
            banner=f'<aside style="padding:12px 20px;background:#fff3cd;color:#493c13;font:14px/1.6 sans-serif">资料归档版（2026-10-23）：正文文字保留。标有“本地证据”的链接对应未上传的日志、源码快照、运行截图或复现附件；论文已链接到仓库内 PDF。<a href="{note}">查看范围说明</a></aside>'
            text=re.sub(r'(<body\b[^>]*>)',lambda m:m.group(1)+banner,text,count=1,flags=re.I)
            text=re.sub(r'(<a\b[^>]*data-archive-local-only[^>]*>)(.*?)(</a>)',
                        lambda m:m.group(1)+m.group(2)+' <small>［本地证据］</small>'+m.group(3),text,flags=re.S|re.I)
            row['transformation']='archive-html-navigation'
            row['source_sha256']=row['sha256']
            row['changes']=changes
            data=text.encode('utf-8')
    dst=ROOT/row['path'];dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
    row['sha256']=sha(data);row['bytes']=len(data);manifest.append(row)

unique={o['id']:o for o in omitted}
write('catalog/local-evidence.html','''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>本地证据范围说明</title>
<style>body{font:16px/1.8 system-ui,sans-serif;max-width:960px;margin:40px auto;padding:0 24px;color:#253040}li{margin:16px 0;overflow-wrap:anywhere}code{background:#f3f4f6;padding:3px}</style>
<body><h1>本地证据范围说明</h1><p>本仓库只上传论文、开题与选题材料、研究报告和汇报 PPT。完整报告包中的运行日志、源码快照、原始实验结果、脚本和 ZIP 附件未上传；原件仍在本地。点击报告中标有“本地证据”的链接会到达本页，不代表已经打开该证据。</p>
<p>报告内已有公开源码链接仍保留，可访问对应固定提交。历史实验结论保持原文，不代表本次重新实测；这里也没有用说明页代替实验原始数据。</p>
<p>原目录：Documents/Codex/2026-10-20/z/outputs，以及 Documents/Codex/2026-10-08/restapi-ai-agent/outputs。</p><ul>'''
    +''.join(f'<li id="{o["id"]}"><code>{html.escape(o["path"])}</code><br>仅本地留存，未纳入远端文档归档。</li>' for o in sorted(unique.values(),key=lambda x:x['path']))
    +'</ul></body></html>')

for name in ['papers/README.md','proposal/选题记录.md','.gitignore']:
    write(name,(FULL/name).read_text())

write('README.md','''# 不确定性研究资料库

保存开题与选题记录、论文原文、文献调研、代码仓库筛选报告和汇报材料。整理日期：2026-10-23；私有仓库，归属 `whytomato`。

## 阅读入口

1. [选题记录](proposal/选题记录.md)：对照 Agent 信息不确定性传播与自动生成不确定性模型两条思路。
2. [开题相关调研](proposal/sysmlv2-uncertainty-proposal-review-2026-10.html)：背景、相关工作、研究缺口和验证方案。
3. [代码仓库筛选报告](reports/repository-screening/2026-10-21/restapi-uncertainty-research.html)：完整保留 16 页正文，含 10 个候选仓库分析。
4. [论文索引](papers/README.md)：7 篇本地论文全文，按建模与测试分类。
5. [完整目录](catalog/文件目录.md)：全部 63 份文档及版本状态。

## 分类

| 目录 | 内容 |
| --- | --- |
| [proposal/](proposal/) | 3 份开题报告、1 份选题 PPT，以及新增选题记录 |
| [papers/](papers/) | 7 篇论文 PDF 与题名、作者、页数索引 |
| [reports/literature/](reports/literature/) | 6 份文献、传播方法与基准调研笔记 |
| [reports/repository-screening/2026-10-21/](reports/repository-screening/2026-10-21/) | 较新的 16 页选库报告 |
| [presentations/](presentations/) | 桌面论文目录选存的 3 份汇报 PPT，不据此宣称最终版 |
| [archive/](archive/) | 较早的 2 页选库报告和 25 份其他 PPT 版本 |
| [catalog/](catalog/) | 文件目录、来源与哈希清单、归档说明 |

## 阅读 HTML

GitHub 文件页面显示 HTML 源码。下载或克隆仓库后，在根目录运行：

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

打开 <http://127.0.0.1:8000/reports/repository-screening/2026-10-21/restapi-uncertainty-research.html>。报告附页与仓库内论文可以直接跳转。

**运行日志、源码快照、实验原始结果、脚本和原报告 ZIP 未上传。** 报告中相应链接标为“本地证据”，指向[留存范围说明](catalog/local-evidence.html)。原有公开源码链接继续保留。正文未重写，这些导航调整记录在 [manifest.json](catalog/manifest.json) 中。

## 后续维护

- 原 PDF、PPT 和文献笔记按字节原样保存；HTML 仅在必要时调整附件导航并加归档说明。源文件没有移动或修改。
- 旧稿与不同选题方向分别保留。文件名含 final 或修改时间较新，不代表正式定稿。目录日期也不直接代表发表日期。
- 新资料补充分类、来源、版本状态与 SHA-256；维护约定写在 [AGENTS.md](AGENTS.md)，不依赖当前聊天记忆。
- 论文、引用内容及第三方材料保留原权利归属；不统一授予开源许可。仅有链接的文献没有被标为已下载全文。
- 本次验证针对归档完整性与可读性，不是论文实验复现或原业务系统验收。

```sh
python3 -m unittest discover -s tests -v
```

检查范围包括文件校验、原桌面材料覆盖、HTML 与新增目录链接、PPTX 完整性和常见密钥模式。
''')

write('AGENTS.md','''# 资料库维护约定

先读 README、proposal/选题记录.md 和 catalog/归档说明.md。

- 仓库仅归档论文、开题与选题材料、报告和 PPT。原始日志、实验结果、源码快照和历史脚本留在本地；新增上传范围需有用户授权。
- 不擅自合并两条选题思路，也不把尚未实现的模型生成流程写成已有成果。决策写入选题记录，不能依赖聊天记忆。
- 区分原文事实、研究设想、源码分析、历史运行和本轮实测；没有依据的概率、置信度、传播强度保持未知。
- 原论文、PPT、笔记不可静默重写。新增版本说明变化；旧版进 archive/。HTML 导航变更须在 manifest.json 记录源哈希、目标哈希和链接修改。
- 补充或移动资料时更新 catalog/manifest.json 和 catalog/文件目录.md。新增目录、说明和维护测试不列入原文资料清单。
- 验证相对路径和锚点；本地留存的证据明确标注，不伪装成可访问附件。
- 运行 `python3 -m unittest discover -s tests -v`，不运行历史研究服务或外部模型来冒充资料归档测试。
- 推送目标固定为 whytomato/uncertainty-research；确认账号与 remote，避免使用其他账号的 SSH 身份。
''')

write('catalog/归档说明.md','''# 归档说明

本轮上传 63 份文档：7 篇论文、3 份开题 HTML、1 份选题 PPT、6 份文献笔记、18 页选库报告，以及 28 份汇报 PPT（3 份桌面选存，25 份历史版本）。新增的索引、选题对照与归档测试不计入此数量。

## 来源

- `Desktop/论文`：9 份原有文件全部纳入，重复 HTML 与其他来源合并。
- `Documents/Codex/2026-09-09/diao/outputs`：文献笔记和各版 PPT；其中两份 PPT 与桌面文件相同，合并来源。
- `Documents/Codex/2026-09-09/diao/work/se-research`：5 份可正常读取的论文全文。
- `Documents/Codex/2026-09-24/wo/outputs`：开题和补充报告。
- `Documents/Codex/2026-10-08/restapi-ai-agent/outputs`：早期选库报告。
- `Documents/Codex/2026-10-20/z/outputs`：较新的完整 16 页选库报告。

清单 `sources` 为相对于原用户目录的来源，不是新机器的运行路径。

## 原样文件与导航修改

PDF、PPTX、Markdown 笔记按原字节保存。需要补充附件说明的 HTML 正文保留，只调整本地附件链接，并加可见的归档提示；`source_sha256` 对应原件，`sha256` 对应归档件，`changes` 逐条列出链接修改。目录与报告附页可以离线阅读，未上传的证据明确标注“本地证据”。

运行日志、源码快照、原始实验数据、脚本、JSON 实验索引和 ZIP 不纳入远端。它们在原目录和本次本地完整归档中保留，见 [本地证据范围](local-evidence.html)。本次没有删改原研究文件。

## 取舍与版本

`se-research/re2012.pdf` 读取时报错 `Stream has ended unexpectedly`，使用已核实可读取的 10 页 `re2012-complete.pdf`；原损坏文件仍留在原位置。7 篇归档论文共 159 页，已逐页解析。

未纳入无关项目、完整仓库克隆、缓存、临时渲染、构造演示代码和编辑过程备份。仅有网页链接的文献保留原有链接与笔记，没有宣称已取得全文。

`desktop-selection` 表示用户在桌面选存，不表示正式定稿。`historical-version-not-certified-final` 表示历史版本；标题含 final 也没有自动提升为主版本。历史目录 `source-2026-09-09` 表示来源任务目录日期。

本轮没有重新核验所有论文发表状态，也没有重跑原报告业务实验。现有材料同时包含 Agent 信息传播和自动生成不确定性模型两条思路，已在选题记录中分别说明，未代用户认定最终获批题目。
''')

write('catalog/manifest.json',json.dumps({'schema_version':1,'archived_on':'2026-10-23',
    'scope':'Documents only; no runtime logs, source snapshots, experiment payloads or original bundles.',
    'files':manifest},ensure_ascii=False,indent=2)+'\n')
groups={}
for row in manifest:groups.setdefault(row['category'],[]).append(row)
lines=['# 文件目录','','共 63 份原有文档。新增目录和维护测试不计入。来源、哈希和 HTML 导航调整见 [manifest.json](manifest.json)。','']
for category,rows in groups.items():
    lines+=['## '+category,'','| 文件 | 状态 |','| --- | --- |']
    for row in rows:lines.append('| ['+row['path']+']('+quote('../'+row['path'],safe='/.-')+') | '+row['status']+' |')
    lines.append('')
write('catalog/文件目录.md','\n'.join(lines)+'\n')

test=(FULL/'tests/test_archive.py').read_text()
test=test.replace("self.assertEqual(row['transformation'], 'none')", "self.assertIn(row['transformation'], ('none', 'archive-html-navigation'))")
test=test.replace("'catalog/文件目录.md', 'catalog/归档说明.md']", "'catalog/文件目录.md', 'catalog/归档说明.md']")
test=test.replace("self.assertGreater(count, 300)","self.assertGreater(count, 300)\n        evidence = ROOT / 'catalog/local-evidence.html'\n        for target in HTML(evidence.read_text(encoding='utf-8')).links:\n            self.check_link(evidence, target)")
write('tests/test_archive.py',test)
print(json.dumps({'documents':len(manifest),'bytes':sum(r['bytes'] for r in manifest),
    'html_adjusted':sum('changes' in r for r in manifest),'local_only_targets':len(unique)},ensure_ascii=False))
