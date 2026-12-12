---
name: runbook-agent-skill-mapping
description: "Runbook 与 Agent/Skill 映射：新增、改名或删除 runbook 后，需要同步对应的 Claude Code 与 Codex agent，以及需要 skill 承载的入口"
effort: high
---

<!-- 由 scripts/generate_runbook_agents.py 根据 runbooks/runbook-agent-skill-mapping.md 生成，不要手改。 -->

按插件根目录下的 `runbooks/runbook-agent-skill-mapping.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录下的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
