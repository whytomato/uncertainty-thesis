#!/bin/zsh
set -e
cd -- "${0:A:h}"
original='/Users/whytomato/Documents/Codex/2026-10-28/zai'
export LIMA_HOME="$original/work/lima"
"$original/work/runtime/lima/bin/limactl" start travel-atlas
(cd "$original" && python3 outputs/start_travel_atlas.py)
python3 browser_demo.py all
printf '\n演示服务会继续运行。浏览器地址：\nPetclinic http://127.0.0.1:41080\nTravel http://127.0.0.1:41580\n按回车关闭这个窗口（服务不会关闭）。\n'
read -r
