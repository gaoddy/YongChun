---
name: requirements
description: "服务架构方案通用要求：与 architecture/ 下任一场景分册配合使用，规定三种服务架构方案的输入、方案要求、输出与选择"
---

<!-- 由 scripts/generate_runbook_skills.py 根据 runbooks/engineering/server/architecture/requirements.md 生成，不要手改。 -->

当任务符合本技能描述时，按本文件相对路径 `../../../runbooks/engineering/server/architecture/requirements.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录（`~/.codex/plugins/cache` 下）的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
