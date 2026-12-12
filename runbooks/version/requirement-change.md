---
agent:
  effort: xhigh
skill:
  enabled: true
---

# Runbook：需求变动

## 适用场景

- 版本进行中产生新需求、需求调整，或需要为已确认的产品改动补技术方案。
- 新增产品功能先按[产品需求澄清](../product/feature-requirements.md)与[可行性调研](../product/feature-feasibility.md)完成确认，本文件承接已确认结论；澄清阶段的讨论记录位于 `.yongchun/drafts/<需求-slug>.md`。
- 不用于缺陷修复（见[缺陷修复](bugfix.md)），也不用于纯文档调整。
- 目录、文件与状态标注形式见[版本文档结构](../docs/structure/version-docs-structure.md#需求变动-update)；`product.md` 的内容按产品定义，`technical.md` 按方案设计。

## 前置读取

- [版本文档结构](../docs/structure/version-docs-structure.md)
- [产品定义文档](../product/product-definition.md)

## 需求拆分

- 一个需求对应一个可独立验收的目标，验收标准能在一处写清。
- 只影响同一目标的页面、接口与数据改动放在同一需求，产品与技术写在同一目录。
- 相互独立、可分别验收或上线的改动拆成多个需求，不合并成一个「大需求」。
- 跨版本的需求在新版本建立目录，迁移未实现部分；同一需求不在两个版本各留一份。
- 与既有需求重复、替代或合并时，在原需求内更新并写明关系，不并存两份。
- 纯文案、排版等不改变产品规则与对外行为的调整不建需求，按普通任务处理。

## 产品确认

- 需求与产品规则写入 `docs/requirements/<slug>.md`，按[产品需求文档](../product/requirements-document.md)维护，只写相对版本基线与既有需求的增量：新增、修改、删除分别是什么。
- `product.md` 只写相对需求文档的版本裁剪或调整，无变化不建。
- 澄清阶段已有 `.yongchun/drafts/<需求-slug>.md` 时，整理为增量写入需求文档与 `update/<需求>/product.md`（需要版本裁剪时），核对后删除讨论记录；已建立 `update/<需求>/` 时直接更新其中文件。
- 写清受影响页面、入口、状态（加载、空、错误、无权限、离线）与角色权限；每条规则可验收。
- 需求文档与 `product.md` 写完后按[产品定义文档](../product/product-definition.md#完备性审查)执行完备性审查；有缺口先补齐并重审，无缺口后才与用户确认并标「已确认」，之后才写 `technical.md`、拆分任务。
- 不写接口、表结构、实现方案与任务拆分。
- 不能确定的产品规则写入版本 `open-questions.md`，不在文件里保留备选或待定分支。
- 产品规则确认前不写 `technical.md`，也不开始实施。

## 技术确认

- 按[服务端方案实现](../engineering/server/implementation.md)、[前端方案设计](../engineering/client/design.md)写 `technical.md`，按端分节；只有一端改动时只写该端。
- 覆盖改动边界、分层落点、接口契约、数据模型与迁移、兼容要求、可观测性与测试方式。
- 每条产品规则能在方案中找到落点；方案不新增未确认的产品规则，发现缺口时回到产品确认。
- 纯技术改动（重构、性能、依赖升级等）只写 `technical.md`，不补 `product.md`。
- 技术方案确认后进入计划阶段，先按[验收标准与映射](../implementation/acceptance.md)建立映射；映射无缺口才拆分任务。

## 状态流转

| 阶段 | product.md | technical.md | 进入条件 |
| --- | --- | --- | --- |
| 需求提出 | 待确认 | 不创建 | 确认属于需求变动 |
| 产品确认 | 已确认 | 开始编写 | 完备性审查无缺口，用户确认产品规则，结论同步版本产品基线 |
| 技术确认 | 已确认 | 方案未实施 | 用户确认技术方案，结论同步版本技术基线 |
| 实施 | 已确认 | 方案未实施 | 计划已拆分，任务已开始 |
| 实现完成 | 删除已实现部分 | 删除已实现部分 | 文档回写与版本基线同步完成 |
| 全部实现 | 删除目录 | — | 两份文件无剩余内容 |

- 状态只前移；产品规则变化时回到产品确认，重新执行完备性审查并确认后再更新技术方案。
- 需求文档的状态按[产品需求文档](../product/requirements-document.md)维护；`product.md` 不存在时以需求文档状态为准。
- 状态取值与文件形式见[版本文档结构](../docs/structure/version-docs-structure.md#需求变动-update)。

## 步骤

1. 确认需求归属版本，判断属于需求变动、缺陷修复还是纯技术改动。
2. 先按[产品需求文档](../product/requirements-document.md)更新需求文档与需求总表；再按[版本文档结构](../docs/structure/version-docs-structure.md#需求变动-update)建立需求目录并按需写版本裁剪 `product.md`；澄清阶段已有 `.yongchun/drafts/` 讨论记录时整理为增量写入后删除；纯技术改动直接写 `technical.md`。
3. 按[产品定义文档](../product/product-definition.md#完备性审查)逐项审查需求文档与 `product.md`，补齐缺口并重审；无缺口后与用户确认产品规则，结论同步版本产品基线。
4. 按端编写 `technical.md`，确认后同步版本技术基线。
5. 按[任务计划](plan.md)拆分任务并建立验收映射，映射无缺口后实施。
6. 按[文档回写](../docs/docs-sync.md)更新 `docs/` 与版本基线，删除已实现部分。
7. 全部实现后删除需求目录，并移除 `open-questions.md` 中对应条目。

## 验证

- 需求边界与拆分正确，一个需求一个目录，无重复副本。
- 产品规则未确认前没有 `technical.md` 与实施。
- 产品规则标「已确认」前已完成完备性审查且无缺口；依赖技术事实的缺口已转入版本 `open-questions.md`。
- 每条产品规则在技术方案中有落点，技术方案未新增未确认规则。
- 已实现内容已回写删除，未确认事项只在版本 `open-questions.md`。
- `.yongchun/drafts/` 中的澄清讨论记录已删除，未进入提交。

## 相关

- [版本开发](version-development.md)
- [产品需求文档](../product/requirements-document.md)
- [产品功能需求澄清](../product/feature-requirements.md)
- [产品功能可行性调研](../product/feature-feasibility.md)
