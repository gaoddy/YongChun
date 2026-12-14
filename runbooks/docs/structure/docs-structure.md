---
agent:
  effort: high
skill:
  enabled: true
---

# Runbook：文档结构

## 适用场景

- 新建 `docs/` 下的文档或目录、调整文档组织方式，或检查现有文档结构是否合规。
- 文档内容的表述与用词规范见[文档写作](../docs-writing.md)。

## 前置读取

- [文档写作](../docs-writing.md)

## 顶层结构

```text
docs/
├── README.md            文档总索引与登记入口
├── ai/                  指导性文档：产品与技术规范
│   ├── README.md        指导性文档入口，指向 product/ 与 technical/
│   ├── product/         产品规范：规则、页面与交互
│   │   ├── README.md    产品文档索引
│   │   └── ui/          UI 设计系统、页面与组件，见 UI 文档
│   └── technical/       技术规范：契约、数据模型与技术约定
│       └── README.md    技术文档索引
├── decisions/           决策对未来的指引（跨版本）
│   └── README.md        决策记录索引
├── requirements/        全部产品需求汇总与单个需求文档（跨版本）
│   └── README.md        需求总表
├── releases/            已发布版本的更新内容
│   ├── README.md        发版记录索引
│   └── <版本>.md        单个版本的更新内容
```

