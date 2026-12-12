---
name: worktree-timing
description: "Worktree 创建时机：任务开始前判断是否需要创建 worktree，或不确定任务是否会产生文件修改"
---

<!-- 由 scripts/generate_runbook_skills.py 根据 runbooks/implementation/worktree-timing.md 生成，不要手改。 -->

当任务符合本技能描述时，按本文件相对路径 `../../../runbooks/implementation/worktree-timing.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件根目录在 Claude Code 为 `${CLAUDE_PLUGIN_ROOT}`，在 Codex 为插件安装目录；在本仓库内执行时为仓库根目录。
