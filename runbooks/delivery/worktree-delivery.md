---
agent:
  effort: high
---

# Runbook：Worktree 合并队列交付

## 适用场景

- 项目用隔离 worktree 开发，并通过共享合并队列把任务分支合入基线分支。
- 项目已按本文件约定配置交付命令与配置文件。
- 本仓库自身不适用：只有 `develop` 与 `main`，没有队列、部署与上传。

## 前置读取

- [任务执行与交付](../implementation/change-delivery.md)
- [Worktree 与分支](../implementation/worktree.md)

## 规则

### 配置

- 配置文件放在项目根：优先 `.yongchun/worktree-merge-queue.toml`，同时识别 `.codex/worktree-merge-queue-delivery.toml`；`--config` 显式指定时以参数为准。
- 配置缺失时停止，先创建配置或改为手工交付，不凭默认值执行。
- 配置不提供任务分支前缀；前缀按 [Worktree 与分支](../implementation/worktree.md) 的白名单校验，配置中出现的 `project.branch_prefix` 被忽略。
- 接入时从[配置模板](../../templates/worktree-merge-queue.toml)复制，替换全部 `<...>` 并删除未启用段；模板本身不参与运行。

| 字段 | 作用 |
| --- | --- |
| `project.name` | 配置标识 |
| `project.base_branch` | 合并目标分支，如 `develop` |
| `worktree.create` / `clean` / `list` / `verify` | 任务 worktree 的创建、清理、列出与校验命令 |
| `queue.enabled` | 是否启用合并队列 |
| `queue.status` / `enqueue` / `claim` / `require_active` | 队列状态、入队、认领与占用校验 |
| `queue.advance` / `require_stage` / `drop` | 阶段推进、阶段校验与出队 |
| `queue.stages` | 只覆盖验证与本地集成的阶段名 |
| `queue.release_after_merge` | 记录本地合并完成并释放占位；`run` 必填，缺少时拒绝执行；接受 `{branch}`、`{base_branch}`、`{commit}`、`{manifest}` |
| `post_merge.enqueue` | 接收 `{manifest}` 的独立交付入口，必须幂等；存在推送、部署、上传或检查命令时必填 |
| `delivery.merge_base` / `push_commit` | 基线分支合并与按 commit 推送 |
| `repos[].name` / `path` / `role` / `needs` | 仓库标识、根相对路径、角色与依赖顺序 |
| `repos[].verify` / `sdk_generate` | 任务 checkout 内的验证与生成命令 |
| `repos[].merge_base` / `push_base` | 是否合并到基线、是否推送基线分支 |
| `repos[].deploy` / `upload` / `post_delivery_checks` | 只由独立 worker 在基线合并 commit 上执行的交付命令 |
| `execution.parallel_repos` | 是否在同一依赖组内并行执行同步、验证与生成；缺省 `false` |
| `execution.max_parallel` | 并行仓库上限，`0` 或省略表示只受组内仓库数限制 |

- 命令模板占位符：`{branch}`、`{base_branch}`、`{stage}`、`{repo_path}`、`{commit}`、`{manifest}`；`{manifest}` 由 helper 按 shell 参数引用，模板中不再加引号。
- `worktree.create` 指向 `skills/worktree/worktree-guard/scripts/worktree_create.sh`，模板写成 `worktree_create.sh {branch} {base_branch}`；创建期校验（基线、前缀、忽略规则、目标冲突）由脚本完成。
- `worktree.verify` 只补充脚本不覆盖的检查，例如 worktree 路径位于 `<repo>/.worktrees/` 下、分支未被他处占用；不得用 `git worktree add` 替代 `worktree.create`。

### 队列

- 交付顺序固定为「先合并基线、后部署基线」：本地合并完成并释放占位后，才允许独立 worker 推送、部署或上传合并 commit；任务分支与任务 worktree 不执行部署。
- 入队即开始合并：任务完成后不提前入队占位，确定要合并时才入队并执行 `run`。
- 需要提前验证时不进入队列：执行 `prepare` 完成同步、验证与生成，不调用任何队列命令、不占用占位。
- `prepare` 的快照记录配置摘要、仓库集合与各仓库的基线、任务 HEAD；`run` 在入队前校验快照，只有在全部 HEAD 未变且工作区干净时才跳过同步与验证，否则重新同步并验证。快照不能替代 `baseline-check`，合并前仍按本节规则校验。
- 中断后恢复执行 `run --resume`：按状态文件跳过已完成步骤，不重复同步与验证；状态与当前配置或步骤不一致时拒绝恢复并要求完整重跑。并行批次失败时整批重跑。
- 队列按入队顺序先进先出，同一时刻只有一个占位；入队顺序就是开始合并的顺序。
- `enqueue` 对已入队分支是空操作，`run` 开始时调用它，因此直接执行 `run` 也等同于开始合并。
- 已入队但放弃合并的任务执行 `drop` 出队，不长期占用占位。
- 未认领不得合并基线、推送、部署或上传；认领失败即停止。
- 占位只覆盖基线同步、验证、子仓与根仓本地合并、交接记录、清理与释放。
- 释放后立即允许下一项认领，不等待推送、部署、上传或回读。
- 队首合并完成并释放占位后，由队首会话立即通知队列下一项开始合并；通知不等待推送、部署、上传或回读。
- 已完成任务并入队的会话不进入等待模式：通知后继项后结束本轮，收到通知再执行 `run`，等待期间不轮询或循环查询队列状态。
- 已在队列中的任务被中断时，保留占位并记录最后完成的步骤，恢复后从记录的步骤继续，不重跑完整 `run`。

