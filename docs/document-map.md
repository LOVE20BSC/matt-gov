# LOVE20BSC 文档地图

本页帮助社区读者、开发者和 AI Agent 找到适合当前问题的文档，并判断文档记录的是公开说明、预期行为、工程约定、已确认决策还是审查证据。它只负责导航，不替代各类文档中的规则。

## 按读者与任务查找

| 需要了解或完成的事 | 从这里开始 | 这类文档回答的问题 |
| --- | --- | --- |
| 了解 LOVE20 协议、术语和社区参与规则 | [公开协议文档](https://github.com/LOVE20BSC/docs/blob/main/index.md)与[正式术语表](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md) | 协议向社区如何解释，公开使用哪些正式术语？ |
| 追溯 Thinkium 销毁活动及 BSC 首币份额 | [首币公平发射](https://github.com/LOVE20BSC/docs/blob/main/core/fair-launch.md) | 首币份额来自哪些公开记录，如何核对？ |
| 了解协议设计目标与激励机制的论证 | [LOVE20 宣言](https://github.com/LOVE20BSC/docs/blob/main/manifesto.md)、[Core 设计白皮书](https://github.com/LOVE20BSC/core/blob/main/docs/whitepaper-core.md)与 [Action 白皮书](https://github.com/LOVE20BSC/action/blob/main/docs/DESIGN_WHITEPAPER.md) | 设计要解决什么问题，参与和激励机制如何形成整体论证？ |
| 确认 BSC 合约应实现的行为 | 进入 [Core](https://github.com/LOVE20BSC/core/blob/main/docs/specs/README.md)、[Action](https://github.com/LOVE20BSC/action/blob/main/docs/specs/README.md)、[Group Chat](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/README.md) 或 [Compatibility](https://github.com/LOVE20BSC/compatibility/blob/main/SPEC.md) 当前规格 | 目标行为、模块关系和验收条件是什么？ |
| 查找旧组织到 BSC 的迁移过程与历史对账 | [迁移地图](../.scratch/bsc-protocol-migration/map.md)、[旧代码基线与仓库矩阵](repositories.md)、[迁移差异清单](specs/README.md)和[接口对账](../.scratch/interface-diff/README.md) | 仓库如何迁移，旧代码来源是什么，接口与行为差异如何裁决？ |
| 理解跨仓领域关系和当前架构 | [领域上下文](../CONTEXT.md) | 主体、轮次、Executor 与仓库之间如何关联？ |
| 查找跨仓工程约定 | [合约开发规范](dev-standards.md)、[命名规范](naming-standards.md)、[事件规范](event-standards.md)、[错误规范](error-standards.md)、[迁移规范](migration-standards.md) | 代码、ABI、事件、错误和迁移应遵循哪些共同约定？ |
| 确认跨仓决定或协议取舍 | [ADR 目录](adr)与[跨仓验收标准](acceptance.md) | 哪些取舍已经记录，跨仓交付如何验收？ |
| 跟进正在讨论或执行的工作 | 对应 `.scratch/<feature>/map.md` 与 `issues/` | 工作拆成了哪些问题，哪些仍待确认？ |
| 查看某次评审、审计或核查的证据 | 对应 [`review/`](../review) 目录及其 `README.md`、`DISPOSITION.md` | 审查了什么范围和版本，记录了哪些发现及处置？ |
| 开始本仓库的 Agent 工作 | [`AGENTS.md`](../AGENTS.md) 与 [`docs/agents/`](agents) | Agent 应先读取什么，如何使用本地 Issue tracker 和领域资料？ |
| 修改单个仓库的实现、测试或部署 | 目标仓库的 `AGENTS.md`、`README.md`、源码和测试 | 该仓库如何实现、验证和发布自己的职责？ |

## 各类文档的职责

- **公开协议文档**面向社区成员，解释设计、规则和参与方式。它应使用正式术语，并与规格、实现和测试保持一致。
- **宣言和白皮书**阐述设计目标、经济机制与论证，适合建立整体理解。公式示例、概念模型或历史接口名不能替代当前模块规格、源码与测试作为行为依据。
- **开发规格**记录 BSC 代码库的目标行为和验收条件。规格的维护仓库随迁移状态变化，按[规格文档结构](specification-structure.md)确认当前权威路径；已迁入目标代码仓的规格由目标仓维护。模块规格是查找详细行为的入口；概览只解释模块职责与关系。标为待确认的内容仍是开放问题。
- **迁移过程资料**只在本 Matt-Gov 仓库维护，包括迁移地图与票据、旧仓固定基线、跨仓迁移矩阵、接口对账、`CHANGES-*` 差异记录和版本化审查证据。业务代码仓不复制这些过程档案；迁移完成后仍需要的实现、使用、测试、部署和维护说明留在各自代码仓。
- **领域上下文**概括跨模块、跨仓关系，便于建立整体模型。具体业务规则应回到相关模块规格、实现和测试核对。
- **ADR**记录已经作出的设计选择及其理由。讨论草案或待确认事项不能当作已接受决策。
- **工作地图和 Issue**承载问题拆解、过程状态与待办事项。结论确认后，应更新其对应的长期文档，例如规格、ADR、验收标准或目标仓库资料。
- **评审与审计记录**是绑定特定代码范围和提交版本的证据。使用前先确认其审查基线和处置状态，再核对当前代码、测试和规格。
- **仓库内开发文档**说明该仓库的实现、接口、测试和操作方式。跨仓规格不会代替这些一手开发资料。
- **Agent 指引**负责说明任务路由和执行规则。共享规则由 `matt-gov/AGENTS.md` 与 `docs/agents/` 维护，各仓 Agent 入口还要指向该仓自身的约束。

## 迁移资料的维护边界

旧组织到 LOVE20BSC 的迁移过程档案仅在 Matt-Gov 维护。业务代码仓可以在 README 用简短说明标出来源仓库并链接到 Matt-Gov，但不复制迁移过程文档或历史对账正文。

| 资料 | 唯一维护位置 | 业务代码仓中保留的内容 |
| --- | --- | --- |
| 迁移范围、仓库去向、裁决与待决事项 | [迁移地图和票据](../.scratch/bsc-protocol-migration/map.md) | 当前仓库职责与依赖说明 |
| 旧代码来源提交、迁移矩阵和迁移步骤 | [仓库清单](repositories.md)与[迁移规范](migration-standards.md) | 可选的一句来源说明，并链接回 Matt-Gov |
| 旧新接口映射、ABI 对账和迁移差异 | [接口对账](../.scratch/interface-diff/README.md) · [固定接口快照](../interfaces/README.md) · [Core](specs/CHANGES-core.md)、[Action](specs/CHANGES-action.md)、[Group Chat](specs/CHANGES-group-chat.md) 差异记录 | 当前自有 ABI、当前行为、测试结果和集成方式 |
| 仅服务开发迁移的量测、部署地址对账和前端 ABI 跟进 | [专项迁移记录](../.scratch/interface-diff/README.md#专项迁移记录) | 当前部署指南、运行参数、回归测试和验收方式 |
| 跨仓审查基线、历史发现和处置 | [`review/`](../review) 对应的版本化审查卷 | 当前仓库的维护指南、部署说明、测试说明和仍有效的本仓决策 |
| 过程票据、迁移完成日志和临时核查记录 | `.scratch/<feature>/` | 当前任务的本仓 issue 或维护说明，不复制迁移档案 |

因此，代码仓 README 应优先解释当前职责、权威文档入口、实现状态、构建测试和部署方式。长篇旧新差异、迁移阶段摘要、固定旧版 ABI 逐项对照及跨仓审查证据归 Matt-Gov；可保留的来源背景只写足以定位权威档案的简短指针。

Core 部署目录提供首币份额复算所需的原始部署依据、链上记录与快照。 [Core 首币复算资料](https://github.com/LOVE20BSC/core/tree/main/script/network/bsc56_public/burn-history)

## 处理不一致

描述当前协议行为时，以目标代码仓及其锁定依赖的源码为准，并用测试核对边界条件。开发规格、公开说明、领域上下文和白皮书应随实现更新。规格或 ADR 中规划的改动须明确标注待实现状态，历史审查须标明原始提交与处置状态。

当规格、实现、测试或公开说明不一致时，记录具体文件、规则和代码版本，查明差异后更新对应维护位置。术语定义集中在正式术语表，共享规则通过链接引用。

## 给 AI Agent 的检索路径

1. 从当前仓库的 `AGENTS.md` 开始，确定本次工作受哪些仓库规则约束。
2. 按任务进入本页对应的规格、上下文、规范、ADR、Issue 或评审记录。
3. 涉及合约行为时，核对目标仓库源码和测试，并记录其 Git 提交；评审记录要核对其原始基线与最终处置。
4. 修改后更新真正拥有该内容的文档，并检查文档链接、术语以及相关构建或验收结果。
