#!/usr/bin/env bash
# Build the PDFs inside Docker, using the same pixi environment as ./build.sh
# (see .devcontainer/Dockerfile). Same arguments as ./build.sh.
#   ./build-docker.sh               # the book and wild
#   ./build-docker.sh main          # one target
#   ./build-docker.sh test          # python + R tests
set -euo pipefail

IMAGE=luck-pixi

cd "$(dirname -- "${BASH_SOURCE[0]}")"

docker build -q -t "$IMAGE" -f .devcontainer/Dockerfile . >/dev/null

# Keep tectonic's package cache between runs, and write output as the caller.
cache="${XDG_CACHE_HOME:-$HOME/.cache}/luck-docker-tectonic"
mkdir -p "$cache"

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/tmp \
  -v "$cache:/cache" \
  -v "$(pwd):/workspace" \
  "$IMAGE" make "${@:-all}"