### 基线同步与验证

- 认领后先同步根仓，再按配置顺序同步子仓；已包含基线顶端的干净分支不重复 rebase。
- 同步只使用本地基线分支，不隐式 `fetch` 或 `pull`；需要远端协同时按项目的队列规程单独处理。
- 同步产生冲突时停止，不自动 stash、跳过提交或强制合并。
- 每个改动仓库先跑定向验证，再跑全量验证；任一失败立即停止，不提交、不合并、不推送该仓库。
- 同一依赖组的仓库互不共享工作区：开启 `execution.parallel_repos` 时，组内同步并发执行，随后组内验证与 `sdk_generate` 并发执行；同一仓库内仍按「同步 → 定向验证 → 全量验证 → 生成」顺序。
- 开启并行前确认同组仓库不依赖彼此的生成产物或验证副作用；存在依赖时用 `needs` 表达，使其落入不同组。
- 队列推进、`baseline-check`、合并、推送、部署与上传保持串行，按仓库顺序执行；并行阶段任一仓库失败时，本组不推进队列、不合并任何仓库。
- 并行度受 `execution.max_parallel` 限制；同机多个任务同时交付时，任务数乘以单任务并行度应在机器 CPU 与内存预算内。
- 每次合并前校验记录的基线与任务 commit 未变、分支正确、工作区干净；不一致即停止并检查队列归属。

### 合并顺序

- 子仓按配置顺序与 `needs` 依赖先合并，根仓最后合并。
- 根仓任务分支在所有子仓合并完成后提交，使子模块指针指向最终集成结果。
- `merge_base` 使用快进合并；基线或任务分支被队列外的写入推进时停止，不回退、不覆盖。

### 交接与独立交付

- 部署对象是 `base_branch` 上的合并 commit：`repos[].deploy`、`upload` 与 `post_delivery_checks` 每条都必须含 `{commit}`，不得指向任务分支或任务 worktree。
- 根仓合并后，helper 把 manifest 写入共享 Git 目录的 `delivery-jobs/<id>.json`，记录每个仓库的来源路径、合并 commit 与已渲染的交付命令。
- manifest 状态从 `awaiting-release` 开始，队列释放成功后变为 `ready`；worker 不消费未释放的任务。
- 清理任务 worktree 与任务分支、释放占位、提交 handoff 都从基线 checkout 执行，不依赖已删除的任务目录。
- `worktree.clean` 必须同时移除任务 worktree 并删除任务分支；只移除 worktree 而保留分支视为清理未完成，不释放队列占位。
- 独立 worker 按 `{commit}` 取独立 checkout 或产物执行命令，不复用会移动的基线工作区。
- 推送使用记录的确切 SHA，不加 force；远端已有更新的后代时先确认祖先关系。
- 同一环境的部署串行执行或做代数校验，旧任务不得覆盖新结果；重试只复用同一 manifest，不重新合并。

### 失败处理

- 失败即停止的环节：worktree 创建或校验、入队与认领、验证、提交、基线合并、任务清理、handoff 记录与队列释放。
- 停止时报告失败命令、已合并或已推送的仓库、队列项是否仍占用，不清理未完成合并的任务。
- 清理失败时先完成清理再释放，不重复合并、不强制删除。
- 推送、部署、上传失败属于独立 worker，不阻塞也不重新占用已释放的队列。

## 性能与缓存

- 共享构建缓存指向任务 worktree 之外：Bazel `--output_user_root` 与 remote cache、`CARGO_TARGET_DIR`、`GOCACHE`、Gradle/Maven 本地仓库、pnpm store 等；否则每个新 worktree 都要重跑全量构建。
- 构建产物不留在任务 worktree 内：`worktree.clean` 直接删除目录，产物越多清理越慢，而清理在队列占位期间执行。
- 队列占位内只保留「合入前必须通过」的检查：慢速端到端、冒烟与部署后检查放进 `post_delivery_checks`，由独立 worker 执行。
- 验证命令内部可自行并行（如测试框架的并发参数），但要计入 `execution.max_parallel` 之外的同机资源争用。
- 每步执行后打印耗时；调整验证命令前先按耗时定位慢步骤，不凭猜测优化。

