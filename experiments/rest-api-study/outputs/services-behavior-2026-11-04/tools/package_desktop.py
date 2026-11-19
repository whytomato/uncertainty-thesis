"""Copy the evidence report to the user's requested Desktop folder; keep runtime in place."""
from pathlib import Path
import hashlib
import json
import shlex
import shutil

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
DEST = Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-04-十系统实测')


def main():
    # An indexed model set avoids presenting superseded attempts as current models.
    shutil.copytree(OUT, DEST, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('models', '__pycache__', '*.pyc', '.DS_Store'))
    index = json.loads((OUT / 'models/index.json').read_text())
    (DEST / 'models').mkdir(exist_ok=True)
    shutil.copy2(OUT / 'models/index.json', DEST / 'models/index.json')
    for row in index:
        if 'model' in row:
            folder = Path(row['model']).parent
            shutil.copytree(OUT / folder, DEST / folder, dirs_exist_ok=True)
    sources = DEST / '本机源码入口'
    sources.mkdir(exist_ok=True)
    for row in json.loads((OUT / 'patches/index.json').read_text()):
        target, link = Path(row['source_path']), sources / row['system']
        if not target.is_dir():
            raise RuntimeError('Source checkout missing: ' + str(target))
        if not link.exists():
            link.symlink_to(target, target_is_directory=True)
        elif link.resolve() != target.resolve():
            raise RuntimeError('Refusing to replace existing source link: ' + str(link))
    py = ROOT / 'work/services-behavior-2026-11-04/venv/bin/python'
    for action, name in [('status', '查看运行状态.command'), ('start', '启动十套系统.command')]:
        command = ' '.join(shlex.quote(str(x)) for x in [py, OUT / 'tools/lab.py', action])
        path = DEST / name
        path.write_text('#!/bin/zsh\ncd ' + shlex.quote(str(ROOT)) + '\n' + command +
                        '\nresult=$?\nprintf "\\n退出码：%s。按回车关闭。\\n" "$result"\nread -r answer\nexit "$result"\n')
        path.chmod(0o755)
    (DEST / '先看这里.txt').write_text(
        '双击 report.html 查看完整报告；原版业务页面入口在报告顶部。\n'
        'RUNBOOK.txt 是操作、恢复和实测说明。查看运行状态.command 不创建订单；启动十套系统.command 复用本机已有构建。\n'
        '本机源码入口是指向实际仓库的符号链接，编辑会改动工作区源码。\n'
        '数据库、虚拟机、模型与运行依赖仍在原工作区，未重复复制到桌面。请勿删除原工作区。\n'
        '十套都有核心实测记录，不代表全部功能通过：Foundry 缺配置，图片生成和两项模型输出场景仍未通过。\n'
        'models/index.json 是当前 39 个已校验模型和 2 个拒绝场景的唯一索引。\n'
    )
    files = []
    for path in sorted(DEST.rglob('*')):
        if path.is_file() and not path.is_symlink() and path.name != '交付文件校验.json':
            files.append({'file': str(path.relative_to(DEST)),
                          'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    (DEST / '交付文件校验.json').write_text(json.dumps(files, ensure_ascii=False, indent=2))
    assert hashlib.sha256((DEST / 'report.html').read_bytes()).digest() == hashlib.sha256((OUT / 'report.html').read_bytes()).digest()
    print('Desktop package:', DEST)
    print('Regular files hashed:', len(files), '; source checkout links: 10')


if __name__ == '__main__':
    main()
