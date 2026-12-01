#!/usr/bin/env bash
# bazel test 的 unittest 入口：在 runfiles 根按目录与模式发现测试。
set -euo pipefail

cd "${TEST_SRCDIR}/${TEST_WORKSPACE}"
exec python3 -m unittest discover -s "$1" -p "$2"