## 日志

- `run` 把队列时间写入 `<项目>/.yongchun/logs/worktree.log`，与 worktree 脚本共用文件、忽略规则与最佳努力写入。
- `merge-enqueue`：入队成功，含 `branch`、`base_branch`、`repos`。
- `merge-start`：认领成功（开始合并），含 `wait_ms`（入队到认领）。
- `merge-finish`：释放成功（合并完成），含 `wait_ms`、`merge_ms`（认领到释放）、`total_ms` 与合并 commit。
- `--resume` 跳过入队与认领时沿用状态中的时间，完成事件仍计算耗时。
- 目标路径未被 Git 忽略、日志不可写或 `python3` 不可用时静默跳过，不影响合并。

## 步骤

1. 读取配置，确认 `base_branch`、仓库顺序、队列命令与 `execution` 设置。
2. 复用或创建任务 worktree，运行 `worktree.verify`。
3. 任务完成后保留任务 worktree 与任务分支，不提前入队；需要提前验证时执行 `prepare`，它不占位、不合并。
4. 确认要合并时执行 `run`，由它完成入队、认领与基线同步，并优先复用有效快照；需要先确认队列顺序时，可提前单独执行 `enqueue` 并读取队列状态。
5. 按依赖组顺序执行验证与合并：组内验证全部通过后再合并该组仓库，先子仓、最后根仓；开启并行时同组验证并发执行，队列与合并仍串行。
6. 记录合并 commit 与交付命令到 manifest，清理任务 worktree 并删除任务分支。
7. 从基线 checkout 释放队列占位，再提交 handoff。
8. 中断后执行 `run --resume` 从已完成步骤继续；不要在未读取状态的情况下从头重跑。
9. 由独立 worker 在已合入 `base_branch` 的记录 commit 上执行推送、部署与上传，并回报各自结果。

辅助脚本（插件内路径）：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/delivery/delivery-merge-queue/scripts/delivery_helper.py" plan \
  --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/delivery/delivery-merge-queue/scripts/delivery_helper.py" prepare \
  --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/delivery/delivery-merge-queue/scripts/delivery_helper.py" run \
  --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径>
```

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/delivery/delivery-merge-queue/scripts/delivery_helper.py" run \
  --config <配置文件> --branch <任务分支> --root <任务 worktree 绝对路径> --resume
```

- 先跑 `plan`，确认输出的根目录、队列步骤与基线同步 checkout 指向正确位置。
- `prepare` 只做同步、验证与生成并写快照；`run` 复用有效快照，快照失效时自动重新同步与验证。
- `--resume` 只在上一轮 `run` 中断后使用，状态文件位于 Git 公共目录的 `delivery-runs/`；成功结束后自动删除。
- 省略 `--repos` 时按分支差异、工作区状态与未跟踪文件自动检测仓库；`--repos`、`--no-auto-detect`、`--detected-only`、`--json` 用于覆盖或诊断。

## 验证

- 配置字段齐全，`queue.release_after_merge` 与 `post_merge.enqueue` 存在且不接受部署完成作为前提。
- 任务 worktree 由 `worktree.create` 创建于 `<repo>/.worktrees/` 下，未出现直接的 `git worktree add`。
- 队列按 FIFO 串行，任一时刻只有一个占位；释放后下一项可立即认领。
- 释放后下一项由队首会话通知开始合并，队列中的会话没有轮询等待或空转。
- 入队只发生在开始合并时：任务完成到开始合并之间，任务分支不占用队列占位；`prepare` 全程不执行队列命令。
- `prepare` 快照在基线与任务 HEAD 变化、配置变化或工作区不干净时不被复用，`run` 会重新同步与验证。
- 并行阶段任一仓库失败时，本组没有仓库被合并或推进队列；批次记录不完整时整批重跑。
- `run --resume` 跳过的步骤不再执行，状态与配置或步骤不一致时明确拒绝恢复；状态文件在成功结束后删除。
- 成功合并时 `.yongchun/logs/worktree.log` 依次出现 `merge-enqueue`、`merge-start`、`merge-finish`，耗时为非负数，`merge-finish` 含合并 commit。
- 验证在认领与基线同步之后执行，或由 `prepare` 提前完成并在合并前经 `baseline-check` 校验；失败即停，未验证的仓库没有合并或推送。
- 子仓先于根仓合并，根仓提交包含最终子模块指针。
- manifest 记录精确 commit，worker 使用独立 checkout，推送无 force。
- 推送、部署与上传都使用基线合并 commit，任务 worktree 内没有部署步骤。
- 任务 worktree 与任务分支均已清理，队列已释放，worker 结果与合并结果分别报告。
- 异常路径报告失败命令、已合并范围与队列状态。

## 相关

- [服务端发布](server-deploy.md)
- [客户端发布](client-release.md)
- [任务计划](../version/plan.md)
