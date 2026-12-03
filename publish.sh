#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

python3 build.py
git add -A

if git diff --cached --quiet; then
  echo "没有检测到新的内容改动。"
  exit 0
fi

MSG="${1:-chore: update site content}"
git commit -m "$MSG"
git push
echo "已推送到 GitHub！约 20–30 秒后自动同步至 https://xiaoxi101.github.io/"
