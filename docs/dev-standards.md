# LOVE20BSC 合约开发规范

适用于 LOVE20BSC 的全部合约开发工作——**新合约开发与既有代码迁移都遵循本文件**。迁移专属的流程与约束见 [代码迁移规范](migration-standards.md)。

## 一、提交与推送

- 提交信息约定是**合约代码库**的硬性要求，适用于 `core`、`action`、`group-chat`、`libs`、`dex`、`periphery`、`tools`；前端、集成测试与兼容性夹具、文档、本地链编排等其它仓库不作硬性要求。
- 合约代码库的消息遵循 [Conventional Commits](https://www.conventionalcommits.org/)：`type(scope): description`，破坏性变更可用 `type(scope)!:`。
  - 语言：英文。
  - `type`：`feat` / `fix` / `refactor` / `test` / `docs` / `chore` / `ci` / `style` / `perf` / `build`。
  - `scope`：模块小写名（`mint`、`vote`、`phase`）。
  - `description`：祈使句、首字母小写、不加句号。
  - 自生效后新提交适用；历史提交不改写。
- 不用额外的样式提交、临时修复提交或 revert 提交污染历史；发现问题在对应提交完成前 amend。`style` 只用于无法并入其它改动的纯格式化；撤销自己的半成品用 amend，不用 `revert`。
- 已纳入 Git 的文件保留路径连续性；路径变化用 `git mv`，不要删除后重建。
- 文件同时有较大内容改动、导致 Git 无法按默认相似度识别重命名时：先单独提交只含 `git mv` 的重命名，再在下一提交改内容。该拆分只用于确有重命名识别需要的文件，不用于制造样式提交。
- 推送前先 `git log origin/main..main` 确认将发布的提交范围——快进推送会把本地积压的提交一并发布。历史被重写过的分支用 `git push --force-with-lease=<ref>:<重新 fetch 得到的完整 SHA>`，不用裸 `--force`。

## 二、审查证据

开始修改前说明：本步目标、涉及接口、明确不改的内容、验证方式。

提交前至少检查：

- 编译与已有测试通过；
- 成功、边界、失败回滚路径有测试或明确的最小验证；
- 合约接口变更已由项目负责人确认，本仓 `src/interfaces/` 中的声明与 ABI 一致。拆库时另核对各库的职责和调用方。
- 核对提交只含本步内容，验证结果对应这份改动。已有的无关改动可以留在工作区，但不得夹带进本步提交；迁移提交同样适用这一条，不另设更严格的工作树要求（见[迁移规范](migration-standards.md#六迁移期的审查证据)）。

不得把"能编译"当作完成。

审计报告、复核记录和一次性分析属于工作区产物，不进业务仓库：需要留存时归档到工作区的 `.scratch/`，仓库里只保留可复跑的测试、脚本和长期有效的规范文档。

## 三、技术基线

### 3.1 工具链

- **Solidity `0.8.37`**；自有合约、接口、测试用精确 pragma `=0.8.37`。
- **Foundry `1.8.1`+**，`foundry.toml` 显式 `evm_version = "osaka"`。显式锁定 EVM 目标以防未来默认变化；部署前仍需在目标 BSC 网络与测试环境验证。
- **不使用 `via_ir`**：显著增加编译时间、影响调试、与覆盖率工具不兼容；标准优化器（`optimizer = true` + `optimizer_runs = 200`）已足够。合约与测试必须在标准编译模式下通过；遇"Stack too deep"优先重构（拆函数、减局部变量、用 struct），不得靠 IR 绕过。

### 3.2 依赖管理

- **单链依赖**：每仓只声明直接上游的生产子模块（如 `core` 依赖 `libs`/OpenZeppelin，`action` 依赖 `core`，`group-chat` 依赖 `action`）；`forge-std` 作为测试与脚本工具链各仓直接声明。不得重复引入传递依赖；`remappings.txt` 仍列出实际 import 所需的传递别名。
- **导入约定**：跨仓 import 统一 `@` 前缀（如 `@core/interfaces/...`、`@libs/...`、`@openzeppelin/contracts/...`、`@forge-std/...`），本地相对导入不加；别名指向包的源码入口。`@forge-std/` 是本地约定，与 Foundry 示例写法不同。
- **显式 remappings**：各仓提交 `remappings.txt`，`foundry.toml` 设 `auto_detect_remappings = false`；别名只追加不重指，每条必须有实际 import 命中。不得与同路径 vendored OZ 源码并存。
- **版本凭证**：子模块 gitlink 与 `foundry.lock` 是唯一版本凭证且必须一致；lock 只记录直接子模块，传递版本由上游 commit 固定。具体版本不在文档登记；部署记录保存实际 commit 与字节码 hash。
- **gitlink 与 lock 必须同一提交更新**（2026-11-17 踩过）：只 bump gitlink 不改 `foundry.lock`，`forge build --locked` 立即失败（`foundry.lock does not match installed dependencies`），各仓自己的检查脚本（如 `action/script/events/check-events.py`）也随之红。
- **升级**：被依赖方先推送；消费方 fetch/checkout 后同步 gitlink 与 lock，并跑完整 `forge build` 与测试，不得只用“编译通过”当兼容性证明。升级单独提交，不用 `forge update <path>`；外部库主版本变化还须记录行为差异，上游 `lib/` 布局变化必须同步下游 remappings。
- **升级波及面必须一次走完**（按顺序，缺一步就有人 CI 红）：① 被依赖方推送 → ② 直接消费方（gitlink + `foundry.lock`，同一提交）→ ③ 间接消费方（如 `group-chat` 的 `lib/action` 与它的 lock）→ ④ `anvil` 的 `siblings.lock`（`make pin-lock` 会拒绝被依赖方工作树为脏；之后 `make pin` + `PINNED=1` bootstrap 验证）→ ⑤ `interface-dev-dsh` 的 ABI manifest（`pnpm sync:anvil` 刷 provenance，`pnpm abis:check` 复核无 `HEAD moved` 提示）。
- **双版本**：默认不并行保留；确需并行时用新别名（如 `@libs-v2/`）并隔离源码。

### 3.3 单合约 24KB 拆分

EIP-170 限制部署字节码 ≤ 24,576 字节。超过时：

- 按**业务模块**把实现体拆进 `public` 库（经 DELEGATECALL 执行，库自身同受上限），保留原合约的地址、ABI 与状态。
- 不得靠删减已定稿 ABI 或调整 `optimizer_runs` 绕过。
- 库函数直接接收 `storage` 指针读写调用方状态：**状态集中在一个根 Layout struct**，库函数只收该 struct 的 storage 指针 + 业务参数；状态增减不改库函数签名。
- 拆分边界：
  - 业务模块各自成库；
  - **会被其他合约链上调用的接口，实现留在主合约**（跨库固定开销会让一次读取翻倍）；
  - 只被钱包/前端读取的查询随业务库走（经 `eth_call` 不计 gas）。
- 库调用不得出现在循环体内。
- 含业务语义的库放业务仓 `src/`；无业务语义的通用库按「复用优先」放 `libs`。
- `forge build --sizes` 上限纳入实现门禁。

GroupAction 的外部合约、业务库和状态归属见 [模块规格中的存储与执行模块](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md#存储与执行模块)。部署尺寸由代码仓的构建门禁验证。

## 四、接口规范

适用于 core 与各扩展层接口的新增、改名成员。

### 4.1 接口文件与声明

- 自有函数、事件和错误的 ABI 唯一来源是**本代码库的 `src/interfaces/`**；不在其他仓库或文档里维护副本，避免两处漂移。
- **事件统一声明在 `I<Name>Events` 子接口**；`I<Name>Errors` 子接口按需拆分，两者相对顺序自定。
- 标准依赖接口属于独立的继承边界：标准 API 由目标依赖（如 OZ）提供，不在本代码库重复声明；接口可用 `is` 继承同一标准依赖接口补齐标准 API，该继承不视为自有声明。
- **接口文件不写 NatSpec**：`interfaces/` 只声明 ABI，语义、校验顺序、返回值约定和分页语义写在模块规格与对账文档里；接口体保持连续声明，不用 `///`、不用空行划注释块（`ILaunch`、`IMint`、`IPhase`、`IStake`、`IVote` 均无注释）。仅当信息落不进规格时才留一行 `@dev`，如 `ILOVE20Token`/`IMemberNFT` 标注"实现继承 OpenZeppelin 的 ERC20 / ERC721Enumerable"，供 ABI 对账区分自有声明与完整 ABI。空行只用于语义分组（分隔函数与内联 `error`、写操作与配置 getter）。

### 4.2 事件设计

作为接口 Review 的核对项。

- **每个外部可调用的状态变更函数都应有对应事件**：链下只能从事件流观测状态变更，写函数无事件就不可索引。只读函数不要求事件；确无观测价值的写函数（如 `init`）为例外，须在对账文档写明理由。
- **事件名用完成时态**：陈述已发生的变更，用过去式（`GroupActionJoined`、`StakeWithdrawn`、`VerifierLocked`），不用动词原形或动名词。
- **对称操作用对称事件名**：互为逆操作的写函数共用同一词干——一侧 `xxxAdded`，另一侧应为 `xxxRemoved`/`xxxDeleted`，不得一侧 `Added`、另一侧改用其他词干（如 `Revoked`）。

### 4.3 集合读取函数

**先定形态，再定名字。**

**1. 只有有界集合才提供全量读取。**

- 有界：规模由常量或固定配置决定（社区总数、管理组名单）。
- 无界：规模由外部输入决定（成员数、提案数、推举记录数、消息数）——只给分页。
- 同一集合不同时给全量与分页两版；全量那条在规模变大后会耗尽调用方 gas，进了 ABI 又删不掉。

**2. 分页只回定长数据。** 页内成员由别人决定，只有每项定长，一页体量才随 `limit` 增长。

| 页内成员                             | 分页返回                                                    |
| -------------------------------- | ------------------------------------------------------- |
| 全部定长（`uint256`/`address`/`bool`） | 直接回记录本体（`submitInfos`）                                  |
| 含变长成员（`string`、`bytes`、动态数组）     | 只回 id，本体另设按 id 批量（`proposalIds` + `proposalInfosByProposalIds`） |

分页若回含 `string`/`bytes` 的结构体，一条大记录就能把整页顶过调用方 gas 上限，且跳不过去——只能反复调小 `limit` 试探。

**3. 分页签名固定。** `(uint256 offset, uint256 limit, bool reverse)` → `(列表, 真实总数)`；参数顺序「作用域键（含 `round`）→ offset → limit → reverse」。语义同 `IPhase.observations`：

- 越界返回空数组与真实总数、不回滚；
- `limit` 超剩余按剩余返回；
- `reverse` 从新到旧。

不另设计数入口，只取总数传 `limit = 0`。

**4. `reverse` 的语义随存储序而定。** 分页只承诺「逆序遍历当前存储顺序」，不承诺该顺序等于插入顺序。用 swap-and-pop 删除（末位搬到被删位置）的集合，同一集合、同一 `offset` 的返回内容**不保证跨调用稳定**，`reverse` 也不等于「新到旧」。这类集合必须在模块规格里明写该契约，并写明调用方不得跨调用缓存 `offset`、不得按「先拉首页再增量补页」拼接。只有追加写入、从不删除的集合才能声明「`reverse` 即插入逆序」。稳定顺序需额外索引或墓碑存储，属模块级取舍，本原则不统一规定。

**5. 命名 = 载荷 + 条件。**

`By<Key>` 的 Key 必须与入参同名，`Count` 必须在末尾，自有公开函数名不用 `Of` 词段。命名语法与示例见[命名标准 §七](naming-standards.md#七读函数的载荷键与聚合)。

- 裸集合名只用于元素本身是实体地址的数组（地址即标识，名称/符号由该地址自己的合约提供；`Ids`/`Infos` 在此不承担区分作用，加了反而混淆）。元素是整数标识或记录时必须带后缀。
- **是否分页不进名字**——由入参 `(offset, limit, reverse)` 决定，不加 `Paginated`/`Paged`/`Page`/`List`，也不为同一集合另设无窗口重载。
- 作用域键（`tokenAddress`、`groupId`）是定位不是筛选，不进名字。

**6. 集合只留一条完整读取路径**（分页或按 id 批量）。按键取单值的函数是叠加其上的，仅在以下情况才留：

| 理由                                | 例                                                   |
| --------------------------------- | --------------------------------------------------- |
| 用的是集合定位键之外的新键，否则只能扫全表             | `tokenAddressBySymbol`                              |
| 该键上还没有能取值的入口                      | `submitterIdByProposalId`                           |
| 该键已有取值入口，但取回整条记录的代价与调用方实际所需字段不成比例 | `proposalExecutor`（Vote 每笔只取 `executor` 与 `executorMode`） |

第三种必须**先量后加**：写进接口前用最小 mock 测出两条读法的差额，确认省下的开销与该入口自身的写入开销同量级（`Vote` 上实测每笔 3 万～9 万 gas，随 Proposal 正文大小增长），而不是拿"少读几个字段"当理由。省下若只有几十 gas 级，仍按前两种情况判定。差额与测量方式随接口变更一并入库。

存在性布尔与取值是两个不同的值，同键并存不算重复（`isNameUsed` 与 `idOf`、`isSubmitted` 与 `submitterIdByProposalId`）；真正的重复是同一把键、同一个值再暴露一次。**删除一个入口前，先确认它所依赖的另一个入口在同一批变更后仍成立。**

读一条传单元素数组，不另设单条入口——否则是集合的第二条路径，还会造出只差一个字母、返回值却是两种东西的近名对（旧 `proposal()` 与 `proposals()`）。第 6 条「先量后加」是例外：它不为同一集合开第二条读取路径，只是把高频调用方只需的字段单独取值。

**7. 按显式 ID 数组的批量入口（`By<Key>Ids`）三条要求：**

- **下标对齐**：返回数组长度等于入参长度，第 `i` 项对应第 `i` 个 id；不做「只回存在的那几条」，否则调用方无从得知缺哪个。
- **无效即整笔回滚、不补空**：任何 id 不可用就回滚（`proposalInfosByProposalIds` 给 `ProposalNotFound`）。这条只管数组——标量没有位置语义，`proposalIdBySubmitterId` 与 `submitterIdByProposalId` 回 `0` 表示「本轮未推举」是合法的。
- **只读且不写状态的不设长度上限**：上限是为防「调用方传大数组、让合约替它在本笔里干活」的 gas 转嫁；只读没有这条路径，超限只是调用方自己 out-of-gas，上限由区块 gas 自然给出。决定成本的是单条体量而非条数——`proposalInfosByProposalIds` 回含可能较大的 `title`/`details`/`creationData`（各有上限）的记录，所以能按 id 批量读、却不能进分页。写状态或成本会落在第三方的批量不适用本豁免，必须有明确上限并写明来源。
- **Provider 额度写批量例外。** [`GroupActionExecutor.addProviderQuota` / `removeProviderQuota`](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md#实现约束) 保留调用方自定的批次大小，不设协议固定上限。批次列表和交易 gas 预算由调用者决定，任一项失败时整笔交易回滚，调用者可缩小输入后重试。该批次长度不会成为第三方必须完整遍历或完成的后续流程。该例外仅覆盖这两个授权的外层入口，不影响 Core 与其他模块的写批量规则。

审查时按本节核对，并在报告里写明该集合的**有界性判据**与**页内成员是否定长**。

## 五、实现规范

### 5.1 声明与格式

- 多参数声明一律每行一个参数（含 `init`、`join` 这类短签名；`error` 声明同此，零/单参数保持单行）；
- 超长继承子句按仓库现有拆分接口的写法换行；
- 内部成员收在文件末尾；
- 新增成员就近插入语义邻居；
- 为此增加的行数可以接受；
- 事件声明与发射写法一致：`event E(` 与 `);` 各自成行，每个参数独占一行，单字段事件同样拆行（`emit` 侧见下条）；
- 事件一律以具名参数（kv）形式发射：`emit E({field: value})`，禁止位置参数（含测试与 mock）；每个参数独占一行（`emit E({` 与 `});` 各自成行）；键名与顺序规则见 [`event-standards.md`](event-standards.md) §6.1、§6.11；`dex` 上游源码除外（§9）。
- 格式不以 `forge fmt` 为基准：其默认风格（短参数表折行、`,)` 不加空格）与本规范相反，仓库无 `[fmt]` 配置，`forge fmt --check` 不作为门禁；以本规范与就近代码为准。

### 5.2 命名与状态

函数、参数、返回值、状态变量、结构体与枚举的命名细则见 [`naming-standards.md`](naming-standards.md)；本节只保留状态可见性与精度刻度两类约束。

- 由构造函数或 `init` 固定、且只有一个写入口的配置：状态变量本身用大写 `public` 命名、直接提供同名自动 getter；不得用小写状态变量再额外包装大写 getter。带参数的查询不是冻结值，用 camelCase（见 naming-standards §3.1）。
- 带键账本优先用 `internal` 状态和显式 getter，使对外读取独立于存储布局。`public` 映射可以用具名键生成 getter，值名按接口的返回字段决定。两种写法都要核对编译生成的 ABI，确保函数名、参数名和返回形态与冻结接口逐字段一致。
- `init` 与构造函数的参数名与对应 getter、参数表一致；状态变量按 naming-standards §八 大写或在 `_` 命名空间，参数不带 `_` 后缀。
- 错误名、参数与 selector 不轻改；只有无法表达语义、产生歧义或造成安全问题时才修改。
- Core 统一使用 `Proposal`；Action 层对已绑定 Executor 的 Proposal ID 统一以 Action ID 称呼——通用别名 `actionId`，带业务前缀时用 `<业务名>ActionId`（如服务提案的 `serviceActionId`）。`IProposalExecutor` 回调参数仍使用 `proposalId`。
- 按成员身份筛选的接口统一用 `ByMemberId`，不再用 `ByAccount`。
- **汇总总量用 `total*`，不用 `global*`，不限定社区范围**。`total` 表明查询结果是多个数值的加总，可以按社区、链群、行动、成员或角色筛选。例如 `totalActionFinalScore` 汇总单个行动的分数，`totalGeneratedActionRewardByGroupId` 汇总某链群跨行动的激励，`totalGeneratedActionRewardByVerifierId` 汇总某验证者跨行动的激励。应按实际加总对象判断，不要只因参数含 Action ID 或 Proposal ID 就省略 `total`。需要按轮记录累计增减时，用 `total*Added` / `total*Removed` 区分流量与当前存量。LP 账本仍区分 `lastFeeLp` / `lastWithdrawableLp` 存储基准、`totalStake()` 返回的查询时现值和事件里的后置总账，不强行同名。
- **比例参数统一 `1e18` 精度**：以 `1e18` 表示 100%；纯比值（如 `withdrawable : fee`）以 `1e18` 表示 1:1。命名用 `*_RATIO` / `*_THRESHOLD`；不得再用千分比、百分比、万分比等刻度。阈值比较一律交叉相乘（如 `a * 1e18 >= b * threshold`），避免先除后比引入截断；当交叉相乘可能溢出时，改用 `Math.mulDiv` 计算 `ceil` 门槛后再比较（数学等价）。历史 `*_PER_THOUSAND` 属旧命名，随该模块下一次接口变更改为 `*_RATIO` 并重定标，不为改名单开提交；新接口不得沿用。
- **除数不是比例**：手续费结算分母、身份费用除数等「分母」参数按语义命名，保持整数分母，不折算成 `1e18`。判断标准是语义（是否为比值或占比），不是它在公式里是否位于分母位置。
- **基类用 `<X>Base` 后缀**：`ExecutorBase`、`CompatBase`、`LpExecutorTestBase`／`GroupActionExecutorTestBase`／`GroupServiceTestBase`、`ManagerBase`／`TokenManagerBase`／`TokenScopeManagerBase`（接口随之 `I<X>Base`，错误子面 `I<X>BaseErrors`）。读作「X 的基类」；`Base<X>` 会读成「基础的 X」，不采用。迁移模块同样按此改名：规格的「核对来源」继续写旧仓路径（前缀「旧」），不改写成旧仓里的新名。

#### 5.2.1 身份错误（groupId / memberId）

`groupId` 与 `memberId` 是同一 MemberNFT 标识的不同角色。

- **一主体一义**：同一 selector 不得表示两种主体或两种条件。
- **分层**：身份不存在、未激活、资格不满足是三种不同失败，不得互相替代；不要求身份存在的入口必须在模块规格说明其未知 ID 行为。
- **一名一义**：一种条件只保留一个名字。跨仓允许角色别名，但必须全仓统一登记，不能一个仓一个名字。错误名描述失败的客观状态，不用 `Only*` 表达访问规则，不用 `Invalid*` 笼统代替零值或不存在。
- **载荷**：要求身份存在的入口，错误带主体 ID；批量错误带失败元素 ID。零值按不存在处理，不新增按模块的零值身份错误；模块规格明确把 `0` 作为撤销/未设置哨兵的入口除外。
- **读一致**：谓词查询（`is*`、`can*`、`has*`）与成员记录读（`joinInfo`）对缺失成员返回 false/0/空；记录/枚举查询的缺失行为按模块规格统一，同一查询族不得一半回滚一半返回空。同一条件不得因读/写入口不同而回不同错误。

具体签名、载荷模板与命名清单见 [`error-standards.md`](error-standards.md)，不在本规范展开。

#### 5.2.2 错误与回滚（通用）

错误是公开 ABI。每个合约/模块自己拥有错误；规范不维护中心错误表，也不存在“新增合约要改老文件”的扩展点。

- **本地所有权**：每个合约/模块在自己的本地接口文件中声明 `I<Name>Errors`（通常是 `src/interfaces/I<Name>Errors.sol`，也可与主接口同文件）；实现文件不声明错误；不得从其他仓导入错误定义。新增合约只新增文件，不改任何既有错误声明。
- **一条件一错误**：一个 selector 只对应一个条件、一个主体；禁止别名与重载。具体错误名优先于通用字段码，不使用中心 `Field`/错误枚举。
- **命名**：具体、可读，按 `<Subject><State>` / `Zero<Field>` / `Invalid<Field>` / `<Subject>Exceeded` / `Too<Size>` / `Insufficient*` / `Not<Role>Owner|Operator` / `Already<State>` / `*NotContract` / `*Unavailable` / `*Rejected`。数值上限统一 `*Exceeded`；禁止 `Exceeds...` 前缀、`Exceed<Verb>` 动词式名和 `*LimitReached`；尺寸类统一 `Too<Size>`。合约内必填依赖（`init` 或构造函数入参）只保留 `*NotContract(address)`；core 的构造函数注入后不再校验依赖代码，`DependencyNotContract` 已删除，`Zero<Field>` 仅用于非合约参数。部署检查和构造函数的校验分工见 §5.7。新增错误禁用 `Only*`、`Must*`、`Cannot*`；`Invalid*` 只用于值本身非法。
- **载荷**：主体键在前，条件值在后；上限带 `actual/limit`，额度带 `required/available`，外部失败带 `source`；批量带失败元素键或索引；固定大小，禁止字符串与动态数组。
- **回滚**：禁止裸 `require`、`revert()`、`revert("...")`；`assert` 只用于不可达不变量（L0 Panic，不进错误目录）。
- **默认顺序**为鉴权 → 参数 → 存在性 → 状态/资格 → 账本/交互。身份解析属于鉴权的一部分。各入口按[错误规范](error-standards.md#五失败契约)记录的顺序先命中先回滚。鉴权前不得泄露激活、配置或资格。
- **写语义**遵循[错误规范 §六](error-standards.md#六写语义)的 Set 和 Transition 规则。兼容性例外由模块规格登记。批量入口须原子执行，no-op 在校验通过后判定。
- **外部边界**：协议固定依赖按读一致处理预期缺失、意外失败 rethrow；用户配置/绑定依赖以“有代码”为条件，零地址不单独成错误，失败带 `source`；调用方任意输入失败归 invalid。固定依赖禁止宽泛 catch；只转译预期 selector，其余 rethrow。不可信输入（插件、外部规则源、任意加入代币）的宽泛 catch 例外与登记要求见 [`error-standards.md` §七](error-standards.md)。事件中的外部错误数据必须有界。
- **ABI**：标准错误由产生者接口/合约拥有；上层透传不重复继承，只在失败契约登记来源 ABI；白名单例外需逐项审查。错误签名是公开 API，major 内不变；不保留 deprecated、别名或死声明。错误 selector 不得作为业务返回值。
- **测试与目录**：每个可达错误有 selector + 载荷断言；每个多条件入口有优先级测试；批量有元素定位测试。错误目录由扫描 `src/interfaces` 与实现生成，不是中心源文件；新增合约自动进入目录。

新增合约流程：新增 `I<Name>Errors.sol` + 实现 + 测试 → 跑错误目录/检查器；不改任何既有错误文件。相同条件可在本地重复声明（selector 相同），目录按签名归组；不要求抽到共享文件。详细规则、载荷模板、外部边界矩阵与测试矩阵见 [`error-standards.md`](error-standards.md)。

### 5.3 注释

- **代码默认不写注释**：命名即文档，代码能表达的不写注释；语义、不变式与返回约定写在模块规格与对账文档。
- 两个例外：
  1. 映射的键含义无法由类型与命名自解释时（单层、多层皆然），用注释逐层写明；
  2. **承重不变式**——被破坏时不回滚、而是给出静默错误结果所依赖的假设（例：位置化「已验证」推导要求成员集合只在加入轮写入、验证固定跑 `phase−2`），就近写在它约束的代码处，因为改这段代码的人未必读规格。**统一以 `Load-bearing:` 起头**，让这类注释可被检索、清理时能逐条核对。标签不是判据：按**内容**判，破坏后是编译失败或 revert 的（如栈压力约束）不属于例外，去掉标签；标了但内容已由规格逐字覆盖的，可以删。
- 设计理由、取舍与政策写规格，不属例外。`forge-lint` 抑制指令不属于注释，按需保留。

### 5.4 依赖注入（构造期绑定）

- 一律不设调用者限制；合约不保存部署者地址，也不授予部署者特权。优先使用构造函数注入（core 七个合约与 action 的 `LpExecutor`、`GroupActionExecutor`、`GroupServiceExecutor` 均已构造化，协议内无 `init`、无 `initialized`/`AlreadyInitialized`）。
- 部署是否成功由发布前 check 脚本核对实际绑定结果判定，任何不一致即重新部署；不能把"部署后立即初始化"当作防抢跑保证。
- **绑定是否完成只在部署阶段校验**。check 脚本逐项核对实际绑定与派生结果，包括依赖代码、配置和关键状态。不一致时重新部署。运行期把部署时固定的依赖视为已完成绑定，调用方入参和可选配置仍按业务规则校验。
- **参数尽可能少**。依赖已经部署且能从 getter 派生配置时，构造函数可以读取一次并保存结果。模块规格记录依赖顺序和读取用途，部署脚本核对绑定及派生结果。三个 Action Executor 都从 `Mint` 派生 Core 依赖，`LpExecutor` 另从 `Stake` 派生 Pair Factory，`GroupServiceExecutor` 只接收来源 `GroupActionExecutor` 并从其 `MINT_ADDRESS()` 派生其余依赖。`AirdropDistributor` 读取已部署的 `Phase`，校验首币指定的领取起始轮不早于 `max(1, currentPhase())`。
- **预测地址只用于绑定**。构造期不得调用尚未部署的依赖。需要前向引用时，部署脚本预测地址并在依赖部署后核对。已部署的第三方工厂交互和构造期创建子合约按各模块规格登记。Core 的部署顺序和前向引用见[通用规则](https://github.com/LOVE20BSC/core/blob/main/docs/specs/01-common-rules.md#部署与安全)。

### 5.5 调用者校验

**写函数的调用者校验一律写成 modifier，只判「谁可以调」。** 默认作为入口第一道判定。

- 默认顺序为鉴权 → 参数 → 存在性 → 业务 → 账本。入口需要例外时，按[错误规范](error-standards.md#五失败契约)记录顺序和理由。鉴权前的判定不得暴露受限状态。
- modifier 定义在合约自身，或它继承的**唯一**抽象基类里：同一鉴权面被多个合约共用时只在基类写一次，不在各派生合约留副本（Solidity 不能跨文件引用 modifier）。**仅为消除 modifier 副本不新建基类** —— 基类必须同时承载该鉴权面的其余成员（入口函数、轮次 getter 等）；十来行的判定留在原处，就近可读优先。无论写在哪，都必须自己判调用者（`msg.sender` 或 `_is*` 谓词）、有 revert、以 `_;` 收尾，由 `script/check_caller_auth.py` 校验；错误名按各合约自己的 `I<Name>Errors` 取，允许不同。
- **实现体进库（`delegatecall`）时，modifier 可以定义在该库**，但模块规格必须列出「入口 → 鉴权主体」映射表：库单独被调用不提供鉴权（Solidity 的库自地址守卫只挡直接 `CALL`），主体语义只能由规格表达，评审按表核对。`script/check_caller_auth.py` 覆盖库文件、校验 modifier 形状，并要求库内每个 `modifier only*` 至少被本文件的一个入口使用；映射表本身不自动校验。
- 一个 modifier 只判一件事；revert 用 `I<Name>Errors` 已声明的自定义错误。
- 只做判定：不写状态、不发起改变状态的外部调用；鉴权所需的只读查询（`ownerOf`、`isAdminId`、`proposalExecutor` 等）允许，且只能用于判定。接收方回调（`onERC721Received`）不属于调用者鉴权，脚本按名称豁免。
- modifier 形参占栈：参数多的函数若因此 stack too deep，把函数体拆进私有 `_<name>(...)`，外部函数只留 modifier + 转调（`GroupActionJoin`、`GroupServicePartners` 已如此处理），不得改用 `via_ir` 或退回函数体内联判定。
- 多个 modifier 时 `nonReentrant` 必须最左（`non-reentrant-not-first` 强制），鉴权紧随其后。
- 判定值函数体还要用（owner 快照、事件）时仍写 modifier，函数体再读一次；多分支判定可委托给 `_is<X>()` 布尔谓词（`_isOperator`、`_isBoundExecutor`），错误仍在 modifier 里抛。业务状态校验（如 `activated`）不进鉴权判定，作为函数体首条紧跟其后。
- 无调用者限制的写函数在规格里写明，不靠「没挂 modifier」隐式表达。只读函数不适用；`init` 见 5.4。
- **判定里含 `msg.sender`、但属于业务校验而非鉴权的**：`script/check_caller_auth.py` 会把它当作调用者校验报错。两者必须区分——鉴权判「谁可以调」，业务校验判「入参是否合法」，后者不拦调用者。这类函数须以 `_is*` 谓词承载 `msg.sender` 部分；若因要与入参同处一次判定而无法拆出，则在 `check_caller_auth.py` 的 `BUSINESS_CALLER_CHECKS` 登记，条目必须写明**具体业务规则**与**为什么不能搬进 modifier**，且只豁免该一个函数（不豁免文件）。现登记：`core/src/Stake.sol:_checkPromisedWaitingPhasesNotRewritten`（等待期改写规则：判据同时依赖调用者与成员仓位，任何地址都可调用 `stakeLiquidity` / `stakeBoost`，本函数不构成入口限制）。规则若改动须同步更新该条目。

### 5.6 复用

- 动手前先检查目标仓库已固定的依赖与 LOVE20BSC 共享库；已有实现满足语义时直接复用并固定版本，不得重复复制。
- **不含业务逻辑、可跨仓库复用的实现一律放入 `LOVE20BSC/libs`**；只有含业务语义、不具跨仓库复用价值的实现才留在业务仓库，并在对账中写明理由。
- 新增或修改共享库必须先在 `libs` 提交并推送，再同步各消费仓库的 gitlink 与 `foundry.lock`。

### 5.7 校验分层

按失效时机决定校验位置：部署期静态配置下沉到部署脚本，运行期业务判断留在合约，源码级约束交给测试/CI。

- **部署期静态不变量**包括构造参数、固定依赖配置、不可变地址关系、依赖代码和地址记录一致性。Solidity 部署脚本在广播前校验构造参数和已部署依赖，在相关合约部署后核对预测地址及实际绑定。shell 负责流程编排，`2x` check 独立复核部署结果。
- **运行期业务不变量**：调用方入参、状态依赖、权限/资格/额度/内容/存在性。必须留在合约；部署脚本看不到未来调用，不能代替。
- **源码级不变量**：类型码/枚举范围、接口一致性、抽象实现非空。由测试或 CI 覆盖，不写运行时分支。

约束：

- 每项静态不变量在部署脚本有对应检查，并在模块规格登记校验位置。构造函数需要校验数值才能初始化有效状态时，规格同时登记该校验及其理由。
- 部署脚本是静态配置校验的信任边界，仅适用于协议自控部署；手工或第三方绕过脚本的部署不受保护。若将来出现 permissionless 部署路径，静态不变量必须回到合约或工厂内。
- 目标是职责清晰，不以减码为主要理由；24KB 有余量时，运行期输入/状态检查不得因减码删除。
- 模块规格分别列出部署期、运行期、源码级不变量；部署 README 与参数文件同步。与 5.4 的“初始化只在部署阶段校验”同向；Solidity 脚本与 shell 的内部分工见 6.3。

## 六、部署脚本组织

统一结构（示例见 `action/`）：

```
script/
├── deploy/                        # 部署脚本实现
│   ├── one_click_deploy.sh        # 一键部署入口（集合冻结时才设，纯编排）
│   ├── one_click_deploy_<x>.sh    # 按模块的独立入口（集合未冻结时唯一入口）
│   ├── 11_deploy.sh               # 合约部署与初始化（自载入部署输入）
│   ├── 21_check.sh                # 部署与初始化正确性校验（自载入校验文件）
│   ├── 31_verify.sh               # 合约开源验证（自载入网络与地址文件）
│   ├── Deploy<Xxx>.s.sol          # Foundry 部署、初始化与部署期校验
│   ├── Check<Xxx>.s.sol           # 可选：21_check 调用的只读绑定检查
│   └── params.sh                  # 参数载入器：词法展开、继承值清扫、必填键断言
└── network/
    ├── anvil31337_dev/            # 本地 anvil · dev
    └── <链名><链id>_<部署类型>/    # 其它网络按需新建，见 6.2
```

### 6.1 deploy 脚本

- **`one_click_deploy.sh` 按「已部署合约集合是否冻结」判定**，不再无条件必需：
  - **集合冻结**（迁移验收完成、后续只修 bug 不新增合约）→ 允许全仓统一 `one_click_deploy.sh`，一键部署本代码库的全部合约；即便允许，后续真的新增合约/模块时仍另加 `one_click_deploy_<x>.sh`（只部署该部分）作为逃生口。
  - **集合未冻结 / 按设计会持续新增独立合约** → 只按模块给 `one_click_deploy_<x>.sh`，**不设全仓入口**。理由：统一入口要么重复部署先前已部署的合约，要么无法覆盖后来新增的合约，两种结果都是错的。
  - 判据与各仓结论的出处见 [ADR 2026-11-13](adr/2026-11-13-periphery-hub-single-token-staking.md)；`periphery`、`tools` 属未冻结一类，`core`、`action`、`group-chat`、`dex` 的结论由各自验收给出，不按名单预先钉死。
- **步骤脚本只做自己那一步、互不调用**（`11_deploy.sh` 不得调用 `21_check.sh`）；顺序编排与失败处理（如校验失败不得覆盖上次已保存的地址）只放在 `one_click_deploy.sh` 一类入口脚本里。
- **步骤脚本自包含**：统一 `<step>.sh <network>` 一种调用形态，网络目录校验、配置存在性检查、文件载入、链 ID 核对都在步骤内完成；不依赖调用方预载环境，也没有文件互相 source。入口脚本不 source 任何文件，只做编排。共享 `00_init.sh` 一类的环境初始化文件不再单设，其职责并入 `11_deploy.sh`。
- **参数载入器只有 `params.sh` 一份**：每个步骤 `source` 它，由它提供三件事——`params_load`（`1e17`/`1_000_000` 的词法展开）、`params_unset_all`（按文件里出现的键清掉调用方继承值）、`params_require_keys` / `params_require_values`（按文件断言必填键）。`core`、`action`、`group-chat`、`dex`、`tools`、`periphery` 六仓各持一份**逐字节相同**的副本：每仓都要能独立部署，文件无法共享，改动须一次改六处，并由仓内回归测试用 sha256 钉住，漂移即失败。
- **步骤编号**：deploy 步骤以 `1` 开头、check 以 `2` 开头、verify 以 `3` 开头，第二位为模块序号——`1x` 部署、`2x` 校验、`3x` 验证同属模块 `x`（如 `dex`：WETH 模块 `11_deploy_weth`/`21_check_weth`/`31_verify_weth`，UniswapV2 模块 `12_deploy_uniswapv2`/`22_check_uniswapv2`/`32_verify`；单模块仓库即 `11`/`21`/`31`）。无可验证合约的模块不设 verify 步骤。
- 新增合约/模块 = 一套自包含脚本（`one_click_deploy_<x>.sh` + 自己的步骤脚本 + 自己的参数文件），各模块的部署输入互不要求存在——部署模块 A 不会因模块 B 的参数缺失或变动而失败。
- **账户签名统一走 keystore**：`.account` 是必需文件，提供 `KEYSTORE_ACCOUNT` 与 `ACCOUNT_ADDRESS`；不按链 ID 提供 `--unlocked` 回退，本地链与公共网络同一签名路径。
- **keystore 密码口径**：`KEYSTORE_PASSWORD` 非空时直接用于解锁，部署全程无交互；留空或未配时由 macOS `osascript` 弹窗读取（全程仅一次）；非 macOS 环境没有 `osascript`，必须预设 `KEYSTORE_PASSWORD`，脚本在缺失时明确报错，不静默退出。**入口脚本不继承调用方环境变量里的密码**：`one_click_deploy*.sh` 先重置 `KEYSTORE_PASSWORD` 再读 `.account`、最后才交互，避免上次运行的残留值被静默复用；因此 `KEYSTORE_PASSWORD=xxx ./one_click_deploy.sh <net>` 不生效（按模块入口同理），非交互场景请把密码写进 `.account`。
- **密码不得进入进程参数**：`forge script --password` 会把明文放进 `/proc/<pid>/cmdline`（权限 0444，本机所有用户可读）；改用 `--password-file` 指向权限 600 的临时文件，广播结束或脚本退出时删除。环境变量（`/proc/<pid>/environ`，0400）只对同一用户可读，而 `.account` 本身就是明文密码、同一用户已能直接读取，因此作为环境变量传递不增加泄露面。部署回归测试须断言 `--password` 不出现在 forge 参数里。
- **被依赖方地址由 `.s.sol` 在广播前校验**：从配置文件读入的被依赖方地址（如 `FACTORY_ADDRESS`/`ROUTER_ADDRESS`、`MINT_ADDRESS`/`STAKE_ADDRESS`、已配置的 `WETH_ADDRESS`）由 `Deploy<X>.s.sol` 在 `startBroadcast()` 前校验代码与地址关系；脚本内派生的值（如 `Router.WETH()`）同样在广播前校验。`11_deploy.sh` 只保留编排所需的文件、链 ID、账户和密码检查；存量脚本的 `cast code` 快速失败逐步删除，不作为长期第二份校验。
- **键集合断言**：每个 check 步骤（`2x`）断言其地址文件的键集合等于期望合约集合（逐一对应、无多无缺）。键名漏改会让后续变量静默为空，逐项链上调用要到很后面才以难以定位的形式失败；显式断言把「漏改」变成即时失败。
- 下列职责**各自独立成文件**，由 `one_click_deploy*.sh` 一类入口统一调用，也可按实际情况单独执行其中任一文件：

| 文件             | 职责                         |
| -------------- | -------------------------- |
| `11_deploy.sh` | 合约部署与初始化；自载入部署输入（`network.params`、被依赖方地址、本模块参数、账户），写入本库地址文件 |
| `21_check.sh`  | 校验部署与初始化是否正确（只读、可重复运行）；自载入校验文件，含上次部署写入的地址文件 |
| `31_verify.sh` | 合约开源验证（链支持开源验证时才需要）；自载入网络与地址文件 |

- 支持开源验证的链**必须包含验证环节**（`31_verify.sh`）。验证**默认开启**：验证器端点取自 `script/network/verifier.params` 的 `ETHERSCAN_VERIFIER_URL`（Etherscan V2 用一个端点覆盖全部支持链；换自建或第三方验证器只改这个键），只有列在 `VERIFY_SKIP_CHAIN_IDS` 的链才跳过并返回成功——本地链与没有浏览器的链写进该名单，漏配的后果是该步骤失败，而不是一条没验证的部署看起来像成功。`56` / `97` 不得出现在跳过名单，部署回归测试拒绝。API Key 只取自未入库的 `.account` 的 `ETHERSCAN_API_KEY`（不接受调用方环境变量补位），为空时该步骤**直接失败**。
- **部署脚本改动先在本地链端到端验证再提交**：按依赖顺序先部署被依赖的代码库（如 `core` 依赖 `dex`），再跑本库入口脚本，确认校验步骤全部通过、工作区无残留改动；只有回归测试或"能编译"不算验证。

### 6.2 network 配置

- 目录命名 **`<链名><链id>_<部署类型>`**（例：`anvil31337_dev`、`bsc97_dev`、`bsc56_public`；均为示例名，按需新建）。
- `<部署类型>` 三种：`dev`（开发者内测）、`public_test`（社区公测）、`public`（正式部署）。
- **`dev` 用于 anvil 与测试网；`public_test`、`public` 只用于主网。**

每个网络目录含四个配置文件：

| 文件                        | 内容                                                             |
| ------------------------- | -------------------------------------------------------------- |
| `.account`                | `KEYSTORE_ACCOUNT`（keystore 路径或账户标识）、`ACCOUNT_ADDRESS`（部署账户地址）、`KEYSTORE_PASSWORD`（可选，口径见 6.1）、`ETHERSCAN_API_KEY`；带凭据的私有 `RPC_URL` 也放在这里，可覆盖公开节点；不含私钥，签名统一走 keystore |
| `network.params`          | `CHAIN_ID`、公开 `RPC_URL`；只含可公开的网络参数 |
| `<代码库名>.params`           | 构造函数或 `init` 所需的全部参数；参数名与接口声明一致                                |
| `addresses.<代码库名>.params` | 已部署的链上地址记录，供后续脚本引用与验证；代码库按模块拆分部署时，一个模块一个 `addresses.<模块名>.params`（如 `addresses.weth.params`、`addresses.uniswapv2.params`） |

`script/network/verifier.params` 不在网络目录里，由该仓所有网络共用：`ETHERSCAN_VERIFIER_URL`（验证器端点；Etherscan V2 用一个端点覆盖全部支持链，换自建或第三方验证器只改这个键）与 `VERIFY_SKIP_CHAIN_IDS`（逗号分隔的跳过链，可为空；`56`/`97` 不得出现）。跳过按**链 ID** 定义而不是按 profile 定义，同一链的多个 profile 因此不可能给出不同答案。

- 配置键统一 **`UPPER_SNAKE_CASE`**：大写英文单词，多词用 `_` 分隔；`NFT`、`LP`、`URL`、`ID`、`RPC` 等缩写视为一个词。地址键以 `_ADDRESS` 结尾，例如 `GROUP_CHAT_ADDRESS`、`GROUP_ACTION_EXECUTOR_ADDRESS`、`MEMBER_NFT_ADDRESS`、`LP_EXECUTOR_ADDRESS`；不写 `GROUPCHAT_ADDRESS`、`MEMBERNFT_ADDRESS`。禁止首尾或连续下划线；数字随所属单词（`LOVE20_TOKEN_ADDRESS`）。
- 生产方与消费方必须使用同一键名；跨库地址文件应可直接复制，不得在复制时手工映射。键名是部署接口的一部分，改名须同步生产方、消费方、配置模板、README 与部署回归测试。
- 该规则只约束部署配置与环境变量键，不改变 Solidity ABI、getter 或合约内 immutable 的命名。
- **参数文件的键必须显式写出，不靠默认值兜底**：`<代码库名>.params` 里每个键都要出现，空态用显式哨兵值表达（零地址=不挂载/本地部署、空串=未配置），不省略键。`Deploy<X>.s.sol` 用 `vm.envUint`/`vm.envAddress`/`vm.envString` 读取业务参数，缺键在广播前 revert 并指出键名；只有「可选依赖的缺省即为合法终态、且该值有独立互斥校验」时才允许 `vm.envOr`，默认值须与显式哨兵值同义。
- **参数只来自文件**：`<代码库名>.params` 是唯一取值来源。载入前一律先跑 `params_unset_all <文件…>`：它按这些文件里出现的键清掉调用方同名变量，`params_load` 再按文件 `export` 一次，因此「文件缺键、环境补位」不会发生。它只认识文件里还写着的键——文件**可能省略**的键（如只在本地部署分支才需要的 `WETH_NAME`/`WETH_SYMBOL`）必须在 `params_unset_all` **之前**显式 `unset`，否则继承值会漏进 `vm.envOr` 和 `2x` 对账，把一份正确配置判成冲突。`${VAR:-}` 不因文件完整而免疫。取值合法性仍只由 `.s.sol` 判定。
- **必填键在调用点断言**：缺键会静默改变行为的键（插件槽位、模式开关、空值本身合法的分层配置）由**读取该文件的每个步骤**用 `params_require_keys`（只判存在）或 `params_require_values`（存在且非空）断言，入参是「文件名 + 键名」而不是变量——变量可以被继承值满足。同一文件上的必填键集合必须在所有步骤一致，回归测试按「读取该文件的脚本集合」交叉断言，漏一处即失败。不设集中键表文件，也不为它新增共享脚本。
- **同一个值只能有一个来源**：复核步骤（`2x`）用参数文件里的原始值对账，不得再套一层与部署侧相同的默认值展开——两侧共用同一个默认值时，缺键会让期望值与链上值同时变成默认值，复核退化为自证。
- 所有仓库用 `.gitignore` 的 `.account` 规则忽略任意层级的同名文件。账户、密码、验证 API Key、带凭据的私有 RPC 等敏感配置只放在 `.account`；其余网络参数、地址与 Merkle 快照提交进 Git。
- 部署步骤读取 `.account`；只读校验在文件存在时读取，以支持私有 RPC；验证步骤在跳过本地链或外部合约之后才要求验证凭据。公开 `network.params` 中的 RPC 始终可直接对外发布。
- 源码仓库的 GitHub Pages 使用 `git archive HEAD` 打包已提交文件并保留目录，不复制本地工作目录，不额外导出一份网络配置；不打包符号链接。发现被跟踪的 `.account` 必须阻止发布。前端保留 Vite 构建发布，文档站保留 Jekyll 构建发布，两者也检查误提交的 `.account`。Pages 只含当前提交，不含 Git 历史。
- `core/script/network/<network>/airdrop.json` 与对应的公开参数、地址在同一目录；前端同步命令直接读取这些公开文件并打包进前端。快照 root 与链上一致时使用本地内容，缺失、损坏或不一致时回退到合约 URI；钱包证明仍由链上验证。
- 部署脚本从这些文件读配置，不得硬编码网络参数或地址。网络切换只切 `network/` 子目录，不改脚本。
- **跨库依赖地址**：A 依赖 B 已部署合约时，把 B 的各模块 `addresses.<模块名>.params` 复制到 `A/script/network/<net>/`，与 `addresses.<A>.params` 并列，不在 A 的配置文件里重复记录 B 的地址（如 `core` 依赖 `dex` 时只复制 UniswapV2 模块的 `addresses.uniswapv2.params`；根父币由 `Router.WETH()` 读取，无需复制 WETH 模块文件）。这样 B 重新部署后，A 只需复制新地址文件即可同步，避免手工转抄与多处漂移。
- 部署脚本按依赖顺序 `source` 各 `addresses.*.params`：先被依赖方，再本库。
- 可在依赖地址文件顶部注释记录来源提交或部署时间，便于版本追踪与对账。

### 6.3 Solidity 脚本与 shell 边界

目标：每个部署期不变量只有一个主校验点；Solidity 表达“部署什么、必须满足什么”，shell 表达“如何安全执行和收尾”。

- **`Deploy<X>.s.sol`** 的 `_validateConfig` 在 `startBroadcast()` 前校验构造参数和已部署依赖。部署时，在相关合约创建后核对预测地址。`_validateDeployment` 在 `stopBroadcast()` 后校验完整绑定图。keystore、密码、环境文件加载和最终地址文件由 shell 处理。
- **`11_deploy.sh`**：只做自包含加载、链 ID/账户/密码临时文件、调用 forge、地址文件原子写入、失败日志与恢复。不复制 `.s.sol` 的参数/依赖/绑定校验；`cast` 仅用于编排所需检查（文件、链、账户）。
- **`21_check.sh`**：独立、只读、可重复运行；从链上重新读取，不导入部署脚本的私有逻辑。字节码/库比对留在 shell；绑定检查可调用只读 `Check<X>.s.sol`。`2x` 是独立复核，不是 `1x` 的复制。
- **地址清单**：`.s.sol` 输出 `KEY=VALUE` 或写临时文件；`11_deploy.sh` 在全部校验通过后原子替换最终文件。广播前失败不触碰旧文件；广播后失败保留日志与 broadcast 产物。
- **权限开放路径**：用户/工厂可直接部署或初始化的合约，静态校验仍按 5.7 留在合约或工厂内，shell/Solidity 部署脚本只作额外保护。
- **测试**：每个 `_validateConfig` 不变量至少一个负向测试；`_validateDeployment` 覆盖正向绑定图；shell 回归覆盖密码、原子文件和失败恢复；全栈 E2E 覆盖 `2x`。

不为消除 lint 警告而全仓禁用 lint；只对静态校验移除的构造/init 行做窄范围抑制。
