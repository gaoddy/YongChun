---
agent:
  effort: high
skill:
  enabled: true
---

# Runbook：文档回写

## 适用场景

- 代码实现后同步产品与技术文档，或需求、缺陷完成后清理记录。

## 前置读取

- [文档写作](docs-writing.md)

## 文档体系约束

- 规则入口：根 `AGENTS.md` 只放协作原则、项目阶段、项目事实与 runbook 声明，流程写在 runbook 仓库，`docs/` 只存指导性规范、记录与已发布内容；新增规则先判断归属，不在两处重复。
- 目录职责：`docs/ai/product/`、`docs/ai/technical/` 写跨版本生效的指导性规范，不记录实现状态；`docs/decisions/` 只保留跨版本仍成立的决策对未来的指引，决策详细记录写在 `.yongchun/decisions/`；`docs/requirements/` 描述跨版本的产品需求、状态与实现版本；`.yongchun/versions/<版本>/` 描述未实现的目标形态与需求变动；跨版本规则不进版本目录。
- 写作规则：按[文档规则](docs-writing.md)；指导性文档不标实现状态，版本与需求文档按各自状态标注，命令、路径、字段必须能在仓库核实。
- 结论落点：已定夺的事项即为确定要求，直接写入承载该内容的文件；不在 `open-questions.md`、计划或文档中另行记录结论、备选方案与决策过程。
- 回写在验证通过后、提交前完成；先实现后补文档视为任务未完成。

## 回写位置

| 改动 | 写入位置 | 同时删除 |
| --- | --- | --- |
| 产品规则、页面与交互 | `docs/ai/product/` 对应文档，不标实现状态 | `update/<需求>/product.md` 中已实现部分 |
| 需求实现完成 | `docs/requirements/<slug>.md` 状态改为「已实现」，同步需求总表；发版时回填实现版本 | `update/` 中已实现部分 |
| UI 页面、组件与设计系统 | `docs/ai/product/ui/` 对应文档，按[UI 文档结构](structure/ui-docs-structure.md) | `update/` 中已实现部分 |
| 接口契约、数据模型 | `docs/ai/technical/` 对应文档；数据结构与表按[文档结构](structure/docs-structure.md#数据结构文档)一结构一文件 | `update/<需求>/technical.md` 中已实现部分 |
| 缺陷修复 | 受影响的 `docs/ai/product/`、`docs/ai/technical/` | `bugfix/<日期>-<slug>/` |
| 分层、目录与命名 | [目录结构与命名](../engineering/directory-structure.md)、[服务端分层](../engineering/server/layering.md)、[客户端分层](../engineering/client/layering.md)、相关技术文档 | — |
| 满足记录门槛的决策、被否决的需求或方案 | `docs/decisions/` 写对未来的指引，`.yongchun/decisions/` 写详细记录，按[决策记录](../version/decision-record.md) | 版本 `open-questions.md` 中对应条目 |
| 版本完成 | `docs/ai/product/`、`docs/ai/technical/` 已纳入版本基线中已生效的规范 | 版本 `product/`、`technical/` |

## 步骤

1. 核对本次改动涉及的命令、路径、字段与接口名在仓库中真实存在，以源码为准写出待写入的准确名称。
2. 判断内容归属：跨版本生效的产品与技术规范写入 `docs/ai/product/`、`docs/ai/technical/`；满足记录门槛的决策与否决在 `docs/decisions/` 写对未来的指引、在 `.yongchun/decisions/` 写详细记录；未实现内容留在 `.yongchun/versions/<版本>/update/` 或 `bugfix/`；实现状态由需求文档与需求总表的「实现版本」记录。
3. 把实现落地的产品规则、接口契约与数据模型写入对应指导性文档，只描述当前应当遵循的规范，不写实现过程。
4. 同步更新版本 `product/`、`technical/` 基线中对应的结论。
5. 从 `update/` 删除已实现部分；需求全部实现后删除需求目录，并同步需求文档状态与需求总表。
6. 缺陷修复完成后删除对应 `bugfix/` 目录。
7. 更新相关索引与相对链接。

## 验证

- 指导性文档与当前实现一致，不含规划内容与实现状态标注。
- `update/`、`bugfix/` 只剩未完成项。
- 新增或修改的相对链接有效，索引已登记。
- 文档中的命令、路径、字段可在仓库核实。
- 回写前已用源码核对命令、路径、字段与接口名，回写后没有因名称不符再次修改同一文档。

## 相关

- [版本开发](../version/version-development.md)
