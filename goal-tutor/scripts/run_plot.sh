#!/usr/bin/env bash
# Run a plotting script with a Python that has matplotlib.
# Uses uv when it is installed; otherwise creates (once) and reuses a venv at
# ~/.cache/zero-basics-tutor/venv.
# Usage: bash run_plot.sh 脚本.py [参数...]
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "用法：bash run_plot.sh 脚本.py [参数...]" >&2
  exit 2
fi

if command -v uv >/dev/null 2>&1; then
  exec uv run --with matplotlib python "$@"
fi

venv="$HOME/.cache/zero-basics-tutor/venv"
if ! "$venv/bin/python" -c "import matplotlib" >/dev/null 2>&1; then
  echo "没有 uv，第一次使用：在 $venv 安装 matplotlib……" >&2
  python3 -m venv "$venv"
  "$venv/bin/python" -m pip install -q --disable-pip-version-check matplotlib
fi
exec "$venv/bin/python" "$@"
