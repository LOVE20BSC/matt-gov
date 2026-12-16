# LOVE20BSC 事件规范

状态：v1.2（2026-12-10 对齐直接 Proposal Executor、无 ActionTarget 注册表与四个 Group Chat Manager）
适用范围：`core`、`action`、`group-chat` 生产合约；`libs` 无事件；`dex` 为 UniswapV2 上游源码，明确排除。
配套材料：逐事件迁移记录见 `.scratch/events-spec/01-gap-table.md`，领域覆盖矩阵见 `.scratch/events-spec/02-coverage-matrix.md`。

本规范只定义事件语义、发射归属、命名、字段与可执行化规则；**不重复维护函数、事件、错误签名**。每个事件的精确签名以对应仓库的 `src/interfaces/` 为准，并由各仓 ABI 事件清单基线守护。

---

## 1. 规范用语

- **必须**（MUST）：违反即视为规范缺陷，阻塞合并。
- **应当**（SHOULD）：除非有书面理由并在评审中记录，否则必须遵守。
- **可以**（MAY）：实现自由裁量。

本文中的「事件」只指协议自定义事件；ERC-20 / ERC-721 等标准事件的声明与语义不在本规范正文内，声明与发射写法见 §6.11。

---

## 2. 术语

| 术语 | 含义 |
|---|---|
| 业务事实 | 一次可命名的状态迁移或状态变更，例如「成员加入了行动」「群配置被修改」 |
| 业务投影 | 链下重建所需的业务对象状态：对象状态与生命周期、余额/份额/额度、影响解释的配置；不包含原始 storage 槽 |
| 折叠 | 按日志顺序把某对象的全量事件归约为业务投影的过程 |
| 根键 | 一个域内的顶层标识：core/action 为 `tokenAddress`，group-chat 为 `groupId` |
| 发射者 | 运行时写出该事实的合约；必须是该状态的所有者 |
| actor | 业务语义上的发起人；不是 `msg.sender` 的同义词 |
| 共享事件类 | 同一 schema、同一语义、可被多个发射者发射的事件类 |
| 派生缓存 | 可由事件流、标准事件与不可变配置确定性推导的内部值；不进入事件（LP 账本的唯一例外见 §6.9） |
| 捕获型失败 | 被显式捕获、业务继续执行的失败；与 revert 不同 |
| 轮次 | `round`；是业务键，不是时间值 |

---

## 3. 语义模型

### 3.1 一条事件一条事实

每个协议事件必须对应唯一的业务事实或状态迁移。

