---
name: decision-record
description: "决策记录：需要记录一项今后不应被重新推翻的决策：架构形态、技术选型、边界划分、有意的偏离常规做法，或已否决的需求与方案"
---

<!-- 由 scripts/generate_runbook_skills.py 根据 runbooks/version/decision-record.md 生成，不要手改。 -->

当任务符合本技能描述时，按本文件相对路径 `../../../runbooks/version/decision-record.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录（`~/.codex/plugins/cache` 下）的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
