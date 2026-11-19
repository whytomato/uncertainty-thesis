#!/bin/zsh
cd -- "${0:A:h}"
python3 outputs/weekly-2026-11-03/run_local_test.py petclinic-baseline
result=$?
printf '\n测试已结束，退出码：%s。按回车关闭窗口。\n' "$result"
read -r
exit "$result"
