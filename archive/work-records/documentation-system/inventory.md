# LOVE20 文档清册（初盘）

> 范围：工作区可见的 LOVE20 自有文档与文档型清单文件。初盘不评价内容正确性，也不决定保留/删除。第三方 `lib/`、`vendor/`、`node_modules/` 和子模块内部资料不在本表；网络参数、事件清单、ABI 证据等非 Markdown 资料只在必要时记录其文档维护关系。

## Action 整理结果

2026-12-16 更新，以下原始清单保留初盘状态供追溯。Action 已确认的现行结构为仓库首页、开发新行动指南和 `docs/specs/` 中 00 至 06 七篇规格。五个独立部署合约与执行器基类均可由规格目录直接定位。参与者说明统一在 `docs/extensions/action/`，原 Action 白皮书及四篇参与者说明移除。独立应用集成指南不保留。合约代码未变，部署手册仅调整规格入口。跨仓引用及正式文档提交状态见 [工作地图](map.md)。

## 分类说明

- **入口/导航**：README、文档地图、页面索引、llms.txt。
- **公开思想/规则**：宣言、哲学、面向参与者的协议规则。
- **代码行为规格**：描述模块预期或当前行为，需进一步判定来源和验证方法。
- **架构/设计论证**：白皮书、CONTEXT、设计说明。
- **工程/操作**：构建、测试、部署、接口、事件、错误及 UI 文案规范。
- **决策/状态**：ADR、STATUS、路线图、待办。
- **证据/历史**：链上复算、审查、迁移、工作记录、测试证据。
- **Agent/协作指引**：AGENTS、CLAUDE、Copilot 指令与角色指南。

“疑点/后续核查”仅为初步审查方向，不是已确认缺陷。来源状态暂记为“需判定”，后续需抽样判断代码生成、人工设计、用户确认或历史归档。

## 公开文档与治理入口

| 仓库/路径 | 初步类别 | 读者/用途 | 来源状态 | 疑点/后续核查 |
|---|---|---|---|---|
| `docs/index.md` | 入口/导航 | 社区读者与技术入口 | 需判定 | 是否兼顾阅读路径、规则索引和开发入口；与新增 about 页职责重叠 |
| `docs/about.md` | 入口/导航 | 初次认识 LOVE20 | 新增草稿，需设计者审阅 | 是否作为主入口或合并进首页；当前已纳入 Git |
| `docs/manifesto.md` | 公开思想/原则 | 宣言、十二原则 | 设计者已确认部分方向，文案仍演进 | 原则与哲学边界、承诺强度、事实性表述需全面审阅 |
| `docs/protocol-philosophy.md` | 公开思想 | 社群、去中心化、信任、演化 | 多轮对话整理，用户逐段反馈 | 概念是否完整、是否有重复/未经确认的强断言 |
| `docs/history/first-community-practice.md` | 历史/证据 | Thinkium 社群实践 | 用户回顾 + 文案整理 | 明确历史稿；事实核验暂缓；有些逐段核实提示/数值待整合 |
| `docs/core/index.md` | 公开规则 | Core 参与者 | 需与实现/测试抽样核对 | 规则入口与规格是否一致，部署差异如何交代 |
| `docs/core/fair-launch.md` | 历史/部署事实 | BSC 首币分配依据 | 公开快照/链上资料混合 | 与 Thinkium 实践史职责交叠，明确历史/分配证据边界 |
| `docs/extensions/action/index.md` | 公开规则 | Action 参与者 | 需核对实现/测试 | 角色名词、规则与前端流程是否一致 |
| `docs/extensions/group-chat/index.md` | 公开规则 | 群聊成员/管理者 | 需核对实现/测试 | 与代码规格及操作界面边界 |
| `docs/GLOSSARY.md` | 术语 | 所有读者/Agent | 需盘点权威性 | 前端仓有 Glossary 副本，跨仓术语来源待确认 |
| `docs/README.md` | 仓库导航/维护说明 | 开发贡献者 | 需判定 | 与首页、about、文档地图重复 |
| `docs/llms.txt` | 机器索引 | Agent | 生成/维护方式需判定 | 与多个仓 README/地图内容重复，需确定维护/生成源 |
| `docs/AGENTS.md` | Agent 指引 | 文档维护者/Agent | 用户/维护约定混合 | 与 Matt-Gov 共享规则重复，作用范围需核实 |
| `love20bsc.github.io/README.md` | 入口/发布说明 | 维护者 | 需核实 | 明确只维护根域静态入口，避免与 docs 重复 |
| `love20bsc.github.io/llms.txt` | 机器索引 | Agent | 需核实 | 与 docs/llms.txt 同步策略 |

