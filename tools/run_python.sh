#!/usr/bin/env bash
# bazel run 的 python 入口：在源码工作区根执行指定脚本。
set -euo pipefail

root="${BUILD_WORKSPACE_DIRECTORY:-$(pwd)}"
exec python3 "$root/$1" "${@:2}"