- `docs/` 保存指导、记录与已发布内容：指导性文档 `ai/`，跨版本决策指引 `decisions/`，跨版本需求 `requirements/`，已发布版本的更新内容 `releases/`。
- `docs/ai/` 是指导性文档，写项目当前应当遵循的产品与技术规范，是实现的依据；不按版本记录实现状态，某个需求是否已落地只由需求文档与需求总表的「实现版本」列记录。
- 未实现的版本内容、任务计划、讨论草稿与中间产物等本地工作目录不放在 `docs/`，统一写在主仓库根目录的 `.yongchun/`：版本内容在 `.yongchun/versions/`，任务计划在 `.yongchun/plan/`，讨论草稿在 `.yongchun/drafts/`，决策详细记录在 `.yongchun/decisions/`；该目录只在根目录生成一份，所有分支与任务 worktree 共用，整体已忽略、不提交（见下文[版本文档结构](#版本文档结构)、[实施计划](#实施计划-plan)与[讨论记录](../../implementation/discussion-record.md)）。
- 协作原则在根 `AGENTS.md`，流程与操作手册在 runbook 仓库（位置见 `AGENTS.md` 声明）；三者不互相复制内容。
- 一级目录职责固定；新增一级目录前先确认现有目录无法承载，并在 `docs/README.md` 登记其职责。
- `decisions/` 只保留影响未来的决策指引：一个决策或一个被否决的概念一个文件，写入时机与写法见[决策记录](../../version/decision-record.md)；决策的详细记录写在 `.yongchun/decisions/`；版本内未决事项仍写版本 `open-questions.md`，确认后按该规则决定是否进入 `decisions/`。
- `requirements/` 存放跨版本的产品需求总表与单个需求文档：`README.md` 为需求总表，一个需求一份文档，长期保留；文件形式见下文[产品需求文档](#产品需求文档-requirements)，登记、状态与同步规则见[产品需求文档](../../product/requirements-document.md)。
- `ai/product/`、`ai/technical/` 按模块或业务域建子目录，不在根目录堆积文件；每个子目录必须有 `README.md` 说明范围并索引其中的文件。
- `.yongchun/versions/<版本>/` 的结构固定为 `README.md`、`open-questions.md`、`scope.md`（按需）、`product/`、`technical/`、`update/`、`bugfix/`，细节见[版本文档结构](version-docs-structure.md)。
- `releases/` 记录已发布版本的更新内容，一个版本一个文件，发版时写入，形式见下文[发版记录](#发版记录-releases)。
- `.yongchun/plan/` 只保存实施中的任务计划，一个计划一个目录，已忽略、不提交，结构见下文[实施计划](#实施计划-plan)。
- 讨论记录（进行中的草案、探讨与咨询结论）不放在 `docs/`，统一写在主仓库根目录的 `.yongchun/drafts/<主题>.md`，所有分支共用一份，`.yongchun/drafts/` 已忽略、不提交；流程与文件结构见[讨论记录](../../implementation/discussion-record.md)。
- 文件与目录名统一小写、kebab-case、`.md` 扩展名；名称表达主题，不用版本号、人名、日期（`.yongchun/versions/` 与 `releases/` 的版本号、`update/`、`bugfix/` 的日期目录与 `decisions/` 的编号前缀除外）或「note」「misc」这类无信息词。
- 一个文件只写一个主题；内容跨两个业务域或篇幅超过单次阅读范围时拆分，并用子目录 `README.md` 串联。

## 发版记录 `releases/`

- 路径：`docs/releases/<版本>.md`，一个已发布版本一个文件；版本号与 `.yongchun/versions/<版本>/`、tag 及已发布产物一致。
- 只在发版时创建：内容随发版提交进入 `main`，与 tag 指向同一次发布；未发布的版本不建文件。
- 文件固定包含：

| 内容 | 要求 |
| --- | --- |
| 标题 | `# <版本>`，与文件名一致 |
| 发布日期 | `YYYY-MM-DD`，取实际发布当天 |
| 更新内容 | 按「新增」「调整」「修复」分组，没有的组写「无」 |

- 每条写用户可感知的变化，一句话说明；不写实现细节、备选方案与未发布内容。
- 项目事实声明「提供给外部接入」时，文件增加「升级方法」一节：写接入方从上一发布版本升级到本版本需要执行的步骤，包括依赖与配置变更、数据迁移、接口兼容处理与回滚方式；自用项目不设该节。
- 内容来源为版本 `README.md` 与 `update/`、`bugfix/` 中已确认的改动，不复制需求与技术方案原文。
- 已发布的记录不修改；内容有误时提升版本号重新发布，并在新版本的记录中说明。
- `releases/README.md` 按版本倒序列出全部发版记录与一句话说明。
- 引入该目录时只登记本次及以后的发版，不补写历史版本。

## 决策记录 `decisions/`

- 路径：`docs/decisions/<四位编号>-<slug>.md`，一个决策一个文件，编号连续递增；被否决的请求放在 `docs/decisions/rejected/<概念 slug>.md`，一个概念一个文件。
- 文件固定包含标题与一段正文：标题是结论或概念名；正文只写影响未来的指引，即当前结论与后续必须遵守的边界、不得再提出的做法；不写原因展开、备选方案评估过程与历史请求。
- 决策的详细记录写在主仓库根目录 `.yongchun/decisions/`，与 `docs/decisions/` 一一对应、文件名相同（被否决的在 `.yongchun/decisions/rejected/`）；写原因、排除的替代方案与理由、影响面与历史请求，随 `.yongchun/` 忽略、不提交。
- `decisions/README.md` 与 `decisions/rejected/README.md` 各列出本目录记录与一句话结论。
- 写入门槛、理由写法与更新规则见[决策记录](../../version/decision-record.md)，不在本节重复。

## 产品需求文档 `requirements/`

- 路径：`docs/requirements/README.md` 为需求总表，一行一条需求；`docs/requirements/<slug>.md` 为单个需求文档，一个需求一份。
- slug 与版本 `update/<需求>/` 同一规则，建立后不改名。
- 需求文档的固定章节、状态与实现版本取值、登记与同步规则见[产品需求文档](../../product/requirements-document.md)，本节只规定落点与文件形式。
- 需求文档内不写接口、表结构、实现方案与任务拆分。
- `README.md` 兼作目录索引与需求总表，开头维护类型与模块的分类代码表，不重复需求文档正文。

## 实施计划 `plan/`

- 路径：主仓库根目录的 `.yongchun/plan/<分支名>/`，分支名中的 `/` 替换为 `-`；所有分支共用一份，不在任务 worktree 内创建；一个计划一个目录，仅在实施计划时创建。
- `.yongchun/plan/` 加入 `.gitignore`，本地保留、不提交；创建、使用与删除时机见[任务计划](../../version/plan.md)。
- 计划只管理任务执行；产品与技术结论放在 `update/`，计划中链接引用，不复制。

| 路径 | 职责 |
| --- | --- |
| `index.md` | 任务目标、关联 `update/` 需求目录、分支与 worktree、实施阶段与任务状态 |
| `task-plan.md` | 任务拆分、依赖关系、并行与串行顺序、每个任务的文件边界与验证方式、验收映射 |
| `tasks/<task-id>.md` | 一个任务一个文件：输入、产出、文件边界、验收项、验证方式与完成标准 |

- `tasks/<task-id>` 与 `task-plan.md` 的编号一致，例如 `T01-baseline.md` 对应 `T01`；新增、拆分或取消任务时两处同步。
- `index.md` 含「未完成项」一节，记录未随本任务完成的事项与去向；合并前必须为空，不口头留待。
- 验收映射的列、取值与门禁见[验收标准与映射](../../implementation/acceptance.md)，本节只规定落点。

## 文档内部结构

- 标题：`#` 级标题与文件名一致，使用名词短语；层级不跳级，最多三级。
- 范围说明：标题下一段说明本文档描述什么、不描述什么，以及它对应的目录职责。
- 状态标注：`docs/ai/` 下的指导性文档不标实现状态；版本 `product/`、`technical/` 标注「方案未实施」；`update/` 内文件按[需求变动](../../version/requirement-change.md)的状态规则；`docs/requirements/README.md` 作为需求总表，按[产品需求文档](../../product/requirements-document.md)标注状态与实现版本；其余 `README.md` 索引不标状态。
- 章节顺序：先总览后细节；规则用列表，字段与对照用表格，操作步骤用编号列表，命令与输出用代码块并标注语言。
- 相关文档：文末用相对链接列出上游规则、下游文档与索引；链接到具体文件，不复述对方内容。
- 不写决策过程、备选方案、历史版本与聊天结论；结论直接写进承载它的文档，满足[决策记录](../../version/decision-record.md)门槛的在 `decisions/` 写对未来指引，详细记录写 `.yongchun/decisions/`。`.yongchun/drafts/` 讨论记录可保留待确认项与否决原因，随收尾删除。
- 不内嵌大段代码，指向源码路径；必要的片段只保留能说明问题的最小部分。数据结构文档除外，按下文「数据结构文档」整段同步定义代码。

## 数据结构文档

- 每个数据结构一个文件，放在 `docs/ai/technical/<模块>/models/<名称>.md`：领域模型、值对象、传输结构、枚举与数据库表都按所属模块落位，目录与文件名沿用代码中的模块与类型名并转为小写 kebab-case（`OrderItem` → `order-item.md`）。
- `models/README.md` 索引本目录：一行一个结构，写名称与一句话说明；结构名与表名同名时，表文档用 `<表名>-table.md` 区分。
- 文件固定分两部分，顺序不变：
  1. 原始定义代码：从源码原样复制整段定义，代码块标注语言，并写明来源路径与定义名；数据库表取建表或基线迁移文件中的定义。定义变化时同一任务内同步，文档与源码不一致视为未完成。
  2. 字段说明表：逐字段列出 `keypath`、类型、说明与产品的对应关系；数据库表在字段表之外另列主键、索引与约束。
- 字段说明表固定四列：

| `keypath` | 类型 | 说明 | 与产品的对应关系 |
| --- | --- | --- | --- |
| `order_id` | `string` | 订单标识，必填 | 订单详情页展示的订单号 |
| `items[].sku` | `string` | 商品 SKU，必填 | 订单详情页的商品编码 |

- `keypath` 用点号表示嵌套路径，数组元素加 `[]`；嵌套对象逐层列出，不合并为一行。
- 类型写源码中的类型名并保留可选性（如 `string | null`）；单位、精度与默认值写在类型列或说明列。
- 说明写字段语义、取值范围与约束，不重复类型。
- 与产品的对应关系写该字段承载的产品规则、页面或展示位置，并链接 `docs/ai/product/` 对应文档；不对外暴露的字段写「不对外展示」。
- 枚举文件的字段说明表改为取值表：`keypath` 列写枚举取值，其余列同表。

## 索引与导航

- `docs/README.md` 是总索引，列出各目录入口与跨版本文档，不重复正文内容；`requirements/` 入口登记为需求总表。
- `ai/README.md` 是指导性文档的入口，指向 `product/README.md` 与 `technical/README.md`，不列具体文件。
- 每个子目录的 `README.md` 列出本目录文件与一句话说明，作为该目录入口；`requirements/README.md` 即需求总表，同时承担该目录索引。
- 索引只链一层：总索引指向子目录 `README.md`，子目录索引指向具体文件，避免两级索引重复列同一文件。
- 新增、移动、重命名或删除文档时，同一任务内更新索引与所有入链，不留孤儿文档与死链。

## 版本文档结构

- `.yongchun/versions/<版本>/` 以 `README.md` 与 `open-questions.md` 为必需文件，其余按[版本开发](../../version/version-development.md)创建。
- `update/<YYYY-MM-DD>-<slug>/` 与 `bugfix/<YYYY-MM-DD>-<slug>/` 的日期取建立当天，slug 规则见[需求变动](../../version/requirement-change.md)。
- 版本内文档只描述本版本，不链接后续版本；后续版本可以引用前面版本。
- 版本完成后删除版本内的 `product/`、`technical/` 基线，保留 `README.md` 与 `open-questions.md` 作为版本记录。
- 版本 `product/ui/` 与 `docs/ai/product/ui/` 的文件形式见[UI 文档结构](ui-docs-structure.md)。

## 步骤

1. 判断文档属于指导性规范、版本目标还是跨版本规则，确定目录与层级。
2. 按顶层结构放置文件，套用命名与拆分规则。
3. 按内部结构写标题、范围说明、状态与章节。
4. 更新子目录 `README.md` 与 `docs/README.md` 索引，补齐入链。
5. 校验链接、状态标注与命令路径。

## 验证

- 文件与目录归属正确，`docs/` 内没有流程内容；跨版本生效的规范写入 `ai/` 的指导性文档。
- 命名符合小写 kebab-case，一文件一主题。
- 文档有范围说明，标题层级不跳级；指导性文档不标实现状态，版本与需求文档状态标注正确。
- 数据结构与数据库表一个文件一个结构，含原始定义代码与 `keypath` 字段表。
- `decisions/` 一个决策或一个概念一个文件，编号连续、无同一概念的重复记录，文件只含对未来的指引；详细记录在 `.yongchun/decisions/` 与之一一对应；写入门槛与理由写法符合[决策记录](../../version/decision-record.md)。
- 索引与入链完整，无死链与孤儿文档。
- `docs/` 内没有讨论记录；`.yongchun/drafts/` 讨论收尾后已删除并回写正式文档。
- 正式文档内容为结论，无决策过程、备选方案与历史记录。