## 合约与链上基础设施仓

| 仓库/路径 | 初步类别 | 读者/用途 | 来源状态 | 疑点/后续核查 |
|---|---|---|---|---|
| `core/README.md` | 仓库入口、架构、状态、依赖、规范导航 | 开发者/维护者 | 代码/配置派生和人工说明混合 | 内容过载；“当前状态”易过期；文档入口与依赖说明可能重复 |
| `core/docs/specs/README.md` + `00–10` | 代码行为规格 | Core 开发/审查 | 用户明确说明希望从代码反向生成；逐篇来源待标 | 高价值审阅对象；当前描述是否是实现事实还是已确认设计需标清 |
| `core/docs/whitepaper-core.md` | 架构/设计论证 | 研究者/开发者 | 需判定 | 与 manifesto、哲学及规格交叠；理论/实现状态区分 |
| `core/script/deploy/README.md` | 工程/部署 | 部署操作人员 | 当前阶段暂缓部署议题 | 后续结合 Network 目录再设计，不在本阶段展开 |
| `core/script/network/*/burn-history/README.md` | 证据/复算 | 独立核验者 | 原始数据/生成规则 | 与公开 fair-launch 和历史稿的分工需确认 |
| `core/test/integration/README.md`、`DEPENDENCIES.md`、`TEST_MATH_MODEL.md` | 测试/模型证据 | 开发者/审查者 | 代码/测试混合 | 是否描述测试约束而非协议规则；保持与规格清楚分界 |
| `core/src/interfaces/UniswapV2/README.md` | 集成边界/第三方接口说明 | 开发者 | 需核实 | 判断长期维护价值及放置位置 |
| `core` 事件清单、`remappings.txt` | 机器/工具输入 | 工具链 | 自动化/配置 | 作为源数据而非 prose 文档维护，需保留校验机制 |
| `action/README.md` | 仓库入口、职责/依赖/状态 | 开发者/维护者 | 代码/配置派生 + 人工 | 过载，多个技术细节重复规格/规范 |
| `action/docs/specs/README.md` + `00–08` | 代码行为规格 | Action 开发/审查 | 用户希望从代码反向生成 | 需与代码/测试逐条抽样；当前提交基线是否过期 |
| `action/docs/DESIGN_WHITEPAPER.md` | 架构/设计论证 | 参与者/研究者/开发者 | 需判定 | 名为白皮书但内容覆盖行动机制；与公开 Action 说明和规格重叠 |
| `action/docs/ACTION-FLOW.md`、`LP.md`、`GROUP_ACTION.md`、`GROUP_SERVICE.md` | 行为/流程说明 | 读者/开发者 | 需判定 | 多份专项介绍和白皮书/规格重复，读者定位不明 |
| `action/script/deploy/README.md` | 工程/部署 | 操作人员 | 暂缓 | 后续统一讨论 |
| `group-chat/README.md` | 仓库入口、规范/实现导航 | 开发者 | 代码/配置 + 人工 | 内容可能偏工程事实；与 specs index 重复 |
| `group-chat/docs/specs/README.md` + `00–08` | 代码行为规格 | 开发/审查 | 用户希望从代码反向生成 | 与实现/测试抽样对照；事件错误是否属于规格或接口文档 |
| `group-chat/script/deploy/README.md`、`src/interfaces/README.md` | 工程/操作 | 开发/部署 | 需核实 | 分散的操作说明，后续看是否整合 |
| `compatibility/README.md`、`SPEC.md`、`results/compatibility-report.md` | 仓库入口/兼容规格/证据 | 开发者/审查者 | 代码和实测混合 | 分清规范条件、测试探测结果、网络实测快照的生命周期 |
| `compatibility/results/*.evidence.txt` | 机器/测试证据 | 工具/审计者 | 自动测试 | 不视为叙述文档；证据来源/生成过程需可重现 |
| `dex/README.md`、`CONTEXT.md`、`docs/adr/*` | 仓库导航/上下文/决策 | 集成开发者 | 混合 | README 与 CONTEXT/ADR 职责需核对；是否只是特定 fork/部署配置 |
| `periphery/README.md` | 仓库入口/工程说明 | 开发者 | 代码/配置 + 人工 | 简短职责和真实成熟度需核对 |
| `tools/README.md`、`anvil/README.md`、`libs/README.md` | 工具/依赖仓导航 | 开发者 | 工程事实 | 是否有一手文档依赖此入口；库仓是否镜像/派生 |
| `group-chat-vote-derivation/README.md`、`docs/README.md` | 工作树说明/规则入口 | 维护者 | 分支状态派生 | 临时工作树生命周期、是否应纳入长期文档发现 |

