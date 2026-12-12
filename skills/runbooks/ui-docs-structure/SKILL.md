---
name: ui-docs-structure
description: "UI 文档结构：新建或调整 `docs/ai/product/ui/`、版本 `product/ui/` 与 UI 需求文档，确认页面、组件、设计系统文档的文件形式与落点"
---

<!-- 由 scripts/generate_runbook_skills.py 根据 runbooks/docs/structure/ui-docs-structure.md 生成，不要手改。 -->

当任务符合本技能描述时，按本文件相对路径 `../../../runbooks/docs/structure/ui-docs-structure.md` 执行。

1. 先读完该 runbook，再按「前置读取」补齐上游。
2. 只处理本次请求；范围、判定与产物以该 runbook 为准。
3. 按「步骤」执行，按「验证」判定；验证未通过不得声称完成。

插件内脚本以 `bin/` 下的 `yongchun-*` 裸命令提供，Claude Code 启用插件时已在 Bash 的 PATH；Codex 端用插件安装目录（`~/.codex/plugins/cache` 下）的对应脚本。Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，不要把它写进命令。
