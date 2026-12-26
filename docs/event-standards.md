# LOVE20BSC 事件规范

## 1. 范围

自有协议事件记录已生效的业务变化，包括协议捕获失败后继续执行的结果。特例见[适用边界](#9-适用边界)。

## 2. 事实与来源

按网络、发射合约地址、部署版本和 `topic0` 选 ABI。按区块、交易和日志顺序处理，用交易哈希和日志下标定位具体日志。

## 3. 语义模型

- **3.1 一条事件一条事实** 记录对象的生命周期、余额、份额、额度或配置变化。写清各字段的主体、范围、单位和取值时点。新增独立事实用单独的事件。
- **3.2 状态重建** 模块规格说明如何结合业务事件、标准日志和部署参数还原状态，列明仍需查询的值。可变配置须能追踪变更。
- **3.3 累计对账** 同一版本和统计范围内，覆盖所有改变总量的路径。每笔变化只计一次，与对应时点的账本核对。

### 3.4 批量与顺序

- 写入后发对应事件。批量按确定顺序逐项记录，入参指定顺序时遵循入参。通常先父事件再明细。依赖明细、创建结果或外部返回值的汇总随后发出，如构造时的 `TokenMinted` 早于 Launch 登记事件。
- 转账或铸造回调可能插入其他日志。测试回调可见状态和嵌套操作，确认外层事件仍对应原对象。[退出顺序](#44-正常退出与仓位生命周期)

### 3.5 失败

回滚会撤销相应日志，按[错误与回滚标准](error-standards.md)处理。仅在捕获异常且业务继续时发 `<对象>Failed`，记录失败对象和有界错误指纹，如摘要与长度或定长前缀。

## 4. 发射归属

### 4.1 状态所有者

状态所有者在接口声明事件，按实际写入发射。编排合约只记录自己的结果。通过 `delegatecall` 执行的库用状态所有者的声明，测试断言实际发射地址。Action 与 Periphery 的 `vm.expectEmit` 用含地址的五参数形式。链群激活、停用和描述变更查 `GroupManager`，激活状态以最近一次激活或停用为准。

### 4.2 共享事件类

跨合约共用事件须共享声明、字段与语义。按运行时发射者区分业务域。

- `MemberRewardMinted` 区分 LP、链群行动和链群服务执行器，分别核对结算轮、铸造、销毁与实收。链群行动的 `burnAmount` 为零，服务销毁明细与汇总只计一次。
- `TokenGroupActivated` 和 `GroupActionChatActivated` 分别用于社区和行动。按 Manager 区分主群与治理群，按代币、可选行动编号和群聊 NFT 编号关联。[群聊管理器](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/04-autonomous-chat-managers.md)

### 4.3 发起人与调用者

区分业务身份、直接调用者和收款人。代付或转调时按需分别记录 `caller` 和 `memberOwner`。核对历史时用事发时的身份与持有人。

### 4.4 正常退出与仓位生命周期

无金额的 `*Exited` 是该成员此次退出的终态标记，排在金额变化、退款和额度恢复之后。部分撤回仍保留参与量时只发撤回事件。

| 路径 | 顺序与可见状态 |
| --- | --- |
| LP 清仓 | `LpWithdrawn` → `LpExited`，覆盖全额撤回和退出 |
| 链群行动仅自有资金 | 清账归零、更新当前索引与群归属计数，再退款并发 `GroupActionWithdrawn`，最后发 `GroupActionExited` |
| 自有与资助混合退出 | 清自有账并退款，此时回调仍能读到提供者、已用额度及参与关系。发 `GroupActionWithdrawn` 后恢复额度、解除绑定并发 `ProviderQuotaRestored`，再更新索引与计数，最后发退出事件 |
| 仅资助额度退出 | 从恢复额度开始，资助代币继续托管。更新索引与计数后发退出事件 |

提供者按 `memberIds` 顺序发 `ProviderQuotaAdded` 或 `ProviderQuotaRemoved`。`amount` 是本次变化量，`quotaAmount` 是操作后的授权总额。撤销已用额度时先发 `GroupActionWithdrawn` 记录已用量，再以整笔退款额和零授权余额发 `ProviderQuotaRemoved`。整批记账后，为参与量归零的成员清理索引、更新群归属计数。汇总退款成功后，仅为这些成员按输入顺序发退出事件。[资助额度与退出](https://github.com/LOVE20BSC/action/blob/main/docs/specs/07-group-join.md#资助额度与退出)

## 5. 命名

用 PascalCase 表达对象和已完成的动作，逆操作用对称词根，配置变更通常用 `<对象>Changed`。同一发射者的事件名须可区分。业务字段直接声明，避免通用键值容器和调试事件。

## 6. 字段与写法

### 6.1 字段顺序

默认按根键、父对象链、本对象、角色、数值、文本或枚举排列。下表约定首字段和相对顺序，允许中间有其他字段。具体布局见[各仓基线](#8-验证)。

| 事件族 | 根键与位置约定 |
| --- | --- |
| `core.token`、`core.member`、`core.phase` | 发射合约标识根对象，阶段同步从 `phase` 开始 |
| `core.registry`、`core.round`、`core.stake`、`core.proposal`、`core.distributor` | `tokenAddress` 在前，若有 `round` 则在其后。`ProposalCreated` 的创建轮查 Submit 元数据 |
| `action.config`、`action.group`、`action.registry`、`action.round` | `tokenAddress` 在前。链群的 `phase` 或 `round` 及登记、轮次族的 `round` 在 `actionId` 后 |
| `action.participation` | `tokenAddress` 或 `serviceTokenAddress` 在前，`round` 在 `memberId` 后 |
| `action.relation`、`action.quota` | 关系从 `groupId` 开始，`phase` 在 `parentId` 后。额度按 `quotaTokenAddress`、`groupId`、`memberId` 索引，附 `providerId` |
| `action.verification` | `tokenAddress` 在前，`round` 在相应的行动、链群或成员键之后 |
| `action.partners`、`action.service` | 分别从来源社区和服务社区开始，`round` 在对应的 `sourceActionId` 或 `serviceActionId` 后 |
| `gc.management`、`gc.ban-vote`、`gc.message`、`gc.plugin` | `groupId` 在前，消息的 `phase` 在 `sender` 后，插件失败的 `phase` 在 `messageId` 后 |
| `gc.link` | `tokenAddress` 在前，按需带 `actionId`，再关联群聊的 `groupId` |
| `periphery.hub`、`periphery.pair` | 质押从 `tokenAddress` 开始，组 LP 从 `pairAddress` 开始 |

| 字段 | 规则 |
| --- | --- |
| 6.2 身份 | 同一角色先 ID 后地址。区分来源、服务与行动社区。链群参与用 `providerId = 0` 表示自有来源。可选引用按需给出存在标记，如 `hasQuote`。[角色命名](naming-standards.md#十跨仓术语) |
| 6.3 索引 | 禁止匿名事件和索引动态字段。最多三个 `indexed`，优先根键、主对象和业务身份。融合保留双方 ID，验证者投票优先候选人，群聊管理兼顾对象与操作者 |
| 6.4 金额与时间 | 代币、单位、方向与收款人须可确定。与标准转账日志对账。区块高度和时间戳取链上元数据，只另记业务时间。文本用字符串，其他值用对应类型 |
| 6.5 配置 | 初始化记初值。变更先新后旧，整组替换保持组内顺序，旧值可唯一推出时可省略。阶段长度快照按当前阶段、下一阶段排列 |

### 6.6 动态字段

文本、回调数据和数组写明单位、单项长度和条数上限。按模块常量或部署参数测试恰好到达和超过上限的行为。评估最大编码体量和日志成本，用[标准工具链](dev-standards.md#31-工具链)编译和测试。

| 字段 | 规则与易错点 |
| --- | --- |
| 6.7 累计量 | 累计事件给出增量与当时的后置值。`VoteCast` 的 `voteAmountTotal` 为成员该轮累计，`totalVoteAmount` 为社区该轮累计。仅有增量时注明推导方法，如用 `PromisedWaitingPhasesIncreased.govPowerAdded` 累加社区治理权 |
| 6.8 推导值 | 省去可唯一推导的冗余字段。保留计数、存在标记或快照时，与明细一起验证，如 `mentionedSenderCount` 和 `SenderMentioned`。追加时 `GroupActionJoined.verificationValues` 为空表示沿用原值 |
| 6.9 派生缓存 | 区分时点快照与实时估算。`FeeReclassified.sqrtKOfLp` 为重分类时的基线，同一交易中可能再次刷新 |
| 6.10 注释 | 业务含义放在模块规格，特殊值和顺序约束按[注释约定](dev-standards.md#53-注释)注明 |

### 6.11 声明与发射写法

- 有字段时，声明的 `event E(` 与 `);` 各自成行，每个参数独占一行。发射用具名参数，`emit E({` 和 `});` 各自成行，每个键值一行，键名与顺序和声明一致。单字段同样适用。
- 零字段用单行 `event E();` 和 `emit E();`。自有测试、mock、脚本及其标准事件遵守相同写法，`forge-std` 的 `log_*` 日志工具除外。

## 7. 跨模块对账

- `RewardCancelled` 与 `ProposalRewardCancelled` 共同改变社区的 `totalRewardCancelled`。治理激励核对投票与加速两部分，代币铸造和发射次数增加先于相应汇总。[Mint](https://github.com/LOVE20BSC/core/blob/main/docs/specs/07-mint.md)
- 按重分类、费用结算和仓位变化的依赖顺序核对，分别计算 `totalBoostShares`、`totalBoostPower` 和 `totalGovPower`。[Stake](https://github.com/LOVE20BSC/core/blob/main/docs/specs/04-stake.md)
- 得分提交核对本批人数与 `totalActionFinalScore`。服务分配核对合伙人、提供者明细和转账、销毁，再按 `MemberRewardMinted`、`ServiceRewardsDistributed` 的顺序核对汇总。[链群服务](https://github.com/LOVE20BSC/action/blob/main/docs/specs/06-group-service-executor.md)
- Hub 质押与 Core 的 `LiquidityStaked` 对账，组 LP 与 Router 对账。入池量和退款顺序见 [Hub 事件](https://github.com/LOVE20BSC/periphery/blob/main/README.md#事件)。

## 8. 验证

1. 核对接口声明、实际发射点和消费方。各仓 `script/events/` 下的 `event-families.txt` 维护分族，`events-baseline.txt` 记录发射者、字段、顺序与索引。[Core](https://github.com/LOVE20BSC/core/tree/main/script/events) · [Action](https://github.com/LOVE20BSC/action/tree/main/script/events) · [Group Chat](https://github.com/LOVE20BSC/group-chat/tree/main/script/events) · [Periphery](https://github.com/LOVE20BSC/periphery/tree/main/script/events)
2. 按仓内要求构建，运行 `python3 script/events/check-events.py`。审查差异并确认接口变化后再更新基线。行为测试覆盖发射者、取值、顺序、累计量、边界、退款回调、失败捕获与整批回滚。

## 9. 适用边界

ERC 标准事件遵循原标准。DEX 固定上游代码保持来源写法。独立工具 `BatchTransfer` 的批次汇总按[工具接口](https://github.com/LOVE20BSC/tools/blob/main/src/interfaces/IBatchTransfer.sol)与本仓测试验证。测试和部署脚本的辅助日志只适用写法约定。

## 10. 版本兼容

部署并被外部使用后，事件签名、字段名与顺序、索引布局、含义和动态上限按兼容性约定冻结。新增事实用新事件，改变既有含义或布局时采用可区分的新事件名，按所在仓的版本策略处理旧事件和消费方。