## 前端仓

| 仓库/路径组 | 初步类别 | 读者/用途 | 来源状态 | 疑点/后续核查 |
|---|---|---|---|---|
| `interface-dev/README.md`、`STATUS.md`、`m0-ux-spec.md` | 仓库入口/状态/产品规格 | 产品/开发/测试 | 需区分已实现、计划和配置状态 | “M0”与当前阶段是否过期；产品需求是否有社群确认依据 |
| `interface-dev/docs/product/three-line*` | UI 文案/用户流程 | 社区用户/前端测试 | 代码与规则派生，需判定人工来源 | 可能与 docs 规则重复；需作为体验说明而非协议权威 |
| `interface-dev/GLOSSARY.md`、`UI-COPY-STANDARDS.md` | 术语/文案标准 | 前端作者 | 前端源仓；测试发布使用该仓发布 | 是否有必要维护产品专属词汇；正式协议术语应引用 docs Glossary |
| `interface-dev/docs/adr/*` | 技术决策 | 前端开发者 | 决策记录 | 检查状态：accepted/superseded |
| `interface-dev/docs/engineering/*`、角色指南 | 工程/Agent 协作 | 开发团队/Agent | 过程方法 | 量多，Matt Skills 产物可能过度复杂；使用频度、维护成本、权限风险需审查 |
| `interface-dev/CLAUDE.md`、`.github/copilot-instructions.md`、`AGENTS.md` | Agent 指引 | 工具 | 内容可能复制 | 是否能生成自同一最小源，避免规则漂移 |
| `interface-test/*` | 测试发布环境 | 本轮暂忽略 | 用户确认通过 interface-dev 发布 | 仅当发现测试发布专属文档时再检查 |
| 两仓 `e2e/README.md` | 测试操作 | QA/开发者 | 测试代码派生 | 入口和实际执行命令需核实 |

## Matt-Gov 与跨仓资料

