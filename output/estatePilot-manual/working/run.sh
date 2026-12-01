#!/bin/bash
# 两遍编译：第一遍拿分页，第二遍把页码写进目录
set -e
PY="C:/Users/41810/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CONV_PY="C:/Users/41810/.venv-html-to-docx/Scripts/python.exe"
CONV_DIR="C:/Users/41810/.workbuddy/plugins/cache/workbuddy-builtin/tencent-docx/5.5.6-wb.38337834.g5f969292.h4918b5ced607/skills/html-to-docx/scripts"
ROOT="E:/vscode/zhouji/webHome/output/estatePilot-manual"
HTML="$ROOT/stage2/formatted-物管通操作手册.html"
DOCX="$ROOT/stage3/物管通EstatePilot用户操作手册.docx"

build() {
  cd "$ROOT/working"
  "$PY" build_html.py --embed -o "$HTML"
}

convert() {
  cd "$CONV_DIR"
  "$CONV_PY" -m html_to_docx convert "$HTML" -o "$DOCX" 2>&1 | "$PY" -c "
import sys,json
s=sys.stdin.read()
try:
    d=json.loads(s)
    print('convert success=', d.get('success'), 'warnings=', d.get('warnings'))
except Exception:
    print('RAW', s[:300])
"
}

echo '--- pass 1 ---'
build
convert
