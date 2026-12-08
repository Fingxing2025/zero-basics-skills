#!/usr/bin/env bash
# 按 VS Code Markdown 预览的方式检查讲解或学习文档的渲染问题。
# 第一次运行时在 ~/.cache/zero-basics-tutor/node 装 markdown-it 和 @vscode/markdown-it-katex（需要 node 和 npm）。
# 用法：bash check_render.sh 文档1.md 文档2.md ...
# 全部通过时退出码为 0；有问题时逐条打印“文件:行  问题  内容”，退出码为 1。
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "用法：bash check_render.sh 文档1.md 文档2.md ..." >&2
  exit 2
fi
if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  echo "没有 node / npm，无法做渲染检查。" >&2
  exit 3
fi

dir="$HOME/.cache/zero-basics-tutor/node"
if [ ! -d "$dir/node_modules/@vscode/markdown-it-katex" ] || [ ! -d "$dir/node_modules/markdown-it" ]; then
  echo "第一次使用：在 $dir 安装 markdown-it 和 @vscode/markdown-it-katex……" >&2
  mkdir -p "$dir"
  npm install --prefix "$dir" --silent --no-audit --no-fund markdown-it@14.1.0 @vscode/markdown-it-katex@1.1.2 >&2
fi

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NODE_PATH="$dir/node_modules" exec node "$here/check_render.cjs" "$@"