| 路径组 | 初步类别 | 读者/用途 | 来源状态 | 疑点/后续核查 |
|---|---|---|---|---|
| `matt-gov/README.md`、`CONTEXT.md`、`docs/document-map.md` | 组织入口/上下文/全局地图 | 跨仓维护者/Agent | 多仓综合和人工维护 | 是否承担过多“权威地图”职能；当前是迁移治理还是长期架构 |
| `matt-gov/AGENTS.md`、`docs/agents/*` | Agent/协作规范 | Agent/维护者 | 方法技能产物与人工规则混合 | 最小必要规则、跨仓重复、工具专属内容与项目规范边界 |
| `docs/dev-standards.md`、事件/错误/命名规范 | 工程标准 | 合约开发者 | 需确认接受状态和执行门禁 | 多项是否确实统一适用，规范更新如何同步代码仓 |
| `docs/spec-writing-guide.md`、`specification-structure.md`、`review-guide.md` | 文档工程/审查方法 | 规格作者/审查者 | 流程规定 | 用户指出规格可能由实现生成；需重构“事实抽取”和“独立设计规格”两套模式 |
| `docs/acceptance.md`、migration/repositories 等 | 跨仓验收/迁移记录 | 维护者 | 迁移阶段产物 | 迁移完成后哪些继续有效、哪些归档 |
| `docs/adr/*`、`docs/specs/CHANGES-*`、drafts | 决策/历史规格 | 维护者 | 需分类 | 有效决策、待定草稿和迁移差异混放风险 |
| `matt-gov/.scratch/*`、`issues`、`ledger/worklog/*` | 工作跟踪/临时记录 | 内部 Agent/维护者 | 过程材料 | 清理/留档策略、对外可见性、已完结项是否仍有价值 |
| `matt-gov/review/*`（14 组） | 审查与证据 | 审查者/未来维护者 | 固定代码基线 | 这是可贵审计档案，需保留基线/处置；发现结论是否应链接到当前文档/测试 |
| `matt-gov/interfaces/README.md`、registry、naming baselines | 接口/错误目录及机器源数据 | 开发工具/维护者 | 自动生成/维护需核实 | 与代码仓接口、错误生成器的真实权威关系 |

## Reports 与文档外证据

| 路径 | 类别 | 后续核查 |
|---|---|---|
| `reports/airdrop-snapshot-verify/REPORT.md` | 可复现分析报告 | 固定运行脚本、输入哈希、快照版本；和 Core burn-history/公开页建立唯一来源关系 |

## 初盘的高优先级结构问题（待核验）

1. **规格的认知状态不清。** 同一目录可能同时包含代码现状、设计预期、测试断言和未决条款；需先明确各段的证据来源。
2. **多个“说明入口”叠加。** 公开 docs 首页/about、仓库 README、白皮书、Core/Action 专项页、CONTEXT 与 Matt 文档地图的目标读者可能重叠。
3. **前端仓文档近乎镜像。** 需理解两个仓库的交付和分支模型后再决定单一来源、生成副本或分别维护。
4. **Matt-Gov 资料混合生命周期。** 长期政策、开发标准、已完成迁移档案、临时 issue、审查证据与 Agent 技能流程共存；应按生命周期归类，而非整体清理。
5. **用户侧规则与前端体验边界。** UI 规格、前端文案、公开协议规则和合约行为规格需明确映射但不重复定义链上事实。
6. **精确引用与版本锚点。** 公开说明引用 main/latest 较多；当前未部署，但未来需在确认版本语义后处理；部署同步议题按用户要求暂缓。
7. **语言和读者层次。** 一些技术仓 README 将源码路径、依赖锁、编译工具链和维护说明全部置于首屏；需要区分快速概览与可展开的工程细节。

## 已完成的代表性来源审查

### Core Stake

- 代表文档：`core/docs/specs/04-stake.md`、`core/docs/specs/09-testing.md`；代表实现：`core/src/Stake.sol`；代表测试：`core/test/StakeInvariant.t.sol`、`Stake.t.sol`。
- 观察：规格详细描述治理权/加速份额轮次台账、申请解锁的清零时点、融合顺序、取整和不变量，还纳入事件载荷、错误优先级与编译器约束；验收页列出预期行为并链接实际测试。
- 初步判断：技术行为覆盖深入，但规则、实现约束、测试断言、ABI 事实和工程取舍混写一处。此形式利于工程复现和设计者找差异，可能不适合直接当普通成员规则说明，也需明确该具体条款来源于当前代码还是已确认目标。
- 证据：规格 §状态、§流动性质押、§治理权、§实现约束；测试矩阵明确称“行为以对应模块为准”，说明其当前更像行为/验收规格而非完全独立的规范性预期。

