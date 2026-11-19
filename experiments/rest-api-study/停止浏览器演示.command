#!/bin/zsh
set -e
cd -- "${0:A:h}"
python3 browser_demo.py stop
original='/Users/whytomato/Documents/Codex/2026-10-28/zai'
LIMA_HOME="$original/work/lima" "$original/work/runtime/lima/bin/limactl" stop travel-atlas
printf '\n演示服务和专用虚拟机已停止。内存中的业务数据会随服务退出清空。按回车关闭。\n'
read -r
