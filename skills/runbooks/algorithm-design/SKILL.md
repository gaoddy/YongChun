---
name: algorithm-design
description: "算法设计：业务问题无法靠增删改查直接落地，需要先抽象成通用模型，再讨论算法实现：排程、匹配、分配、路径、排序与推荐、去重与合并、冲突检测、配额与限流等"
---

<!-- 由 scripts/generate_runbook_skills.py 根据 runbooks/engineering/algorithm-design.md 生成，不要手改。 -->

当任务符合本技能描述时，按本文件相对路径 `../../../runbooks/engineering/algorithm-design.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录（`~/.codex/plugins/cache` 下）的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