### Action GroupAction 验证

- 代表文档：`action/docs/specs/05-group-action-executor.md`；代表实现：`action/src/GroupActionVerify.sol`、`GroupActionStorage.sol`；代表测试：`action/test/GroupActionVerify.t.sol`。
- 观察：规格详述唯一当选验证者、平票保留领先者、押金/候选/回合状态、错误先后顺序、批量上限、扣罚公式和实现约束；测试文件验证相关状态转移。
- 初步判断：适合作为当前实现行为抽取；“验证者信任模型”是对代码机制的解释性判断，应与纯代码事实分层标注。它不能仅因写进规格就等于用户认可信任模型。

### 前端 UX 规格与双仓

- 代表文档：`interface-dev/docs/product/m0-ux-spec.md`；两个仓均称其为“当前界面与交互规格”，明确界面规则以本文件为准、实现能力依现役合约核对。
- `interface-dev` 与 `interface-test` HEAD 当前相同（`74821bb7edac5bedc649a844fae89638bac1cded`），同名产品与工程文档镜像；用户确认 `interface-test` 经 `interface-dev` 发布。
- 本次文档盘点因此以 `interface-dev` 为前端维护来源；除非出现测试环境专属规则或资料，不单独检查 `interface-test` 的文档。

### 规格撰写规范

- `matt-gov/docs/spec-writing-guide.md` 要求“实现者和测试者得到同一个、可验证的行为”，明确将模块规格称为“当前行为”，并规定测试页不另定义协议、待确认场景不得用实现反推预期。
- 这和用户现在确认的流程高度接近：行为抽取供设计者审阅差异。当前缺口主要是将该流程清楚用于协议设计者的审阅，而不是把已生成的密集规格误当最终公开规则。
- 该规范自身也是待重构对象；不得因为已写入 Matt-Gov 就默认长期采纳。

### Core 与 Action 白皮书

- **Core**：`core/docs/whitepaper-core.md` 具有独立的机制/经济论证结构（身份、时间、质押、费用销毁、提案、投票、铸币、代币树、激励相容、信任边界），但同时包含详细公式、精确轮次行为、边界/失败情形和当前实现接口说明。开头声明“用于设计背景与经济机制论证”，且指定规格、源码、测试为现行行为来源。
- **初步处理建议**：不应原样作为第二份规则真相。后续逐段审查哪些是不可替代的设计理由/机制假设，保留为经设计者确认的论证材料；把必须实现的精确行为留在规格/规则；过时或冗余细节删除或引用。需特别审查“激励相容”等看起来像形式论证的段落，区分数学结论、设计假设和观点。
- **Action**：`action/docs/DESIGN_WHITEPAPER.md` 正文目前是短导读，链接四篇（行动流程、链群行动、链群服务、LP 行动）参与者说明；明确面向行动参与者并以已实现规则为范围。文件实际角色更像“行动机制入口”，不是传统意义上独立论证型白皮书。
- **初步处理建议**：保留其读者导航价值，但考虑纳入 docs 的 Action 社区规则路径或改名为“行动机制概览”；四篇目标页逐一核对是否各自必要、是否与统一 Action 规则页重叠。暂不删除。

## 代表性审查暂时说明

以上是结构和来源观察，不是代码审计结果。尚未逐条用 AST、测试执行或全量规格-源码追踪证明正确性；也未据此提出实现 bug。当前未发现据此可直接确认的行为差异，需要由设计者审阅代码行为规格后指出目标差异。

## 下一步

- 以 Core 为首个模块，按 clean-room 流程从源码、测试和配置提炼行为；初稿完成后才对照既有规格。
- 前端以 `interface-dev` 为来源继续抽样；仅在出现测试环境特有文档时检查 `interface-test`。
- 完成仓库角色与跨仓职责矩阵后，再提交信息架构方案供设计者确认。