- 必须使用事实增量模型：只携带该事实产生的字段，不重复未变化字段。
- 快照型事件携带对象在该时点的整组取值，不适用上一条：`AdminChanged` 携带整组新快照（哪怕只改一项），`PhaseSynchronized` 同时给出 `phase` 与 `phase + 1` 的段长（未调整时两者相等）。「哪些字段变了」由消费方与前一快照逐字段比较得出，不靠字段缺席表达。
- 涉及累计值时可以携带发射时点的累计值（总量、余额、累计激励等）；该值必须等于按日志顺序折叠出的结果，且不得替代增量字段。
- 一个聚合量被多个事件改变时（例如 `Stake` 的治理权总量、加速份额总量），**每个改变点都应当携带后置总量**；只在一部分改变点携带属于族内漂移，消费方无法判断字段缺失是「没变」还是「没记」。只在单个事件上变化的聚合量（如 `Stake.totalBurnedToken`）同样在改变它的事件上携带总量，使该维度有可直接对账的锚点。
- `PromisedWaitingPhasesIncreased` 沿用增量载荷。按日志顺序将 `govPowerAdded` 加到上一个社区总治理权即可对账。 [Stake 事件](https://github.com/LOVE20BSC/core/blob/main/docs/specs/04-stake.md#事件)
- **族内漂移按槽位语义判定**。同一族的事实若需要不同的角色或旧值，允许在族表给定的槽位序列内增减字段。`LiquidityStaked` 和 `BoostStaked` 支持代付，用 `caller` 与 `memberOwner` 记录发起者和仓位持有人，用 `prevPromisedWaitingPhases` 记录旧等待期。独立提高等待期的操作要求持有人发起，`PromisedWaitingPhasesIncreased` 用 `previous` 记录旧等待期。
- 同一金额出现在两条事件中不构成重复表达，前提是两条事件描述的是不同事实、且各自需要该金额：`GovRewardMinted.burnReward` 与同笔 `RewardCancelled(BoostPoolCancelled).amount` 同值，前者给出成员归属（`RewardCancelled` 不带 `memberId`），后者记全局销毁账本。此类跨事件冗余必须在模块规格中登记理由。
- 父事件可以携带其子事实的**条数锚点**（`MessagePosted.mentionedSenderCount` = 紧随其后、同 `messageId` 的 `SenderMentioned` 条数）：消费者无须依赖「下一条同类父事件之前」的区间约定即可确定子事实清单长度。该值必须等于按日志顺序折叠出的条数，属有意冗余，须在模块规格与 §8.1 恒等对清单登记。
- 同一事实不得由多条事件重复表达；同一状态维度的不同迁移可以拆成不同事件类（例如 `Activated` 与 `Deactivated`）。

### 3.2 可重建的业务投影

事件流必须足以重建业务投影；不承诺从事件重建原始 storage。

- 所有影响业务对象状态、生命周期、余额/份额/额度、以及影响解释的配置参数的可变写入，必须有事件覆盖。
- 不可变部署参数（constructor/immutable/一次性 `init`）不进入事件；其来源由部署清单与脚本承担。
- 派生缓存不进入事件；规范必须列明其推导来源（见 `.scratch/events-spec/01-gap-table.md` §7）。LP 账本的唯一例外见 §6.9。
- 配置与治理参数的任何可变变更都属于状态迁移，必须事件化。

### 3.3 折叠完整性

对任一业务对象，在任一区块：

> 该对象的全量事件按日志顺序折叠的结果 = 链上 view 能读到的业务投影。

这是覆盖矩阵与测试的验收判据。新增状态字段时，必须同时回答「哪个事件承载它」或「它由哪些事件/标准事件推导」。

### 3.4 批量与顺序

1. 批量操作必须逐条状态迁移逐条 emit；不得用一条汇总事件替代 N 条事实。
2. 批次边界就是交易本身；入参带有协议级 batch id 时，可以作为字段携带。
3. 每个事件必须在自身状态写入完成后 emit，payload 必须反映 emit 时点已提交的状态；携带累计值时必须等于按日志顺序折叠的结果。
4. 发射顺序必须确定，并由测试断言；批量入口有入参顺序时按入参顺序。
5. 若事件 A 的 payload 依赖事实 B 造成的状态（累计值、余额、费率、份额、注册表状态等），B 必须先于 A。这是**依赖序**，不是父子序。
6. 同一状态所有者、同一业务对象的生命周期事件，默认父事实先于子事实；跨合约、跨状态所有者的事实按依赖序，不按父子序。结算类的两个汇总事件是例外，按 E5 / E6 在明细之后收尾。`Mint`、`Launch`、Proposal Executor 回调与 `GroupActionJoin` 的跨所有者序列都属这一类。
7. 允许的逆序（封闭清单；仅放宽事件顺序，不放宽状态写入、原子性和 payload 正确性）：
   - **E1** 创建事件的主对象地址由同一 tx 的 `CREATE`/`CREATE2` 产生：主对象构造/初始事件 → 创建事件；创建事件在登记完成后立即 emit。
   - **E2** 事件字段只能由外部调用返回或调用后状态确定：外部调用 → 其子事件 → 依赖事件；不得预测或重复计算。
   - **E3** 标准回调（ERC-721 / ERC-1155 / ERC-777）：状态写入与回调不可拆分时，业务事件可在回调后 emit；重入产生的事件可交错。若要严格顺序，必须另设重入锁并单独论证。
   - **E4** 无金额终态标记 `*Exited`：同一退出路径的全部金额、退款或 Provider 额度恢复事实之后 emit；带金额的 `*Withdrawn` 不是终态标记，按依赖序发射。
   - **E5** 服务结算的聚合字段由逐笔分配循环的结果确定：逐笔 `PartnerPaid` / `ProviderPaid` → 聚合 `ServiceRewardsDistributed`（`verifierReward` / `ownerReward` / `ownerRemaining` 依赖逐笔转账结果）。
   - **E6** 结算类聚合事件排在明细之后：`MemberRewardMinted` 在 burn 与两笔转账完成后、`ServiceRewardsDistributed` 之前 emit，与 E5 构成同一结算尾部的两条相邻汇总。理由：(1) 原子交易内不存在状态不一致——整笔回滚，日志同生同灭；(2) 语义完整性——聚合事件声明的是「已结算」，只有在 burn 与转账完成后才成立，提前发射等于宣布一个当时不成立的事实；(3) 可用性——明细在前、汇总结尾，消费方可单遍累加明细并与汇总对账，无需跨交易缓冲，且 `ServiceRewardsDistributed` 本身依赖二次分配结果必须收尾，两个汇总相邻成段更整齐。
8. 每个事件的顺序约定（含上述逆序）必须有测试；累计值必须断言 `cumulative == fold`。
9. 数组型增量字段（如 `GroupActionJoined.verificationValues`）为空数组表示**本次事实没有新值**，不表示清空；折叠时不得用空数组覆盖既有值。只有语义本身是全量快照的字段才允许覆盖折叠。

### 3.5 失败

- revert 不会留下日志；失败由 custom error 表达。
- 禁止 attempted / rejected / failed 之类的「软失败」事件，禁止纯调试事件。
- 唯一允许的失败事件是**捕获型失败**：协议显式捕获异常并继续执行业务。此类事件必须命名为 `<Object>Failed`，携带失败对象与足够的错误指纹，且不得被当作操作成功的替代记录。
- 禁止 catch-all（`Updated` / `Changed` / `Set` 的 key-value 或 `bytes` 泛型容器）与 anonymous event。
- 标准事件（ERC-20 `Transfer`、ERC-721 `Transfer` 等）原样保留，不进入本规范正文，也不得被借用表达协议语义。

### 3.6 初始化与生命周期

- 初始化事件携带对象的初始状态，没有旧值。
- 生命周期事件由事件类型表达迁移方向（`Activated` / `Deactivated`、`Joined` / `Exited`），不再重复携带旧状态。
- 事件中不得使用哨兵值表达「不存在」：创世与发起拆成不同事件；可选引用用显式布尔字段（如 `hasQuote`）区分。
- `GroupActionJoined/Withdrawn.providerId = 0` 是 self 角色，是词表定义的显式值，不是「不存在」的哨兵。

### 3.7 部署后冻结

- 当前阶段允许全面 breaking；迁移必须一次性完成，规范不留兼容例外。
- 首次对外部署后，事件只增不改：新增事实 = 新增事件；字段或语义变更 = 新事件名；旧事件保留并标注 deprecated。
- 动态字段上限属于事件契约的一部分，变更同样受本节约束。

---

## 4. 发射归属

### 4.1 状态所有者

- 一条事实只允许一个发射者：该事实所写状态的所有者。
- 编排/执行合约只发射自己产生的类事实，不得替其他合约复述。
- 事件必须声明在发射者的 interface 中，不得只声明在实现合约里。
- 外部库可以 emit，当且仅当：被状态所有者 DELEGATECALL；事件声明在状态所有者的 interface；库不被多个语义不同的状态所有者共享（共享则必须是同 schema 同语义的共享类）。运行时 emitter 必须是状态所有者，测试必须断言 emitter 地址。
- 不满足上述条件的库不得 emit；库内产生的事实由调用合约负责 emit。
### 4.2 共享事件类

多个合约可以发射同一个事件类，前提是：

- 同一 schema、同一语义；
- 声明在共享 interface；
- 规范列出全部发射者。

共享类不违反「一条事实一个发射者」：每个运行时事实仍只有一个发射者。当前共享事件类有三个：`MemberRewardMinted`（GroupActionExecutor、GroupServiceExecutor、LpExecutor；`mintAmount` = 为该成员铸造的总额，service 实收拆分由 `ServiceRewardsDistributed`（owner / 验证者）与逐笔 `PartnerPaid` / `ProviderPaid` 承担）、`TokenGroupActivated`（TokenMainManager、TokenGovManager）与 `GroupActionChatActivated`（GroupActionMainManager、GroupActionGovManager）。最后一类由两个行动 Manager 发射同一 schema；索引器须保留 emitter，以区分 `am` 行动主群和 `ag` 行动治理群。

共享类使用**未限定**的 `tokenAddress` / `actionId`：它们指发射者所属域的对象——`GroupServiceExecutor` 发射时是 service 代币与 service 行动，其余发射者是行动代币与行动 id。消费方必须先按发射者确定域，不得跨域混用；这也是共享类不能按 §6.2 拆成 `serviceTokenAddress` 的原因（拆了就变成两个事件类）。

`MemberRewardMinted.burnAmount` 与 `ServiceOwnerRewardBurned.amount` 在 `GroupServiceExecutor` 场景下是同一数字：共享类要保持三发射者同 schema，无法删字段，属**有意冗余**；折叠时以 `MemberRewardMinted` 为准，`ServiceOwnerRewardBurned` 只用于服务结算的自洽核对。

`MemberRewardMinted.round` 是**被结算的业务轮**，不是发射时点轮：`LpExecutor` 在 `currentPhase() − 2` 可结算，`GroupActionExecutor` / `GroupServiceExecutor` 在 `currentPhase() − 3` 可结算。字段语义（同一业务轮）三发射者一致，可结算窗口属于各模块的铸币规则；消费方必须按 emitter 选偏移，不得把任一偏移当通用规则。

`GroupActionExecutor` 没有销毁路径：该发射者的 `burnAmount` 恒为 0，且 `GroupActionStorage` 没有对应状态槽（死槽 `memberBurnedReward` 已删除，`memberReward` 直接返回字面量 0）。共享 schema 不因此改变，折叠时按 0 处理；索引方不得按 `LpExecutor`/`GroupServiceExecutor` 的形状去读 GroupAction 的销毁字段。

### 4.3 actor

- actor 是业务语义上的发起人；接口有显式账户参数时取该参数。
- 直接调用者 `msg.sender` 仅在确有必要时另设 `caller` 字段；actor 与 caller 不得共用一个字段名。
- 当 actor 就是主对象的所有者、且主对象 id 已 indexed（例如链群 owner 对 `GroupActivated` / `GroupConfigChanged`），actor 由对象所有权隐含，不再单列字段。

### 4.4 正常退出与仓位生命周期

正常退出必须经由持有该业务状态的 Executor 完成，顺序固定为：

1. executor 先清理本次自有仓位状态（份额、扣减、加入记录）。仅自有且该行动与成员归零时，在退款外呼前移除该行动与成员的当前索引项并更新群归属计数。其他行动或社区的归属不由本退出改写。
2. 退款/转账给成员，并在转账后立即 emit 带金额的 `*Withdrawn`（若有）。
3. 对恢复为 Provider 可用额度的每个来源只更新该来源的余额与可用额度，然后立即 emit `ProviderQuotaRestored`（若有）。逐来源恢复不更新成员分页或群归属。
4. 全部 Provider 来源恢复后，如该行动与成员总参与量归零，executor 移除该行动与成员的当前索引项并更新群归属计数。该关系计数归零后 `isGroupMember` 才为假，随后发无金额的 `*Exited`。

`*Withdrawn` 与 `ProviderQuotaRestored` 必须早于 `*Exited`。索引器把 `*Exited` 当作该次成员退出路径的终态标记；金额事实若排在它之后，朴素折叠会把它们归到不存在的后续状态。

没有对应事实的步骤为空步，但相对顺序不变。LP 的 `exit` 先发一条 `LpWithdrawn`，再发 `LpExited`。GroupAction 混合来源的 `exit` 先清自有账本并退款，退款 token 的只读回调仍可见尚未恢复的 Provider 已投入余额，两条参与分页与群归属计数继续保留。退款成功后发 `GroupActionWithdrawn(providerId = 0)`，再逐个更新 Provider 来源余额并发 `ProviderQuotaRestored`。全部 Provider 来源恢复后，如该行动与成员归零，移除该行动与成员的当前索引项并更新群归属计数，最后发 `GroupActionExited`。仅自有且归零时，上述当前索引项与关系计数在退款外呼前更新。Provider-only 的 `exit` 没有自有退款回调，逐个恢复 Provider 余额并发 `ProviderQuotaRestored`，全部恢复后归零时更新索引与关系计数，最后发 `GroupActionExited`。GroupService 没有加入、退出或成员仓位，因此不发射服务加入/退出事件。

`*Exited` 是**终态标记，最后发、不带金额**。带金额的 `*Withdrawn` 与 `ProviderQuotaRemoved` 是普通事实，不是终态标记。`GroupDeactivated` 带 `stakeAmount` 且可逆，按普通状态迁移处理，不套 `*Exited` 规则。已结束加入轮的历史快照不因当前退出改写。任一退款外呼失败时，状态与事件整笔回滚。

普通自有 `withdraw` 每笔只发一条 `GroupActionWithdrawn`。该行动与成员归零时，先移除其当前索引项并更新群归属计数，再在金额事件后发 `GroupActionExited`。仍有 Provider 余额时不退出。其他行动或社区的群归属继续由既有关系计数决定。

`addProviderQuota` / `removeProviderQuota` 不属于本条四步。`addProviderQuota` 逐项写入额度后 emit `ProviderQuotaAdded`，随后完成存入。`removeProviderQuota` 按 `memberIds` 输入顺序写账。每项先清零授权额度，已投入额度为正时 emit `GroupActionWithdrawn(amount = 已投入额度)`，随后 emit `ProviderQuotaRemoved(amount = 本项收回总额, quotaTotal = 0)`。全部项写完后，仅对真正归零的成员移除该行动与成员的当前索引项并更新群归属计数，其他关系保持不变。随后只做一次汇总退款。退款成功后，仅为本批真正归零的成员按输入顺序 emit `GroupActionExited`。`ProviderQuotaRemoved` 只记录额度变化，`GroupActionExited` 才是成员退出终态。任一项或汇总退款失败时整笔交易回滚，事件不会与状态或资金分离。

---

## 5. 命名

### 5.1 语法

- 事件名必须是 `<Object><PastParticiple>` 的事实句，PascalCase，无下划线。
- 配置变更必须是 `<Object>Changed`，携带旧值+新值。
- **同一仓库内**事件名与 schema 应尽量唯一；同一合约内同名不同 payload 一律拆名。**跨合约 / 跨仓库的唯一性是建议，不是约束**（见 §5.1.1）。

#### 5.1.1 唯一性的边界

本协议是去中心化协议：任何人都能部署自己的合约、发射自己的 `LiquidityStaked`。因此：

- 「事件名全局唯一」**不是协议能保证的事实**，不得作为链下解析的前提。事件的真正身份是 `(发射合约地址, topic0)` 二元组，`topic0` 单独不构成身份。
- 链下索引与解析**必须按发射合约地址区分**同名事件，不得假设「看到某个 `topic0` 就知道是哪个合约的」。
- 域前缀（如 `Hub` 前缀）是**可读性约定**，帮助人一眼看出层级，但**不承担唯一性职责**——它既不能保证唯一（他人可发射同名事件），也不应被链下当作过滤依据。
- 仓内仍应尽量唯一，理由是审阅与检索成本，而不是链上语义。

### 5.2 对象前缀与拆名

跨合约同名不同义应当拆分（建议，非强制，理由见 §5.1.1）。当前迁移包含：

- `Joined` / `Exited` / `Withdrawn` → `GroupActionJoined` / `LpJoined` / `GroupActionExited` / `LpExited` 等域前缀。
- `Activate` → `GroupChatActivated` / `TokenGroupActivated` / `GroupActionChatActivated`。
- `SetSenderIdBan` → `AdminSenderBanChanged`（管理员封禁列表）/ `GovSenderBanChanged`（治理投票结果）。
- `Exited` 在 LP 与 GroupAction 之间的 topic0 冲突随域前缀消除。

### 5.3 创建事实

- 域对象创建事实为 `GroupActionCreated` / `ServiceActionCreated` / `LpActionCreated`，由 Proposal Executor 在 `onProposalCreated` 发射，携带初始配置全量。
- 创世与普通发起拆分：`GenesisTokenCreated` + `TokenLaunched`；事件内不放哨兵值。

### 5.4 标准事件

ERC-20 / ERC-721 标准事件保持不变，不进入本规范正文。`AddHolder` / `RemoveHolder` 不再作为协议事件；持有人集合由 ERC-721 `Transfer` 折叠。

### 5.5 合并与删除

- `MentionAll` 合并进 `MessagePosted.mentionAll`。
- `SetAdminSnapshot` 合并进 `AdminChanged`（快照旧/新值 + membership 状态）。
- `GovernanceRewardMinted` 简化为 `GovRewardMinted`，与 `govReward` / `govPower` / `govRatio` 同词根。

---

## 6. Payload

### 6.1 字段顺序

字段顺序的目标是 **根键 → 父对象 id 链 → 本对象 id → 角色 → 数值 → 文本/枚举**。族槽位表是这条目标的逐族实例，**表本身是强制约束**：同一事件族内槽位固定，不得族内漂移。

强制要求：

- 根键（该事件所属域的顶层标识）必须是第一个字段。根键由发射者自身代表时可以省略：`LOVE20Token` 的 `TokenMinted` / `TokenBurned`、`MemberNFT` 的 `MemberMinted`、`Phase` 的 `PhaseSynchronized` 都不带根键字段。
- 同一事件族内槽位固定，不得族内漂移；各族由 `script/events/check-events.py` 按 `script/events/event-families.txt` 校验（族覆盖、根键首字段、`round` 锚点），ABI 顺序由 `script/events/events-baseline.txt` 锁定。
- actor 的 id 必须在其地址之前（`operatorId` → `operator`）；actor 地址与对象地址不共槽位。
- 配置/状态事件默认先携带新值、后携带旧值（`prev*` / `old*`）；整组替换按新组→旧组；旧值组内部沿用新值组的槽位顺序。同一维度以「前后两个取值」本身为事实的字段对按时间顺序排列，不适用新值优先：`PhaseSynchronized` 的 `currentPhaseBlocks`（`phase` 的段长）先于 `nextPhaseBlocks`（`phase + 1` 起的段长）。

| 族 | 槽位序列 | 事件 |
|---|---|---|
| core.token | 角色 → 数值 | `TokenMinted`、`TokenBurned` |
| core.registry | 根键 → 父根键 → 对象 id → 角色 → 数值 → 枚举 → 文本 | `GenesisTokenCreated`、`TokenLaunched`、`LaunchCountAdded`、`LaunchCountMerged`、`LaunchCountConsumed` |
| core.member | 对象 id → 角色 → 数值 → 文本 | `MemberMinted` |
| core.round | 根键 → round → 对象 id → 角色 → 数值 → 枚举 | `RoundRewardReserved`、`GovRewardMinted`、`ProposalRewardMinted`、`ProposalRewardBurned`、`RewardBurned` |
| core.phase | 对象 id → 数值（当前段长 → 下一段长） | `PhaseSynchronized` |
| core.stake | 根键 → round → memberId 链（0–2 个）→ 角色地址（`caller` → `memberOwner`）→ 数值（单字段维度的 `prev*` 紧邻其新值；整条源记录迁移的旧值组排在数值之后） | `LiquidityStaked`、`BoostStaked`、`PromisedWaitingPhasesIncreased`、`Unstaked`、`StakeWithdrawn`、`FeesSettled`、`FeeReclassified`、`StakesMerged` |
| core.proposal | 根键 → round → 对象/actor id 链（1–2 个）→ 地址 → 枚举 → bytes → 文本 | `ProposalCreated`、`ProposalSubmitted`、`VoteCast` |
| core.distributor | 根键 → 对象/角色地址或配置值 → 数值 | `AirdropConfigured`、`AirdropClaimed`、`AirdropSnapshotUriUpdated` |
| action.config | 根键 → actionId → 配置地址 → 配置数值 → 数值或文本数组 | `GroupActionCreated`、`ServiceActionCreated`、`LpActionCreated` |
| action.group | 根键 → actionId → phase → groupId → actor → 配置值 → 旧值 → bytes | `GroupActivated`、`GroupDeactivated`、`GroupDescriptionChanged`、`GroupDeactivationCallbackFailed` |
| action.relation | 根键 `groupId` → memberId → parentId → phase → actor | `ParentSet` |
| action.participation | 根键 → actionId → memberId → round → groupId → providerId → 数值/布尔 → 文本数组 | `GroupActionJoined`、`GroupActionWithdrawn`、`GroupActionExited`、`LpJoined`、`LpWithdrawn`、`LpExited`、`MemberRewardMinted` |
| action.quota | 根键 → actionId → groupId → providerId → memberId → 数值 | `ProviderQuotaAdded`、`ProviderQuotaRemoved`、`ProviderQuotaRestored` |
| action.verification | 根键 → actionId → 主体 id（`memberId`/`groupId`/`voterId`/`verifierId`）→ 轮次 → 次级 id（`verifierId`/`providerId`）→ 质押起始轮 → 数值/布尔 → 文本/数组 | `OriginScoresSubmitted`、`VerifierCandidateJoined`、`VerifierCandidateResumed`、`VerifierCandidateDescriptionUpdated`、`VerifierCandidateExited`、`VerifierStakeDeposited`、`VerifierStakeWithdrawn`、`VerifierVoteRecorded`、`GroupActionRewardStatsPrepared` |
| action.partners | 根键 → sourceActionId → round → groupId → 新表 → 旧表 | `PartnersChanged` |
| action.service | 根键 → serviceActionId → round → 对象链（groupId 或 actionTokenAddress）→ 源链/角色 → 数值 | `PartnerPaid`、`ProviderPaid`、`ServiceRewardsDistributed`、`ServiceOwnerRewardBurned` |
| gc.management | 根键 → 对象标识（id 或对象地址）→ actor id → actor 地址 → 新值组 → 旧值组 | `AdminChanged`、`MemberStatusChanged`、`AdminSenderBanChanged`、`GroupChatActivated`、`PostingAllowedChanged`、`ScopeSourceChanged`、`BanSourceChanged`、`BeforePostPluginChanged`、`AfterPostPluginChanged` |
| gc.ban-vote | 根键 → targetSenderId → voterId → 布尔 → 数值 | `SenderBanVoteCast`、`SenderBanVoteCleared`、`GovSenderBanChanged` |
| gc.message | 根键 → messageId → senderId → sender → round → 引用 messageId → 数值/布尔 → content | `MessagePosted`、`SenderMentioned` |
| gc.plugin | 根键 → messageId → round → pluginAddress → 错误指纹 | `AfterPostPluginFailed` |
| gc.link | 根键 → 对象 id → actor | `TokenGroupActivated`、`GroupActionChatActivated` |
| periphery.hub | 根键 `tokenAddress` → 主对象 `memberId` → actor → 数值 | `HubLiquidityStakedWithToken`、`HubLiquidityStakedWithNative` |
| periphery.pair | 根键 `pairAddress` → 主对象 `to` → actor → 数值 | `HubLiquidityAddedWithToken`、`HubLiquidityAddedWithNative` |

槽位序列是「允许的顺序」，事件可以省略某槽（例如 `GroupActionExited` 无金额、`GovSenderBanChanged` 无 voterId），但不得插入表外槽位或调整相对顺序。新增事件必须先归入某一族并在此表登记，否则 `check-events.py` 报错。

族内漂移的判定按**槽位语义**而不是按字段是否出现：`core.stake` 的「角色地址」槽在 `LiquidityStaked` / `BoostStaked` 上是 `caller` → `memberOwner` 两个字段，在 `Unstaked` / `StakeWithdrawn` / `StakesMerged` / `FeesSettled` / `FeeReclassified` 上没有该槽——两者的差别是「该事实是否需要记录直接调用者与归属快照」，不是同一族内字段顺序不一致。

`prev*` 旧值在该槽内有两种合规形状，按「旧值属于哪个维度」择一：**单字段维度**紧邻其新值之后（`LiquidityStaked` / `BoostStaked` 的 `promisedWaitingPhases` → `prevPromisedWaitingPhases`，与 `AirdropSnapshotUriUpdated` 的 `snapshotUri` → `prevSnapshotUri` 同形）；**整条源记录迁移**把旧值收成一组放在后置状态之后（`StakesMerged` 的 `prevSourceGovPower` → `prevSourcePromisedWaitingPhases`）。`StakesMerged` 的目标前置等待期**不单列字段**：空仓时恒为 `0`、非空仓时恒等于 `targetPromisedWaitingPhases`，属 §6.7「旧值由新值恒等可推时可以省略」。`PromisedWaitingPhasesIncreased` 沿用既有 ABI 顺序，`round` 在 `memberId` 后，旧值 `previous` 在 `promisedWaitingPhases` 前。

配置地址型事件把**新地址**放在「对象标识（对象地址）」槽，actor 排在其后（`ScopeSourceChanged` / `BanSourceChanged` 的 `sourceAddress`、`BeforePostPluginChanged` / `AfterPostPluginChanged` 的 `pluginAddress`）；布尔型配置事件仍是 actor 地址 → 新值（`PostingAllowedChanged`）。两种形状都在族表允许的槽内，不是族内漂移。

「对象/actor id 链」槽只固定「在地址之前」，不固定两者的先后：`ProposalCreated` 是对象（`proposalId`）→ actor（`authorId`），`ProposalSubmitted` / `VoteCast` 是 actor（`submitterId` / `voterId`）→ 对象（`proposalId`）；前者对象优先、后者 actor 优先，都合规。

**`periphery.hub` 与 `periphery.pair` 两族**都由外围 `LOVE20Hub` 发射，与 `core.stake` 分属两层，同一笔交易用 tx hash 串起。**按事实拆两族**，因为两类事实的根键不同：

- **`periphery.hub`（质押事实）**：根键 `tokenAddress`，三个 indexed 槽固定为 `tokenAddress` → `memberId` → `caller`，与 `core.stake` 的优先级一致（§6.3）。
- **`periphery.pair`（组 LP 事实）**：根键 `pairAddress`（该事实真正的主体），三个 indexed 槽为 `pairAddress` → `to` → `caller`。组 LP 不产生质押记账、也不限定社区币，事件里既没有「社区币」也没有「parent」角色，故字段用 `preparedAmountA` / `preparedAmountB` / `remainingAmountA` / `remainingAmountB`。
- 拆两族的判据是**机器可守**：检查器按族校验首字段，质押事件必须以 `tokenAddress` 开头、组 LP 事件必须以 `pairAddress` 开头。若合并成一族（根键「`tokenAddress` 或 `pairAddress`」），检查器只能校验「是这两个之一」，一条质押事件写错成 `pairAddress` 也能通过，约束就降级成人眼约定。
- 两族都只记录 Hub 这一层的**编排事实**：质押用 `preparedTokenAmount` / `preparedParentTokenAmount` / `remainingTokenAmount` / `remainingParentTokenAmount`，组 LP 用 `preparedAmountA` / `preparedAmountB` / `remainingAmountA` / `remainingAmountB`。**不复制 core 的份额、治理权、等待期与各种 `total*`**——那些由 `LiquidityStaked` / `BoostStaked` 提供，两处各记一遍即构成 §3.1 的族内漂移与双份对账源。
- 派生量不补字段：质押的 `prepared − remaining` 恒等于 core 的实际入池量，组 LP 的 `prepared − remaining` 恒等于 Router 的实际入池量，都写成验收断言而不是加派生字段（§6.9）。
- 不加 `inputTokenSymbol`（§6.6：机器可读的值不得用 `string`，资产标识一律用 address）、不加路由 / Router 地址（不可变部署参数不进事件，§3.2；单币场景 path 可推导，多跳路由单发子事件，不预留空字段）。
- **事件名保留 `Hub` 前缀**（`periphery/src/interfaces/ILOVE20Hub.sol`）：`Hub` 是**可读性约定**（一眼看出层级），不承担唯一性职责（§5.1.1）。`LiquidityStaked` / `LiquidityAdded` 为完成时态的事实句，`WithToken` / `WithNative` 限定资金形态，与入口函数一一对应。`caller` 占第三个 indexed 槽；`memberOwner` **不进 Hub 事件**——Hub 层不复制归属快照，core `LiquidityStaked.memberOwner` 已提供，同 tx hash 可联立。

成员级后置累计票数写 `voteAmountTotal`，轮级总量写 `totalVoteAmount`：`total*` 前缀按 `dev-standards.md` §5.2 保留给社区级聚合，成员级累计沿用 `action` 已冻结的 `VerifierVoteRecorded.voteAmountTotal` 词形；两者是不同维度，不是同一字段的两种写法。

### 6.2 根键与链路

- core / action：根键为 `tokenAddress`（发射者自身即根对象时省略，见 §6.1）；父链按域携带 `round`、`memberId`、`proposalId`、`actionId`、`groupId`。
- 跨 token 的服务事件使用限定角色名：`sourceTokenAddress` / `sourceActionId`、`serviceTokenAddress` / `serviceActionId`、`actionTokenAddress`；这些是根键的限定形式，不构成新的根键。
- group-chat：根键为全局唯一、递增、不复用的 `groupId`。
- token ↔ community group 的链路是 `TokenGroupActivated`；token + action ↔ action group 的链路是 `GroupActionChatActivated`。同一行动可分别由 `GroupActionMainManager` 和 `GroupActionGovManager` 激活，因此索引器须结合事件 emitter 区分行动主群和行动治理群；群名与所有者在 core `MemberMinted`。
- 规范维护「对象 → 根键 → 链路事件」表；跨仓对象必须能用 `groupId` 无歧义关联。

### 6.3 indexed

- 每个事件最多 3 个 indexed。
- `round` 是协议轮次键，可以 indexed；`block.timestamp` / `block.number` 不 indexed、也不进入 payload。
- 分配优先级：根键 → 主对象 id 链 → actor。主对象键占满时，actor 降为非 indexed 字段。
- 纯链路事件（`GroupActionChatActivated`）的 3 个槽给 `tokenAddress`、`actionId`、`groupId`；`operator` 入 payload。`TokenGroupActivated` 的三个槽给 `tokenAddress`、`groupId`、`operator`。
- `string` / `bytes` / 动态数组绝不 indexed；禁止 anonymous event。
- actor 与主对象 id 应当 indexed；同组事件必须在迁移中对齐（`VerifierCandidateExited`、`StakesMerged`）。
- `gc.management` 族的 actor 在只剩一个槽时按「对象标识形态」择一：对象标识是 **id** 时第三个槽给 actor **地址**（`AdminChanged`、`MemberStatusChanged`、`AdminSenderBanChanged`）；对象标识是**地址**时第三个槽给 actor **id**（`ScopeSourceChanged`、`BanSourceChanged`、`BeforePostPluginChanged`、`AfterPostPluginChanged`）；对象只有根键时 id 与地址都 indexed（`PostingAllowedChanged`、`GroupChatActivated`；后者的 `ownerId` 是 actor id 且恒等于 `groupId`）。这样每个事件至少提供一个对象键和一个 actor 的可过滤形式——钱包按地址订阅、协议按 id 对账各取所需。
- **已登记的三槽取舍**。`VerifierVoteRecorded` 以 `tokenAddress`、`actionId` 和 `verifierId` 为索引，`voterId` 放在 payload，便于按候选人查票。`PartnersChanged` / `PartnerPaid` 的三个槽被 `sourceTokenAddress` / `sourceActionId` / `groupId` 占满，`partnerIds`（动态数组，禁止 indexed）与 `partnerId` 不能作为 topic；按收款人检索必须从 payload 建链下索引，不改为可过滤而牺牲对象键。
- **`core.stake` 的 `caller` / `memberOwner` 不占 indexed 槽**：`LiquidityStaked` / `BoostStaked` 的三个槽已被 `tokenAddress`（根键）/ `round`（轮次键）/ `memberId`（主对象 id）占满，按上面的优先级 `caller` 与 `memberOwner` 落 payload。它们的用途是**在事件流内自包含地还原调用链**（回填 `memberId` 与 `tx.from` 之间缺失的那一层），属于「拿到这条日志后现看」而非「按地址订阅」，与钱包按 actor 地址过滤的需求不同——后者已有 core 的 `memberId` 可先定位到人。同族的 `StakesMerged` 把 `round` 降为 payload 换得 `sourceMemberId` / `targetMemberId` 两个槽，是因为它的两个成员 id 都是主对象；两条规则一致：**主对象键优先于轮次键，轮次键优先于 actor 地址**。

### 6.4 角色词表

角色词表是封闭的：同一角色在全协议只用一种写法。

- `<role>` 表示地址，`<role>Id` 表示协议 id；同一角色同时出现地址与 id 时必须成对，且 **id 在地址之前**（`operatorId` → `operator`、`ownerId` → `owner`、`senderId` → `sender`）。
- 固定取值包括：`tokenAddress`、`sender` / `senderId`、`owner` / `ownerId`、`operator` / `operatorId`、`admin` / `adminId`、`memberId`、`voterId`、`submitterId`、`partnerId`、`providerId`、`verifierId`、`launcherMemberId`、`authorId`、`targetSenderId`、`mentionedSenderId`、`sourceMemberId` / `targetMemberId`。
- 角色 id 的旧值加 `prev` 前缀；成员 id 一律写 `memberId`，不得写成 `id`（`MemberMinted` 已统一）。
- 对象 id 一律写 `<object>Id`：`actionId`、`proposalId`、`applicationId`、`previousApplicationId`、`messageId`、`quotedMessageId`、`groupId`、`serviceActionId` / `sourceActionId`。对象 id 不登记为角色。
- 对象地址与 actor 地址分列：`executor`、`distributor`、`recipient`、`target`、`joinTokenAddress`、`actionTokenAddress`、`sourceAddress`、`pluginAddress`、`to` / `from` 是对象或对手方地址，不占 actor 槽位。
- 快照角色统一为 `<object>Snapshot`：`ownerSnapshot`、`groupOwnerSnapshot`、`adminOwnerSnapshot`；旧值加 `prev` 前缀（`prevOwnerSnapshot`、`prevGroupOwnerSnapshot`、`prevAdminOwnerSnapshot`）。
- 配置地址按配置项命名：`scopeSource`、`banSource`、`beforePostPlugin`、`afterPostPlugin`；旧值加 `prev` 前缀（`prevSourceAddress`、`prevPluginAddress`）。
- 父链根键：`parentTokenAddress`；`tokenAddress` 是根键本身，两者不得互换成 `token` / `parent`。
- 跨 token 的服务事件使用限定角色：`sourceTokenAddress` / `sourceActionId`、`serviceTokenAddress` / `serviceActionId`、`actionTokenAddress`。
- `providerId = 0` 表示自筹来源（self），是显式值，不另设布尔。
- 禁止同义混用：`author`（id）改为 `authorId`，`senderAddress` 改为 `sender`，`token` 改为 `tokenAddress`。

### 6.5 金额与 Token 语义

- 语义事件必须自带 token 地址与金额，使协议账目仅凭协议事件流即可重建，不依赖回连 ERC-20 `Transfer`。
- 不重复复制 `from` / `to`，除非第三方不被 actor/subject 隐含。
- ERC-20 `Transfer` 只作底层审计，不作为协议账目的唯一来源。

### 6.6 时间与元数据

- 不写 `block.timestamp` / `block.number`；日志本身已带这些元数据。
- 只写业务时间（deadline、period、eta 等）。`round` 是业务键，不属于时间元数据。
- 机器可读的值不得用 `string`；`string` 只用于事实本身就是文本的场景（名称、描述、正文）。

### 6.7 旧值与新值

- 配置变更必须携带旧值+新值。
- 旧值由新值恒等可推时可以省略（例如布尔取反）。
- 可选引用的显式布尔与被修饰的 id 恒等可推（`hasQuote ≡ quotedMessageId != 0`），**不得**因此省略：省略后 `0` 就变成表达「不存在」的哨兵，违反 §3.6。此类派生布尔属有意冗余，须在 §8.1 恒等对清单登记。
- 表状/结构配置一律旧+新；批量配置的低频事件可以因此变大。
- 初始化事件无旧值；生命周期事件不重复旧状态。
- 非配置的状态迁移（投票、销毁等）由上一条同对象事件提供旧值。
- 快照型配置按「新快照组 → 旧快照组」排列，组内沿用新值组的槽位顺序：`AdminChanged` 的 `listed, groupOwnerSnapshot, adminOwnerSnapshot` 之后才是 `prevListed, prevGroupOwnerSnapshot, prevAdminOwnerSnapshot`。

### 6.8 动态字段上限

事件中的每个 `string` / `bytes` / 数组字段必须有链上强制上限；上限属于事件契约，必须写入规范并由链上强制常量（接口或实现库）与测试守护。

v1 基线：

| 字段 | 上限 |
|---|---|
| `MessagePosted.content` | 现有 `MAX_CONTENT_LENGTH` |
| `MemberNFT` 名称 / `normalizedName` | 现有 `MAX_NAME_LENGTH` |
| `TokenLaunched` / `GenesisTokenCreated` 的 name/symbol | `MAX_TOKEN_NAME_LENGTH = 96`、`MAX_TOKEN_SYMBOL_LENGTH = 32`（init 与发起路径统一，按 Test 前缀后的实际长度校验） |
| `ProposalCreated.title` / `details` | 各 ≤1024 字节 |
| `ProposalCreated.creationData` | ≤16 KiB |
| `GroupConfigChanged.description` | 现有 1024 字节 |
| `GroupActivated.description` | 现有 1024 字节 |
| `PartnersChanged.partnerIds` / `ratios` | ≤`MAX_PARTNERS_PER_ACTION`（8 项） |
| `PartnersChanged.prevPartnerIds` / `prevRatios` | 与当次 `partnerIds` 同界，≤`MAX_PARTNERS_PER_ACTION` |
| `GroupActionCreated.verificationKeys` / `verificationDescriptions` | ≤16 项，每项 ≤1024 字节 |
| `ServiceActionCreated.providerIncentiveRatios` | ≤`MAX_PROVIDER_LAYERS` 项 |
| `GroupActionJoined.verificationValues` | ≤16 项，每项 ≤1024 字节 |
| `VerifierCandidateJoined.description` / `VerifierCandidateDescriptionUpdated.description` | 各 ≤1024 字节 |
| `VerifierStakeWithdrawn.failedRounds` | ≤3 项 |
| `AirdropSnapshotUriUpdated.snapshotUri` / `prevSnapshotUri` | 各 ≤256 字节（`MAX_SNAPSHOT_URI_BYTES = 256`） |

新值在 `updateSnapshotUri` 写入/emit 前按 `bytes(snapshotUri).length` 校验，旧值为上一次同样受该上限约束的存储值，两个 `string` 字段同界。

无界字段不得进入事件。确实无法加上限的文本属于元数据，必须列入「不承诺重建」的窄名单，不得静默遗漏。

`OriginScoresSubmitted` 只记录本批人数 `submittedMemberCount`，不携带逐项 `scores`；单批人数不设协议级上限，由调用者根据剩余成员与可用 gas 自行决定。逐项原始分通过 `originScore` 查询。

`GroupActionCreated.verificationKeys` 与 `verificationDescriptions` 各有 16 项、每项 1024 字节的上限。它们随 `GroupActionCreationParams` 编入 `creationData`，创建交易还须满足整个 `creationData` 的 16 KiB 上限。

### 6.9 派生缓存

内部记账缓存不得进入事件，但必须可由以下三类输入确定性推导：

1. 协议事件流；
2. 标准事件（ERC-20 / ERC-721 / UniswapV2 `Sync` 等）；
3. 不可变部署参数。

**唯一例外（LP 账本）**：`FeeReclassified.sqrtKOfLp` 可携带重分类后的基线。其推导来源是 Pair `Sync` + `totalLp`；同一交易内后续 `_updateSqrtKBaseline` 会再次刷新基线，事件值是重分类时点快照，不能作为最终值折叠；该字段不替代 `feeLpAdded`/`withdrawableLpRemoved`。`pairTotalSupply` 是 Pair ERC-20 `totalSupply()` 的外部标准值，不是派生缓存。其他派生缓存不得援引此例外。

当前派生缓存清单与推导来源见 `.scratch/events-spec/01-gap-table.md` §7，包括 Launch credit、Stake LP 基准、pair 地址、Phase 观测、holder 集合、手续费结算除数、`govRatioAtMint`、验证排名、provider 索引、join block/amount、mint nonce、ban operator 状态、admin 有效性与消息索引。

以下字段**不承诺**由事件流重建，已登记为窄名单，不得视为遗漏：`OriginScoresSubmitted` 的逐项原始分与逐成员加权分（事件只记录本批 `submittedMemberCount`，逐项值通过 `originScore` / `finalScore` 查询）、`ProviderQuotaRemoved` 的已用额度没有后置锚点（由 `ProviderQuotaAdded` 增量折叠）、`ServiceRewardsDistributed.ownerRemaining` 不能按链群行动拆分（只在服务级聚合）、`LpWithdrawn` 的部分提取扣减项、`LpExecutor` 时间权重的逐项扣减。

**同 payload 内的恒等冗余优先删除，不登记为派生缓存**：若某字段恒等于同一事件 payload 中另外两个字段的乘积或比值，它不构成独立事实，携带即冗余，删除后折叠能力不下降。`LiquidityStaked` 的成员后置治理权即属此类——它恒等于同事件的 `liquidityShares × promisedWaitingPhases`（`Stake._govPowerOf` 的实现），因此不设 `govPower` 字段；`BoostStaked` 的 payload 里没有 `liquidityShares`，同名字段不可由本事件推导，故保留。这与 §6.7「旧值由新值恒等可推时可以省略」同源，区别只在省略的是同 payload 内的派生量而非旧值。

**参数个数上限（可执行约束）**：非 `via_ir` 的标准编译模式下（见 [开发规范 §3.1](dev-standards.md#31-工具链)），**3 个 indexed + 12 个 payload = 15 个参数是可 emit 的上限**；16 个（3 + 13）在 solc 0.8.37 + `optimizer_runs = 200` 下必然 `Stack too deep`，且用 memory struct 作唯一载荷再经私有 `_emit` 分离**同样无法绕过**（已实测）。新增 payload 字段时须先核对本上限；超限时按本节上一条删除同 payload 内的恒等冗余字段，不得改用 `via_ir`。当前最接近上限的是 `LiquidityStaked` 与 `BoostStaked`（均为 15 个），下一张加字段的票必须先腾出槽位。

### 6.10 注释

事件声明与 emit 点均不写解释性注释；语义只存在于本规范。复述式注释与「何时发射」注释一律不写；`forge-lint` / `slither` 等工具指令除外。

### 6.11 声明与发射写法

声明侧与发射侧共用同一套折行规则：开括号行只放括号，每个参数独占一行，闭括号行只放闭括号与分号。

- 事件声明必须写成 `event E(` / 每行一个参数 / `);` 三段的形态；单字段事件同样拆行，不得写成 `event E(uint256 a);`。
- 所有事件的 `emit` 必须使用具名参数（kv）形式：`emit E({field: value})`，禁止位置参数；`emit E({` 与 `});` 各自独占一行，每个参数（KV）独占一行，单字段事件同样如此。
- 零字段事件没有可命名字段，声明与发射都只有单行形式：`event E();` / `emit E()`。
- 键必须等于事件声明的参数名，按声明顺序书写；声明顺序由 §6.1 槽位与 ABI 基线锁定。
- 标准事件（§5.4）与测试、mock 中的声明、发射同样适用本条；本条只约束写法，不改变它们的规范归属。`forge-std` 的 `log_*` 属日志工具，不是事件，不适用。

---

## 7. 领域对象模型

对象模型是本规范长期维护的部分；事件签名仍以各仓 `src/interfaces/` 为准。

### 7.1 Core

| 对象 | 状态迁移 | 事件类 |
|---|---|---|
| RootToken | 初始供给、增发、销毁 | `TokenMinted`、`TokenBurned`；标准 `Transfer` / `Approval` |
| TokenRegistry | 创世、发起子币、发射次数增加/融合/消耗 | `GenesisTokenCreated`、`TokenLaunched`、`LaunchCountAdded`、`LaunchCountMerged`、`LaunchCountConsumed` |
| MemberNFT | 铸造、转移、持有人集合 | `MemberMinted`；标准 `Transfer` / `Approval` / `ApprovalForAll` |
| Phase | 同步观测、段长快照 | `PhaseSynchronized` |
| StakePosition | 加流动性、加速质押、提高承诺解锁期、解锁、提取、手续费结算、手续费重分类、融合 | `LiquidityStaked`、`BoostStaked`、`PromisedWaitingPhasesIncreased`、`Unstaked`、`StakeWithdrawn`、`FeesSettled`、`FeeReclassified`、`StakesMerged` |
| Proposal | 创建、提交 | `ProposalCreated`、`ProposalSubmitted` |
| Vote | 投票 | `VoteCast` |
| RewardRound | 首票预留激励池、治理和提案激励结算、逐项释放未过线提案份额、取消加速池和释放全轮未过线的取整尾差 | `RoundRewardReserved`、`GovRewardMinted`、`ProposalRewardMinted`、`ProposalRewardBurned`、`RewardBurned` |
| AirdropConfig | 配置快照、按份额空投铸造、快照 URI 更新 | `AirdropConfigured`、`AirdropClaimed`、`AirdropSnapshotUriUpdated` |

`MemberNFT` 的 `_safeMint` 回调先于 `MemberMinted`（E3），因此：

- 日志顺序不保证等于 `memberId` 顺序；重入时内层 `MemberMinted` 可能早于外层。
- `MemberMinted.owner` 是**铸造接收人**，不是当前持有人；当前持有人只从 ERC-721 `Transfer` 折叠。
- 回调中把刚铸出的 NFT 转走不影响 `owner` 字段——它记录的是铸造事实，不是持仓事实。

### 7.2 Action

| 对象 | 状态迁移 | 事件类 |
|---|---|---|
| ActionConfig | GroupAction / Service / LP 初始化 | `GroupActionCreated`、`ServiceActionCreated`、`LpActionCreated` |
| GroupActivation | 链群激活、停用及停用回调失败 | `GroupManager.GroupActivated`、`GroupManager.GroupDeactivated`、`GroupDeactivationCallbackFailed` |
| GroupDescription | 链群说明变更 | `GroupManager.GroupDescriptionChanged` |
| GroupMemberRelation | 首次设置成员父级 | `ParentSet` |
| Participation | LP / GroupAction 的加入、提取与退出 | `LpJoined`、`LpWithdrawn`、`LpExited`、`GroupActionJoined`、`GroupActionWithdrawn`、`GroupActionExited` |
| ProviderQuota | 配额增加、移除、退出恢复 | `ProviderQuotaAdded`、`ProviderQuotaRemoved`、`ProviderQuotaRestored` |
| Verification | 候选人加入、恢复、修改说明、退出、存入质押、结算质押、投票、原始分 | `VerifierCandidateJoined`、`VerifierCandidateResumed`、`VerifierCandidateDescriptionUpdated`、`VerifierCandidateExited`、`VerifierStakeDeposited`、`VerifierStakeWithdrawn`、`VerifierVoteRecorded`、`OriginScoresSubmitted` |
| Partners | 设置合伙人分账、服务分账 | `PartnersChanged`、`PartnerPaid`、`ProviderPaid` |
| Rewards | Core 提案奖励、Executor 成员/角色结算、服务分发与销毁 | `ProposalRewardMinted`、`MemberRewardMinted`、`ServiceRewardsDistributed`、`ServiceOwnerRewardBurned` |
| GroupActionRewardStats | 分批准备已结束轮次的链群行动激励总额与指定 Provider 的归属 | `GroupActionRewardStatsPrepared` |

`LpExecutor` 的清仓必须统一。只要本地加入状态被清除（全额 `withdraw` 或 `exit`），必须同时产出 `LpWithdrawn`（金额事实）与 `LpExited`（生命周期事实），顺序按 §4.4。GroupAction 的 `exit` 同样必须先发全部金额或额度恢复事实，再发 `GroupActionExited`。`removeProviderQuota` 先按输入顺序发已用额度的 `GroupActionWithdrawn` 与 `ProviderQuotaRemoved`，更新本批真实归零成员的行动索引项与关系计数，完成一次汇总退款后，才为本批真正归零的成员按输入顺序发 `GroupActionExited`。

`GroupManager.GroupDeactivated` 是**可逆**的 active→inactive 状态迁移，`activateGroup` 允许对已停用的群重新激活并把 `deactivatedPhase` 重置为 0。索引器按最后一次 `GroupManager.GroupActivated` / `GroupManager.GroupDeactivated` 折叠 `active`，不得把停用当永久关闭。`deactivatedPhase` 取最后一条 `GroupManager.GroupDeactivated.phase`，若其后还有 `GroupManager.GroupActivated`，按该事件隐含的清零语义取 0。激活、停用和说明变更事件中的 `phase` 均为操作发生的协议阶段编号，与管理器中的历史记录同轴。按行动加入轮汇总质押时，由行动层将加入轮换算为阶段后读取管理器历史。`GroupMemberRelation.ParentSet.phase` 记录共享关系首次建立时的协议阶段，调用执行器负责选择关系写入时机；需要按业务轮次追溯时，由执行器自行换算为协议阶段。

`GroupManager.GroupActivated` / `GroupManager.GroupDeactivated` 只携带本次增减的 `stakeAmount`。因果链上的三个聚合量（`activationStakeByActionId`、`totalActivationStake`、`activationStakeByGroupId`）按增量折叠，不设后置锚点：这是「每群一次写入 + 低频停用/重启」的两点族，不是每轮高频聚合，增量不会因配置变更失配。

`GroupActionCreated` / `ServiceActionCreated` / `LpActionCreated` 只承载初始配置。创建轮由 Core `ProposalCreated.round` 与各 Executor 的持久创建记录共同确定；不存在独立的 action 注册事件。

`GroupActionRewardStatsPrepared` 在本次实际推进后发出，以 `tokenAddress`、`groupId`、`round` 为索引。`providerId` 在轮次之后，标识本次准备的归属身份。`processedActionCount` 是该 Provider 的累计处理数，`totalActionCount` 是该轮链群的候选行动总数。两者相等时，该 Provider 的准备工作完成。

`OriginScoresSubmitted` 记录本批 `submittedMemberCount` 和验证进度，不携带逐项原始分；逐项原始分与逐成员加权分不在事件投影中，通过 `originScore` / `finalScore` 查询（§6.9 窄名单）。


### 7.3 Group-chat

| 对象 | 状态迁移 | 事件类 |
|---|---|---|
| ChatConfig | 激活、发言开关、scope/ban source、插件 | `GroupChatActivated`、`PostingAllowedChanged`、`ScopeSourceChanged`、`BanSourceChanged`、`BeforePostPluginChanged`、`AfterPostPluginChanged` |
| Message | 发布、提及、afterPost 失败 | `MessagePosted`、`SenderMentioned`、`AfterPostPluginFailed` |
| AdminSet | 管理员增删、快照刷新 | `AdminChanged` |
| MemberSet | 成员状态 | `MemberStatusChanged` |
| BanSet | 管理员封禁、投票、撤票/归零、结果封禁 | `AdminSenderBanChanged`、`SenderBanVoteCast`、`SenderBanVoteCleared`、`GovSenderBanChanged`（带 `totalVoteWeight` / `supportWeight` / `opposeWeight` 完整快照）；两套集合（人工/治理）按 `banSource` 生效 |
| ManagerLink | token → group、token+action → group | `TokenGroupActivated`、`GroupActionChatActivated` |
| GroupName | 群名铸造 | core `MemberMinted`（跨仓链路） |

### 7.4 跨仓折叠

- **群对象**：`MemberMinted`（`memberId` 即 `groupId`，携带名称/所有者）+ 对应的 `TokenGroupActivated` 或 `GroupActionChatActivated` 链路事件 + `GroupManager.GroupActivated`（GroupAction 激活状态与质押）+ `GroupActionExecutor.GroupActivated`（GroupAction 配置）+ `GroupChatActivated`（聊天配置）+ 后续 `*Changed`，折叠结果必须等于三仓 view 的并集。GroupAction Chat 的链路事件由 `GroupActionMainManager`（`am`）或 `GroupActionGovManager`（`ag`）发射；索引器按 emitter 区分群类型，同一行动可以有两个 `groupId`。
- **管理员有效性**：`AdminChanged`（快照旧/新 + membership）+ core ERC-721 `Transfer`（owner 变化）。
- **质押的两层折叠**：`periphery.hub` 的质押事实（本次备齐量、退回量、`caller`）与同一 tx hash 的 core `LiquidityStaked` / `BoostStaked`（份额、治理权、等待期、各种 `total*`）叠加后才还原完整业务投影。任一层单独都不完整：Hub 不知道份额，core 不知道双边入参形态。判定标准是 §3.3 的折叠完整性，按「同一 `tokenAddress` + `memberId` 的 Hub 事实 + core 事实」联合折叠，不要求任一层自足。
- **组 LP 无第二层**：`periphery.pair` 的组 LP 事实不写任何 core 账本，`prepared − remaining` 恒等于 Router 实际入池量（同 tx 内 Router / Pair 的 `Transfer` 与 `Mint` 日志可对账）。它因此是**单层完整**的：拿到这一条日志即可还原该次组 LP 的备齐量与退回量。
- 其余对象的折叠不变量见 `.scratch/events-spec/02-coverage-matrix.md` §4。

### 7.5 Periphery

本节的接口以 `periphery/src/interfaces/` 为准。

| 对象 | 状态迁移 | 事件类 |
|---|---|---|
| HubStake | 单币 / 原生币输入经 swap 备齐双币后调用 core `stakeLiquidity`，退回剩余 | `HubLiquidityStakedWithToken`、`HubLiquidityStakedWithNative` |
| HubLp | 单币 / 原生币输入经 swap 备齐双币后直接组 LP 发给 `to`，不产生质押记账 | `HubLiquidityAddedWithToken`、`HubLiquidityAddedWithNative` |

Hub 不自建份额 / 治理权 / 等待期账本，也**不折叠** core 的质押状态：它是编排层，状态全部留在 core，自身无存储、无 `view` 账本（报价入口为纯 `view` 试算，不构成账本）。因此 `periphery.hub` 与 `periphery.pair` 两族都没有需要折叠的独立聚合量，只有 §3.1 的编排事实。

---

## 8. 可执行化

1. 每个事件至少一个测试断言：发射条件、发射次数、字段顺序、indexed 布局、**字段取值**。同一事件内两个同类型字段必须由**取值可区分**的夹具断言——把两个实参互换后测试仍通过，等于没有断言。协议上恒等的成对字段免于此条，但必须满足其一并在 `.scratch/events-spec/03-migration-status.md` 的「恒等对」清单登记理由（迁移冻结后该清单并入本文 §7 的对象表，随对象表一起维护）：(a) §6.4 的 `<role>Id` / `<role>` 成对槽位，且该 id 必然等于另一字段（`GroupChatActivated.ownerId` ≡ `groupId`，因为 group-chat 域内 owner 的 actor id 恒为 `groupId`；同理，群 owner 作为操作者时 `AdminChanged.operatorId` / `MemberStatusChanged.operatorId` / `AdminSenderBanChanged.operatorId` ≡ `groupId`，admin 操作时 `operatorId` 为其 memberId）；(b) 1:1 记账使两个字段恒等，或同事件内两个字段的乘积恒等于第三个字段（`StakesMerged.targetGovPower` ≡ `targetLiquidityShares × targetPromisedWaitingPhases`、`prevSourceGovPower` ≡ `liquiditySharesMerged × prevSourcePromisedWaitingPhases`）——后者保留派生值是为了让消费方免于复算，属有意冗余。两个字段只是「本次夹具恰好同值」不构成恒等，必须改夹具让它们分开。

   **`core.stake` 的三个 `caller` 相关字段不构成恒等**，必须有取值可区分的夹具：`caller` 是 `msg.sender`，`memberOwner` 是写入时点 `ownerOf(memberId)` 的快照，两者在「本人直接质押」时同值、在「本人经 Hub 质押」与「第三方代付」时分叉——三种形态都要有夹具，且断言 `caller != memberOwner` 的两组各占其一。`prevPromisedWaitingPhases` 与 `promisedWaitingPhases` 同理：空仓位首次质押时前者为 `0`、后者非零（可区分），追加质押提高等待期时两者都非零且不相等（也要断言）；只用「夹具恰好同值」的用例不算覆盖。

   **两族的派生量都不进字段**：质押的 `prepared − remaining` 恒等于 core `LiquidityStaked` 的实际入池量（§6.9，同一 tx hash 的两层日志联立），组 LP 的 `prepared − remaining` 恒等于 Router 实际入池量（同 tx 内 `Transfer` / `Mint` 可对账）；`remaining*` 在无退款时为 `0`，两族都须有「恰好备齐、无剩余」与「比例失衡、有剩余」两类夹具。

2. 每个仓库维护两份事件表：从 ABI 生成的「事件清单」基线 `script/events/events-baseline.txt`，以及「事件 → 族」映射 `script/events/event-families.txt`。检查器 `<repo>/script/events/check-events.py` 校验族覆盖、根键首字段与 `round` 锚点，并对比 ABI 基线；新增/修改/删除事件必须显式更新两份表。检查器内的族槽位表是 §6.1 的**逐仓切片**，只登记本仓发射的族，全量以本文为准；切片之外的部分（ABI 扫描、基线比对、槽位判定）各仓逐字节相同。`periphery` 建仓自带一份只含 `periphery.hub` 与 `periphery.pair` 两族的切片。各仓 `.github/workflows/ci.yml` 在 push/PR 运行该检查器。
3. 新增或修改事件时，必须同步更新覆盖矩阵与本文的对象模型；只改代码不改模型视为规范缺陷。
4. 事件声明与 emit 点不写注释；语义只写在本文。
5. 事件签名以各仓 `src/interfaces/` 为准；本文不复制签名。
6. 共享事件类的全部发射者必须在本文 §4.2 与 ABI 基线中列明。
7. 顺序测试必须覆盖依赖序（§3.4 第 5 条），包括 `FeeReclassified → FeesSettled`、`FeeReclassified → StakeWithdrawn`/`LiquidityStaked`、`FeesSettled → StakeWithdrawn`、`TokenMinted`/`LaunchCountAdded` → 依赖它们的 `GovRewardMinted`。
8. 累计值测试必须断言 `cumulative == fold`，至少覆盖 `RoundRewardReserved.totalRewardReserved`、`OriginScoresSubmitted.totalFinalScore`、`LaunchCountAdded.issuedCount`、`VerifierVoteRecorded.voteAmountTotal`、`FeesSettled.totalBurnedToken`/`totalParentTokenBurned`、`MemberMinted.totalBurnedForMint`、`VoteCast.voteAmountTotal`/`totalVoteAmount`、`RewardBurned`/`ProposalRewardBurned` 共享的 `totalRewardBurned`、`GovRewardMinted`/`ProposalRewardMinted` 的 `totalRewardMinted`，以及按事件逐个枚举的聚合量：`totalGovPower` 在 `LiquidityStaked`/`BoostStaked`/`Unstaked`/`StakesMerged`；`totalValidBoostShares` 在 `BoostStaked`/`Unstaked`；`totalBoostShares` 在 `BoostStaked`/`StakeWithdrawn`；`totalLiquidityShares` 在 `LiquidityStaked`/`StakeWithdrawn`；`totalWithdrawableLp` 在 `FeeReclassified`/`LiquidityStaked`/`StakeWithdrawn`；`totalFeeLp` 在 `FeeReclassified`/`FeesSettled`。两个 `valid*` 总量必须等于同轮 `Added - Removed`，两个余额/份额总量必须等于 `totalStake` 的同名字段——只断言其中一个锚点不算覆盖。
9. 例外路径测试必须逐条覆盖 E1–E4：
   - E1：`TokenMinted → GenesisTokenCreated`/`TokenLaunched`，事件中的地址与部署地址一致；
   - E2：mock 返回值与预计算不同，事件报告实际返回值；
   - E3：接收方在 `onERC721Received` 中重入 `mint`，外层 `MemberMinted` 仍正确；
   - E4：LP 为 `LpWithdrawn` → `LpExited`。GroupAction 覆盖仅自有和混合来源的自有退款回调视图，Provider-only 不触发退款回调。每个 Provider 来源只更新自身余额并发 `ProviderQuotaRestored`，全部恢复后再统一更新当前行动索引项与关系计数，最后发 `GroupActionExited`。普通自有 `withdraw` 每笔发一条金额事件，归零时再发退出事件。`removeProviderQuota` 覆盖逐成员额度事件、一次汇总退款、退款后的真实归零退出事件及失败整笔回滚。部分撤回不产生 `*Exited`，测试断言事件 emitter 为对应 Executor。
10. 边界成功值必须有测试（恰好等于上限时成功，上限 +1 时失败）：16 个 verification key/value、1024 字节 title/details/description、16 KiB 创建数据、8 个 partner、96/32 字节 name/symbol。
11. §6.11 的声明侧「一参数一行」与发射侧 kv 形式、「一 KV 一行」由各仓 `script/events/check-events.py` 扫描 `src/`、`test/`、`script/` 守护（`log_*` 豁免、零字段事件 `event E();` / `emit E()`）；键名与顺序由同一脚本对照 `out/` 的 ABI 校验（同名事件按声明集合匹配，允许一个名字对应多份声明）。

---

## 9. 不适用范围

- `dex`（UniswapV2 上游源码）：不适用本规范，包括 §6.11 的声明与发射写法；上游源码零修改。
- 测试、脚本、部署产物：不适用事件契约（命名、payload、冻结）；写法（声明与发射）按 §6.11 适用。
- `libs`：当前无事件；若未来新增，自动纳入本规范。
- ERC-20 / ERC-721 等标准事件：声明与语义不进入本规范；写法（声明与发射）按 §6.11 适用。
- 不可变部署参数（constructor / immutable / 一次性 `init`）。
- 派生缓存与链下元数据（必须按 §6.9 可推导，或列入不承诺重建的窄名单）。
- 跨合约业务缺陷的修复实现（如 LP 清仓事件补发）——本规范锁定可观察行为，实现单独立项。

---

## 10. 迁移与冻结

1. 当前迁移允许全面 breaking：改名、改字段、改 indexed、合并/拆分、新增/删除。迁移一次性完成，不保留兼容层。
2. 逐事件迁移记录见 `.scratch/events-spec/01-gap-table.md`；该表是迁移期的权威清单，迁移完成后由各仓 `src/interfaces/`、ABI 基线与本文对象模型接管。
3. 首次对外部署后进入冻结：只增不改；新事实 = 新事件；字段/语义变更 = 新事件名；旧事件保留并标 deprecated。
4. 动态字段上限与 indexed 布局属于事件契约，冻结后同样只增不改。

---

## 11. 参考

- 逐事件迁移记录：`.scratch/events-spec/01-gap-table.md`
- 领域覆盖矩阵与派生缓存：`.scratch/events-spec/02-coverage-matrix.md`
- 接口（精确签名）：
  - `core/src/interfaces/ILOVE20Token.sol`、`ILaunch.sol`、`IMemberNFT.sol`、`IMint.sol`、`IPhase.sol`、`IStake.sol`、`ISubmit.sol`、`IVote.sol`
  - `action/src/interfaces/IActionExecutor.sol`、`IGroupActionExecutor.sol`、`IGroupActionManager.sol`、`IGroupActionJoin.sol`、`IGroupActionVerify.sol`、`IGroupPartners.sol`、`IGroupServiceExecutor.sol`、`ILpExecutor.sol`
  - `group-chat/src/interfaces/IGroupChat.sol`、`IGroupAdmin.sol`、`IGroupMember.sol`、`IGroupChatBanList.sol`、`sources/ban/IGovVotedBanSource.sol`、`managers/IManagerBase.sol`、`managers/ITokenScopeManagerBase.sol`、`managers/IGroupActionChatManager.sol`
  - `periphery/src/interfaces/ILOVE20Hub.sol`（建仓后生效）
- 错误规范：`matt-gov/docs/error-standards.md`（事件与错误的分工：revert 用错误，成功/捕获型失败用事件）
