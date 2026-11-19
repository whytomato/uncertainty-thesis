#!/bin/zsh
cd /Users/whytomato/Documents/Codex/2026-10-28/zai
/Users/whytomato/Documents/Codex/2026-10-28/zai/work/services-behavior-2026-11-04/venv/bin/python /Users/whytomato/Documents/Codex/2026-10-28/zai/outputs/services-behavior-2026-11-04/tools/lab.py status
result=$?
printf "\n退出码：%s。按回车关闭。\n" "$result"
read -r answer
exit "$result"
