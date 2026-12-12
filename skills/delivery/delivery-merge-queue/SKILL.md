---
name: delivery-merge-queue
description: Use when a project delivers work through queue-gated base-branch merges and a project-local delivery config describing verify, merge, push, deploy, or upload steps.
---

# Delivery Merge Queue

## 何时使用

请求涉及通过合并队列把任务分支合入 `develop` 一类基线分支、验证后自动完成本地合并与交付交接，或跨仓库与子模块协同合并时使用。任务 worktree 的创建、复用与清理由 `worktree-guard` 负责，本技能不重复实现。只做本地临时修改、不合并不交付的任务不使用。

## 执行

按插件根目录的 `runbooks/delivery/worktree-delivery.md` 执行，路径相对本文件为 `../../../runbooks/delivery/worktree-delivery.md`。插件内命令由插件 `bin/` 提供并已加入 Bash 的 PATH；Bash 工具的子进程没有 `CLAUDE_PLUGIN_ROOT`，按该 runbook 的[插件命令](../../../runbooks/implementation/worktree.md#插件命令)执行。

runbook 规定配置字段、队列阶段、基线同步、验证矩阵、合并顺序、交接与失败处理；不要执行本文件之外的默认流程。

## 辅助命令

`yongchun-delivery` 是 `scripts/delivery_helper.py` 的 bin 入口；Codex 端用插件安装目录下的脚本：

```bash
yongchun-delivery plan --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
yongchun-delivery prepare --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
yongchun-delivery run --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
yongchun-delivery run --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径> --resume
```

- 先执行 `plan`，确认根目录、队列步骤与基线同步 checkout 指向正确位置，再执行 `run`。
- `prepare` 不占队列、不合并，只做同步、验证与生成并写快照；`run` 在快照有效时跳过这些步骤，失效时重新执行。
- `--resume` 从上一轮中断的步骤继续；状态与配置或步骤不一致时会拒绝恢复。
- `run` 把 `merge-enqueue`、`merge-start`、`merge-finish` 写入 `.yongchun/logs/worktree.log`，记录入队、开始合并与完成的时间及耗时。
- `--root` 始终传任务 worktree 的绝对路径。
- 省略 `--repos` 时按分支差异、工作区状态与未跟踪文件自动检测仓库；`--repos`、`--no-auto-detect`、`--detected-only`、`--json` 用于覆盖或诊断。

## 输出

报告使用的配置、涉及的仓库、到达的队列阶段、本地合并的分支与 commit、清理与释放结果、manifest 路径与独立 worker 的状态。推送、部署与上传只在观察到结果时报告。
