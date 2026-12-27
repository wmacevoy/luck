#!/usr/bin/env bash
# Build the PDFs in the pixi environment (Linux/macOS); they land in pdfs/.
#   ./build.sh                  # the book, wild and beginner (make all)
#   ./build.sh main slides      # targets: main, wild, beginner, slides, snart, figures
# ./build-docker.sh runs the same environment inside Docker (same arguments).
set -euo pipefail

cd "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v pixi >/dev/null 2>&1; then
  if [ -x "$HOME/.pixi/bin/pixi" ]; then
    PATH="$HOME/.pixi/bin:$PATH"
  else
    echo "pixi not found; install it from https://pixi.sh" >&2
    exit 1
  fi
fi

exec pixi run build "$@"
