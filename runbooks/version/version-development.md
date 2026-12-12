---
agent:
  effort: xhigh
skill:
  enabled: true
---

# Runbook：版本开发

## 适用场景

- 新版本建立、推进与收尾的整体流程。
- 版本文档形式见[版本文档结构](../docs/structure/version-docs-structure.md)；需求、缺陷、计划的具体流程见各自 runbook。

## 前置读取

- [版本文档结构](../docs/structure/version-docs-structure.md)

## 版本状态

| 状态 | 含义 | 进入条件 |
| --- | --- | --- |
| 规划中 | 版本已建立，产品与技术目标尚未全部确认 | 版本目录与必需文档已创建 |
| 开发中 | 至少一项需求进入实施 | 产品与技术方案已确认，计划已拆分 |
| 已完成 | 版本内容全部实现并回写 | `update/`、`bugfix/` 为空，基线已迁移 |

- 状态记录在版本 `README.md` 与 `.yongchun/versions/README.md`，只前移，不回退。

## 阶段流程

### 本流程小节对照

| 阶段 | 本流程中的小节 |
| --- | --- |
| 定义规格 | 产品定义、技术方案 |
| 制定计划 | 实施中的任务拆分 |
| 按规格实现 | 实施 |
| 按规格验证 | 收尾前的验证与交付 |

- 四阶段只统一叙述，不改变既有确认顺序与状态；阶段口径以[验收标准与映射](../implementation/acceptance.md)的四阶段表为准。

### 建立版本

- 按[版本文档结构](../docs/structure/version-docs-structure.md)创建目录与必需文件，写主题、目标与能力清单，状态「规划中」。
- 首个版本号默认 `0.0.1`，目录名、版本记录与首个 tag 一致；版本号在产品初始化时确定，见[产品初始化](../product/product-init.md)。
- 建立版本即创建 `open-questions.md`，没有待确认项时写明。

### 产品定义

- 版本基线按[产品定义文档](../product/product-definition.md)写入 `product/`；版本进行中的改动按[需求变动](requirement-change.md)写 `update/`。
- 新需求先登记需求总表并建立需求文档，见[产品需求文档](../product/requirements-document.md)；版本 `product/` 与 `update/product.md` 只写版本差异。
- 新增功能先按[产品需求澄清](../product/feature-requirements.md)确认产品规则，再按[可行性调研](../product/feature-feasibility.md)确认技术可行性与冲突，然后写产品基线或 `update/`。
- 产品规则确认后才进入技术方案；未确认内容只写 `open-questions.md`。
- 产品规则标「已确认」或写入版本基线前，按[产品定义文档](../product/product-definition.md#完备性审查)完成纯产品层面的完备性审查；未通过不进入技术方案。

### 技术方案

- 架构方向未确定时，先按[服务架构方案生成](../engineering/server/architecture/index.md)给出三种方案并取得用户选择。
- 按[服务端方案实现](../engineering/server/implementation.md)、[前端方案设计](../engineering/client/design.md)写 `technical/` 或 `update/`，确认后同步版本技术基线。
- 方案确认后才拆分任务。

### 实施

- 按[任务计划](plan.md)拆分任务，按[任务执行与交付](../implementation/change-delivery.md)执行。
- 实施中出现的新需求按需求变动处理，缺陷按缺陷修复处理；需求相关的待定夺写入需求文档，版本 `open-questions.md` 只保留跨需求或归属不明的事项。

### 收尾

- 实现完成后按[文档回写](../docs/docs-sync.md)更新 `docs/` 与版本基线，删除已实现内容。
- 按[版本文档结构](../docs/structure/version-docs-structure.md#版本完成)删除版本基线、保留版本记录并更新状态。
- 正式发版按[版本发布](../delivery/version-release.md)执行。

## 规则

- 确认顺序不可跳过：产品确认（含完备性审查）→ 技术确认 → 任务拆分；前一阶段未确认不进入下一步。四阶段划分见[验收标准与映射](../implementation/acceptance.md)。
- 版本内只描述本版本，不引用后续版本。
- 未实现内容只写 `.yongchun/versions/`；跨版本生效的指导性规范只写 `docs/ai/product/`、`docs/ai/technical/`，实现状态由需求文档的「实现版本」记录。
- 版本发布的分支、tag 与回滚规则见[版本发布](../delivery/version-release.md)。
- 每个版本必须有 `open-questions.md`，待确认事项只收敛在版本根目录。

## 步骤

1. 建立版本目录与必需文档，状态「规划中」。
2. 确认产品规则并写入版本产品基线。
3. 确认技术方案并写入版本技术基线。
4. 拆分计划并实施，状态「开发中」；需求与缺陷按各自 runbook 推进。
5. 回写文档、清理已实现内容，版本完成后更新状态为「已完成」。
6. 正式发版按[版本发布](../delivery/version-release.md)执行。

## 验证

- 版本状态与实际进度一致。
- 版本号与产品初始化确定的一致，首个版本为 `0.0.1`。
- `update/`、`bugfix/` 只含未完成项。
- 文档与代码在同一任务内同步。
- 版本完成后目录与索引符合[版本文档结构](../docs/structure/version-docs-structure.md)。
- 发版的合并、tag、版本号一致性与回滚按[版本发布](../delivery/version-release.md)验证。

## 相关

- [版本发布](../delivery/version-release.md)
- [缺陷修复](bugfix.md)
