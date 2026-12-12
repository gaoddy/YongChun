---
name: terminal-execution
description: "终端命令执行：需要在本机终端执行命令：构建、测试、静态检查、生成、迁移、检索、排查与状态查询"
effort: low
---

<!-- 由 scripts/generate_runbook_agents.py 根据 runbooks/implementation/terminal-execution.md 生成，不要手改。 -->

按插件根目录下的 `runbooks/implementation/terminal-execution.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录下的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
