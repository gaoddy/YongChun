---
agent:
  effort: low
skill:
  enabled: true
---

# Runbook：Bazel 构建入口

## 适用场景

- 需要构建、测试、静态检查、生成或启动本地环境时，统一通过仓库的 Bazel 目标执行，不手写等效命令。

## 规则

### 工作区

- 构建入口只由 Bazel 承载：仓库根存在 `MODULE.bazel`、`BUILD.bazel` 与 `.bazelversion`；不使用 `make`、npm scripts 或脚本目录充当构建入口。
- 依赖经 bzlmod 在 `MODULE.bazel` 声明，不依赖开发者机器全局安装的库或工具版本；`bazel build` 与 `bazel test` 在干净环境可重复执行。
- Bazel 版本由 `.bazelversion` 固定，bazelisk 按该文件选择版本；升级版本单独提交，并同步本 runbook。
- target 名保持稳定，CI 与本地执行同一套 target，不设「CI 专用脚本」。

### 目标

- 构建、测试、静态检查、生成、迁移与本地启动各至少有一个 target；缺哪个先补到 `BUILD.bazel` 再使用。
- target 必须可重复执行，不依赖个人本地状态；需要依赖时由 target 自行拉起并等待就绪。
- 依赖外部服务（数据库、缓存、消息队列、端口）的 target 必须前置检查：缺失时以非零状态失败，输出缺失项名称与启动方式，不回退到其他实例、端口或静默跳过。
- 失败时输出末尾错误并以非零状态退出，不吞掉退出码，不跳过失败 target；验证不使用 `--keep_going`。
- 用 shell 包装执行外部工具时，target 必须显式声明所需环境（如 `env_inherit`），不依赖未声明的宿主变量；使用的工具链版本写入本 runbook 或项目事实。
- 输出与退出码按[终端命令执行](terminal-execution.md#输出)执行。
- 客户端构建：Flutter 与小程序等不由 Bazel 原生支持，仍由 target 内部调用 `flutter build`、小程序 CLI 等原生工具；入口统一，不要求 hermetic，target 必须透传原生工具的退出码、输出与产物路径。

### 与交付配置的边界

- `git`、worktree 创建与清理、合并队列、部署与上传属于环境编排，不走 Bazel；交付配置中的命令按[Worktree 合并队列交付](../delivery/worktree-delivery.md)定义。

## 常用目标

| 命令 | 用途 |
| --- | --- |
| `bazel build //<构建目标>` | 构建产物，产物位于 `bazel-bin/` |
| `bazel test //<测试目标>` | 本次改动涉及的测试 |
| `bazel run //<检查目标>` | 静态检查、格式与类型检查 |
| `bazel run //<生成目标>` | 契约或协议生成物 |
| `bazel run //<迁移目标>` | 数据库迁移入口 |
| `bazel run //<运行目标>` | 本地服务与依赖启动 |

- target 命名与项目其他约定一致（如 `//server:build`、`//server:test`、`//:lint`、`//:generate`、`//:migrate`、`//:dev`）；新增 target 必须在本表登记。
- target 清单用 `bazel query //...` 查看，不另设帮助脚本。

## 步骤

1. 确认任务对应的 target 与预期产物。
2. 在仓库根执行 `bazel <build|test|run> <target>`，记录输出与退出状态。
3. 失败时先读错误与末尾日志，按[问题排查](../problems/troubleshooting.md)定位根因后再重试。
4. 新增或调整 target 时，同步更新 `BUILD.bazel`、`MODULE.bazel` 与本 runbook。
5. 交付前执行本任务涉及的验证 target，确认全部通过。

## 验证

- target 退出状态为 0，产物路径与文档一致，位于 `bazel-bin/` 下。
- 依赖缺失时 target 以非零状态失败，输出写明缺什么、如何启动，不回退到其他实例或端口。
- 新增 target 已在 `BUILD.bazel` 与本 runbook 登记，`bazel query //...` 可查到。
- CI 与本地执行的 target 一致，无未登记的手写命令，仓库不存在 `make` 构建入口。
- 客户端构建 target 透传原生工具的退出码、输出与产物路径。

## 相关

- [任务执行与交付](change-delivery.md)
- [补充测试与验证](testing.md)
