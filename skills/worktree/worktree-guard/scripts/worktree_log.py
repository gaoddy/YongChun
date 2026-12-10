#!/usr/bin/env python3
"""追加 worktree 操作日志到 <项目>/.yongchun/logs/worktree.log。

日志为 JSON Lines，全部尽力而为：目标文件未被 Git 忽略、目录不可写或
python3 不可用时静默跳过，不改变调用脚本的输出与退出码。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_PARTS = (".yongchun", "logs", "worktree.log")
NUMERIC_FIELDS = {"duration_ms", "exit", "worktrees", "branches", "residual"}


def log_path(repo: str | Path) -> Path:
    return Path(repo).expanduser().resolve().joinpath(*LOG_PARTS)


def _ignored(repo: Path, path: Path) -> bool:
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--", str(path)],
        cwd=str(repo),
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def append(repo: str | Path, event: str, **fields) -> None:
    try:
        repo_path = Path(repo).expanduser().resolve()
        path = log_path(repo_path)
        if not _ignored(repo_path, path):
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "event": event,
            "pid": os.getpid(),
        }
        record.update(fields)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    except Exception:
        return


def parse_fields(items: list[str]) -> dict[str, str | int]:
    fields: dict[str, str | int] = {}
    for item in items:
        key, separator, value = item.partition("=")
        if separator and key:
            fields[key] = int(value) if key in NUMERIC_FIELDS and value.isdigit() else value
    return fields


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="追加 worktree 操作日志")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--event", required=True)
    parser.add_argument("--field", action="append", default=[])
    args = parser.parse_args(argv)
    append(args.repo, args.event, **parse_fields(args.field))
    return 0


if __name__ == "__main__":
    sys.exit(main())
