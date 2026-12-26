# Action 迁移变更清单

> 架构状态更新于 2026-12-10。本文中的 ActionTarget、通用加入登记和奖励路由记录对应当时的迁移方案。直接 Proposal Executor 的现行边界见 [ADR-007](../../docs/adr/007-direct-proposal-executor.md) 与[当前 Action 规格](https://github.com/LOVE20BSC/action/blob/main/docs/specs/README.md)。本页只保存迁移差异和历史依据，不描述当前 ABI 或实现。

本文档列出 BSC Action 相对于 LOVE20TKM 旧协议的所有变更。保留项直接引用旧代码位置，避免重复描述。

> 本文记录迁移当时的新旧对照。标识符回写口径（2026-11-01 定）：「旧 → 新」对照列和记录迁移当时状态的叙述保留旧名，不逐一回写；描述当前 ABI 或当前行为的句子随改名回写（如「轮次轴分层」段里守卫所覆盖的入口名）。当前 ABI 与命名以 `action/src/interfaces/`、[Action 当前规格](https://github.com/LOVE20BSC/action/tree/main/docs/specs) 与 [`naming-standards.md`](../../docs/naming-standards.md)（§14 进度）为准。

> **历史边界**：下文涉及 `ActionTarget`、旧 `target`/`targetMode`、统一加入登记或旧奖励路由的段落，均是迁移阶段的历史对账与审查证据。它们保留当时的接口、路径和发现，不描述当前 Action ABI 或实现，也不构成新增 Executor 的接入要求。当前实现请从 [ADR-007](../../docs/adr/007-direct-proposal-executor.md)、[Action 当前规格](https://github.com/LOVE20BSC/action/tree/main/docs/specs) 和 `action/src/interfaces/` 重新核对。

旧文件名下的白皮书版本也可按提交查阅。 [原白皮书章节 ACTION_TARGET.md](https://github.com/LOVE20BSC/action/blob/a2d38f3d078e79c8140729496cbfd6eec15024f9/docs/ACTION_TARGET.md) · [现行行动流程](https://github.com/LOVE20BSC/action/blob/main/docs/specs/00-action-model.md)

## 服务合伙人改名（2026-12-06）

`recipient` 在本仓同时承载两种语义，本次把「链群 owner 服务份额的分账对象」统一为 `partner`。**该角色涉及的 selector、事件 topic0 与错误 selector 全部变化，旧 ABI 不可复用**：

- **词义冲突**：`core` 的 `Mint.mintProposalReward(..., address recipient)` 用 `recipient` 表示「铸造或转账的收款地址」，`periphery` 的 `ZeroRecipientAddress()` 同理，都是流向语义；本仓的 `recipientId` 是群主在服务分账里指定的一方，是角色语义。同一路径两个意思，与 `naming-standards.md` §十「接收人」条目直接冲突。中文文档一直写「合伙人」，库内部也已经是 `partnershipBudget` / `_actionPartnershipBudget`，ABI 与两者都不一致。
- **改名范围**：接口 `IGroupRecipients` / `IGroupRecipientsEvents` / `IGroupRecipientsErrors` → `IGroupPartners*`；库 `GroupServiceRecipients` → `GroupServicePartners`，结构体 `RecipientTable` → `PartnerTable`；事件 `RecipientsChanged` → `PartnersChanged`、`RecipientPaid` → `PartnerPaid`；常量 `MAX_RECIPIENTS_PER_ACTION` → `MAX_PARTNERS_PER_ACTION`、`MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP` → `MAX_PARTNER_ACTIONS_PER_TOKEN_GROUP`；错误 `TooManyPartners`、`PartnerActionsLimitExceeded`、`PartnerArrayLengthMismatch`、`PartnerIsGroupId`、`ZeroPartnerRatio`、`PartnerRewardAlreadyMinted`、`ZeroPartnerReward`；入口 `setPartners`、`partners`、`partnerRatio`、`partnerReward`、`mintPartnerReward`、`mintPartnerRewards`、`mintPartnerRewardBySourceActionIdByGroupId`、`groupIdsByPartnerId`、`actionIdsByGroupIdByPartnerId`、`groupIdsWithPartnerRewardByPartnerId`、`actionIdsWithPartnerRewardByGroupIdByPartnerId`；存储字段 `partnerIdsHistory`、`partnerGroupIdsByPartnerId`、`partnerActionIdsByGroupIdByPartnerId`；事件族 `action.recipients` → `action.partners`。
- **同步**：`script/deploy/11_deploy.sh`（库名）、`21_check.sh`、`31_verify.sh`（库名、源文件路径与环境变量 `GROUP_SERVICE_PARTNERS_LIBRARY_ADDRESS`）、`script/network/anvil31337_dev/addresses.action.params`、`script/events/{events-baseline,event-families}.txt` 与 `check-events.py` 的 `FAMILIES` 表、`matt-gov/registry/errors.{md,json}`（由 `script/check_errors.py` 重新生成）、[06](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/06-service-executor.md)、[00](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/00-executor-interface.md)、[03](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/03-participation.md)、[05](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/05-group-action-executor.md)、[07](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/07-minting.md)、[08](https://github.com/LOVE20BSC/matt-gov/blob/a96a42d0ad464f92e138aab391d0feb6abcce59b/docs/specs/action/08-testing.md)、[event-standards](../../docs/event-standards.md) 的族表与槽位表、[error-standards](../../docs/error-standards.md)、[acceptance](../../docs/acceptance.md)、`docs/GLOSSARY.md`（锚点 `#recipient` → `#partner`）、`action/README.md`、`action/docs/GROUP_SERVICE.md`。
- **验收影响**：链下按旧 selector 调用领取入口、按 `RecipientsChanged` 的 topic0 订阅、或按 `action.recipients` 族建索引都会落空；`interface-dev` / `interface-test` 需重导 ABI 并同步术语。

## 群生命周期轮次轴与验证者比例边界（2026-11-10）

本轮把群生命周期的轮次轴统一到投票轮，并收紧服务 Proposal 的验证者比例；**事件字段语义与若干 revert 口径变化，链下解码与错误表须同步**：

- **群生命周期改用投票轮**：`activatedRound` / `deactivatedRound` 由加入轮（`currentPhase - 1`）改为投票轮（`currentPhase()`），`activateGroup` / `deactivateGroup` / `setGroupConfig` 的 `round` 参数与 `GroupActivated` / `GroupDeactivated` / `GroupConfigChanged` 的 `round` 字段同轴改写；`descriptionByRound` 的 `round` 也是投票轮。原因：`activatedRound` 只服务「同一轮不可停用」的相等判定，投票轮与激活事实同源；混用两种轴会让同一个描述历史出现两个键单位。
- **激活不再要求加入轮已开放**：唯一前置条件是行动已创建（`createdRound != 0`），因此首个可加入轮之前（含创建轮）即可激活；不再经 `currentJoinRound()` 门控（此前 `phase < 2` 会回 `RoundNotStarted(1, 0)`）。停用只在激活当轮被拒，之后任意轮次可停用并全额取回押金——下一轮撤出后群已不激活、任何成员都无法 `join`，代价由撤出者自负。
- **`publicVerifierRatio` 收为 `(0, 1e18)`**：创建回调对 `== 0` 与 `>= 1e18` 都回滚 `InvalidRatioForPublicVerifier(value)`（此前只拒绝 `> 1e18`）。两侧闭合后删除「分子为零却按取整为零上报」的成员级分类：零额只剩 `ZeroRewardWeight` 与轮级 `MemberRewardPoolEmpty`（比例边界与结算后果见 [06](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/06-service-executor.md#权重)）。
- **零分母轮的错误口径**：轮级分母为零时已按轮加入的成员结算回滚 `MemberRewardPoolEmpty(tokenAddress, round)`，未按轮加入的成员仍回 `ZeroRewardWeight`（判定次序见 [06](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/06-service-executor.md#权重)）。
- **LP 加入的行动归属**：`LpExecutor.join` 在参数校验后先判本 Executor 的创建记录，未创建的行动回 `ActionNotCreated(tokenAddress, actionId)`；此前非首次加入分支会走到零地址 join token 的 `safeTransferFrom`，靠 OpenZeppelin 的 `extcodesize` 检查偶然回滚。群行动的 `maxJoinAmount` 对未创建行动返回 `0`，不再对零地址调 `totalSupply()`。
- 同步：[02](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/02-phase-model.md)（群生命周期旁路家族）、[05](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/05-group-action-executor.md)（激活/停用、描述快照、事件、状态口径、错误行）、[06](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/06-service-executor.md)（比例边界、结算三分）、[07](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/07-minting.md)（错误表与 `ZeroRewardWeight` 定义）、[04](https://github.com/LOVE20BSC/matt-gov/blob/6f3792e588798cabf4d3cb1b4dbc01bf443e9692/docs/specs/action/04-lp-executor.md)（join 错误行）、[acceptance](../../docs/acceptance.md)（验证者撤销口径）；实现与测试在 `action` 仓，错误目录由 `script/check_errors.py` 重新生成。
- 验收影响：链下若按旧的加入轮语义解码三个群事件的 `round`、按 `descriptionByRound(joinRound)` 读描述快照、或构造 `publicVerifierRatio == 0` / `== 1e18`，都会读到不同结果或直接回滚，需同步升级。

## ActionTarget 构造注入（2026-11-07）

`ActionTarget.init(address)` 改为 `constructor(address mintAddress)`，与 core 卷 `DEP-01` 同型，**ABI 变化（删除 `init` 与 `initialized()`，删除错误 `AlreadyInitialized()`），旧 ABI 不可复用**：

- 构造函数只收 Mint 地址，并在构造期从 Mint 读取 `VOTE_ADDRESS`、`SUBMIT_ADDRESS`、`MEMBER_NFT_ADDRESS`、`PHASE_ADDRESS` 保存，同时保存 `MINT_ADDRESS`；五个绑定在同一笔部署交易内固化，不再存在「部署后第一笔交易被抢跑」的初始化窗口。core 为跨仓、部署时已落地的依赖，构造期读取其 getter 属于 `dev-standards` §5.4 的跨仓既有地址边界，不是同批部署例外。
- 5 个存储字段一个不减；`bool initialized` 只占 1 字节，与 `PHASE_ADDRESS` 打包在 slot 4（`PHASE_ADDRESS` 位于 `4:0`、`initialized` 位于 `4:20`），删除后只释放 slot 4 的 offset 20，后续 mapping 槽位不变，仍为 5–11（`forge inspect ActionTarget storageLayout` 实测）。不做 `code.length`、不保存部署者、不做零地址校验，校验责任在部署脚本。
- 同步：`IActionTarget` 删除 `init`/`initialized` 声明，`IActionTargetErrors` 删除 `AlreadyInitialized`；`DeployAction.s.sol` 改构造参数并删除「`!initialized()` → `init` → `initialized()`」断言（保留广播前 Mint 派生复核与部署后五项绑定复核）；`21_check.sh` 退休 `initialized()` 断言；`31_verify.sh` 以 `constructor(address)` + `MINT_ADDRESS` 回填构造参数，并新增载入 `addresses.core.params`；`deploy_scripts_test.py` 对 ActionTarget 增加 1 槽逐槽校验。
- 规格：[当时的 ActionTarget 规格](https://github.com/LOVE20BSC/matt-gov/blob/598c3844190abb073ec8aa1515af83635e51419a/docs/specs/action/01-action-target.md)、[00](https://github.com/LOVE20BSC/matt-gov/blob/598c3844190abb073ec8aa1515af83635e51419a/docs/specs/action/00-executor-interface.md)、[07](https://github.com/LOVE20BSC/matt-gov/blob/598c3844190abb073ec8aa1515af83635e51419a/docs/specs/action/07-minting.md)、[08](https://github.com/LOVE20BSC/matt-gov/blob/598c3844190abb073ec8aa1515af83635e51419a/docs/specs/action/08-testing.md) 的 `init`/`initialized`/`AlreadyInitialized` 描述同步改写；组织规范 §5.4 补跨仓派生边界与固定部署全序。

## 本轮投票行动改名与按执行器查询（2026-11-06）

`ActionTarget` 的本轮投票查询改名并新增按执行器过滤入口，**`votedActions` 的 selector 变化，旧 ABI 不可复用**：

- `votedActions(tokenAddress, round, offset, limit, reverse)` → `votedActionIds(...)`，参数与返回形态（`actionIds[]`、`executors[]`、`totalCount`）完全不变。理由：读函数返回整数 id 数组时按 §7.2 的载荷记号写 `Ids`（同 `proposalIds`、`actionIds`），裸 `actions` 读不出返回的是 id 而不是行动记录；`actions` 这个裸集合名已被「本代币全部已关联行动」占用。
- 新增 `votedActionIdsByExecutors(tokenAddress, round, executors[]) returns (actionIds[], actionExecutors[])`：同一轮有票行动中，保留 executor 属于给定集合的行动，全量返回、不分页。Key 为集合语义，故按 `By<Key>` 写复数 `ByExecutors`，入参同名 `executors`；返回列命名 `actionExecutors`（与 `actionIds` 同为 `action*` 载荷前缀，且避开与入参 `executors` 的作用域冲突），与 `actionIds` 逐项对齐。
- **实现走只读遍历**：复用 `_boundActions` 的同一枚举路径（Vote 的本轮有票列表 → 按 `executorByActionId` 筛掉未绑定项），再用集合成员判定过滤；顺序沿用本轮投票列表原序，给定集合为空返回空数组，入参重复的 executor 不产生重复项。不新增 `mapping(executor => mapping(round => uint256[]))` 存储索引：每轮行动数上界由 core 的推举资格约束（每个成员每轮最多推举一个提案），遍历成本有界；存储索引会让每次投票多一笔写入、增加存储布局与字节码，换来的只是省掉一次已存在且有界的枚举。
- 同步：`IActionTarget` 声明、`ActionTarget` 实现、`GroupServiceExecutor._votedGroupActions` 调用点（改为直接传入 `[GROUP_ACTION_EXECUTOR_ADDRESS()]` 单元素集合，删除全量 `executors[]` 与本地两趟过滤循环）、`ActionTarget.t.sol` / `ActionTargetEdgeCases.t.sol` / `ActionTargetFuzz.t.sol` / `ActionTargetRealIntegration.t.sol` 调用与用例名、`GroupServiceMocks` 的 `votedActionIdsByExecutors` 与 `setVotedActionIds`、[当时的 ActionTarget 规格](https://github.com/LOVE20BSC/matt-gov/blob/d16a053c058f28c6fd802d6121d2896c907849b0/docs/specs/action/01-action-target.md)、[06](https://github.com/LOVE20BSC/matt-gov/blob/d16a053c058f28c6fd802d6121d2896c907849b0/docs/specs/action/06-service-executor.md)、[08](https://github.com/LOVE20BSC/matt-gov/blob/d16a053c058f28c6fd802d6121d2896c907849b0/docs/specs/action/08-testing.md)。
- 不变：`actionIdsByExecutor`、`actions`、存储布局与事件；`votedActions` 的旧名在本文「迁移变更清单」的历史叙述中保留，不回写。
- 下游 `group-chat/lib/action` 的 vendored 副本已随子模块指针升级（`group-chat@c010158`，其 `lib/action` = `1750118`）同步为新名，不再有待同步的旧名残留。

## 错误 ABI 收敛（2026-11-05）

错误卷 `action-error-review-2026-11` 的 W1 窗口落地，**selector 变化，旧 ABI 不可复用**：

- 全协议新增 selector **值** 8 个：`InsufficientTargetDataItems(uint256,uint256)` `0xa2e9b41f`、`TooManyTargetDataItems(uint256,uint256)` `0xa87702a7`、`ZeroMinJoinAmount()` `0x155083e4`、`ZeroGroupId()` `0x32002782`、`RoundVerifierLocked(address,uint256,uint256,uint256)` `0x08010030`、`ZeroEffectiveJoinAmount(address,uint256,uint256)` `0xcf075bed`、`ZeroFinalScore(address,uint256,uint256)` `0xd4553417`、`ZeroRewardWeight(address,uint256,uint256)` `0x7a448f07`。
- action 侧 ABI 净增 **10** 个（84 → 90）：上述 8 个，加上与 core 同签名的 `MemberRewardPoolEmpty(address,uint256)` `0x86b94627` 与 `MemberRewardRoundedToZero(address,uint256,uint256)` `0xd632d7c1`。
- 删除 4 个 action 侧旧 selector：`TargetDataLengthMismatch(uint256,uint256)`、`InvalidMinJoinAmount(uint256)`、`VerifierAlreadyLocked(address,uint256,uint256)`、`MemberActionRewardUnavailable(address,uint256,uint256,uint256)`（`TargetDataLengthMismatch` 已随子模块指针升级在当前 vendored 副本中消失，副本为 `group-chat@c010158` / `lib/action` = `1750118`）。
- 语义不变、只改声明字段名（selector 不变）：`ScoreCountExceeded` 第三参数 `memberCount` → `maxCount`，`DistributionOverflow` 第二参数 `available` → `limit`，`ProposalNotVoted` 第一参数 `proposalId` → `actionId`。
- core 的 `MemberHasNoVote`（治理票）不变；`MemberRewardPoolEmpty` / `MemberRewardRoundedToZero` 继续与 core 同名同签名。
- **链下 SDK / 索引器必须按 [`registry/errors.md`](../../registry/errors.md) 重新生成错误 ABI**，不要复用旧 selector。

## Target Data 长度常量不派生（2026-11-05）

`targetData` 的字段下标与长度改为私有常量（`SLOT_PAYLOAD_START`、`SLOT_JOIN_TOKEN` … `SLOT_VERIFICATION_INFO`），但**长度常量保持字面量，不用派生式 `LEN = LAST_SLOT + 1`**：实测 solc 0.8.37 不把该派生式折叠成常量，`LpExecutor` 增加 58 字节、`GroupServiceExecutor` 增加 59 字节，因此放弃派生。

代价是长度常量与字段下标之间为**人工保持一致的耦合**——`GroupActionManager` 的 `TARGET_DATA_MIN_LENGTH = 6` / `TARGET_DATA_MAX_LENGTH = 7`（对应第 `1`～`5` 项必需、第 `6` 项可选验证信息）、`LpExecutor` 与 `GroupServiceExecutor` 的 `TARGET_DATA_LENGTH = 4`、`ActionTarget` 的 `TARGET_DATA_LENGTH = 1`（仅 executor 槽位）。增删任一 `targetData` 字段时必须同步修改对应长度常量，评审逐处核对取值与字段区间。长度常量按执行器各自持有、不跨执行器共享，因为四个入口的项数边界本就不同（`ActionTarget` 1、LP / GSE 4、GAE 6~7）。数值本身是 ABI 契约，改动即改变回滚载荷，见 [04](https://github.com/LOVE20BSC/matt-gov/blob/26b317967c1e9c99faa8fa4850aafce3dd85e306/docs/specs/action/04-lp-executor.md)、[05](https://github.com/LOVE20BSC/matt-gov/blob/26b317967c1e9c99faa8fa4850aafce3dd85e306/docs/specs/action/05-group-action-executor.md)、[06](https://github.com/LOVE20BSC/matt-gov/blob/26b317967c1e9c99faa8fa4850aafce3dd85e306/docs/specs/action/06-service-executor.md)。

## 群配置与收款表改名（2026-10-31）

两处命名收口，均为破坏性 ABI 变更：

- `updateGroupConfig` → `setGroupConfig`：`IGroupActionManager` 声明、`GroupActionManager` 库、`GroupActionExecutor` 转发、两个测试文件、`specs/action/05`、`08` 与本文。同类「配置写入」只有一个 `setRecipients`，它已是 `set<配置对象>` 且与 getter `recipients()` 同词干；生命周期（`activateGroup` / `deactivateGroup`）与额度（`addProviderQuota` / `removeProviderQuota` / `withdrawProviderQuota`）按动词表各自成类，不参与本条。事件 `GroupConfigChanged` 不变。
- `RecipientTableChanged` → `RecipientsChanged`：`IGroupRecipients` 声明、`GroupRecipients` 发射、`GroupServiceRecipients.t.sol` 两处、事件基线与族映射、`event-standards` §6.1/§6.8/§7.2、`specs/action/06`。函数与 getter 都是 `setRecipients`/`recipients`，只有事件用了库内部结构体名 `RecipientTable`，事件宾语与函数不一致；payload、indexed 布局与 `action.recipients` 族槽位不变。
- 不变：`setRecipients` 函数名、`RecipientTable` 结构体类型名（库内部类型，不进 ABI）。

## 批量查票改名（2026-10-31）

`IGroupActionVerify` / `IGroupActionExecutor` 的批量查票入口改名，**selector 变化，旧 ABI 不可复用**：

- 旧：`votesByVerifierIds(address tokenAddress, uint256 actionId, uint256 round, uint256[] verifierIds) returns (uint256[] voteAmounts)`
- 新：`voteAmountsByVerifierIds(address tokenAddress, uint256 actionId, uint256 round, uint256[] verifierIds) returns (uint256[] voteAmounts)`
- 理由：§9 规定投出的票数写 `VoteAmount` / `VoteAmounts`，禁止裸 `votes`（分不清标量与数组）。原名的返回值本来就叫 `voteAmounts`，状态变量也叫 `voteAmountByApplicationId`，只有函数名还在用 `votes`；§6 / §7.3 曾把它当作 `By<Key>Ids` 的正例，属规范内部冲突，按 §9 收口。
- 同步：`GroupActionVerify` 库函数、`GroupActionExecutor` 转发、`IGroupActionVerify` 声明、`GroupActionVerifyFlow.t.sol` 两处调用、`specs/action/05`、`specs/action/08` 与 `naming-standards.md` §6 的例子。
- 不变：入参 `verifierIds`、返回名 `voteAmounts`、按轮解析申请的语义；`By<Key>Ids` 的 Key 仍与入参同名。

## 构造函数收敛与 immutable（2026-10-31）

三个 Executor 从「无参部署 + `init`」改为构造函数绑定，并删除 `initialized()`：

- 构造函数：`LpExecutor(actionTargetAddress)`、`GroupActionExecutor(actionTargetAddress, splits)`、`GroupServiceExecutor(groupActionExecutorAddress)`。GroupService 的 ActionTarget 从 GroupActionExecutor 的 `ACTION_TARGET_ADDRESS()` 反查，其余 Executor 只收 ActionTarget；Stake 经 `ActionTarget.VOTE_ADDRESS()` → `Vote.STAKE_ADDRESS()` 反查，MemberNFT / Phase / Vote / Launch / PairFactory 再从 Stake 派生。
- ABI：删除 `initialized()`；`IActionExecutor` 暴露 `STAKE_ADDRESS()` / `MEMBER_NFT_ADDRESS()` / `PHASE_ADDRESS()`，`GroupActionExecutor` 在 `IGroupActionExecutor` 另暴露 `VOTE_ADDRESS()`，`GroupServiceExecutor` 在 `IGroupServiceExecutor` 另暴露 `LAUNCH_ADDRESS()` / `MINT_ADDRESS()`，`LpExecutor` 保留 `PAIR_FACTORY_ADDRESS()`；这些 Executor 专属 getter 由 `21_check.sh` 回读核对。SDK、索引器与部署脚本需按新构造参数与 ABI 重新生成。
- `MemberOwner.sol` 保留为跨仓共享原语（`MemberOwner.ownerOrZero`），group-chat 的 `@action/MemberOwner.sol` import 不变。
- 外部库函数因 `GroupActionStorage.Protocol` 参数改变 ABI（仅内部链接，无外部消费者）。
- 存储：`GroupActionStorage.Layout` / `GroupServiceStorage.Layout` 删除冻结地址与 `initialized`，`SPLITS` 与业务映射整体前移；本仓无生产部署，Layout 变更须整体重新部署（见 [05](https://github.com/LOVE20BSC/matt-gov/blob/46d0637c3b4f8cd7db432303e71d39302a3db976/docs/specs/action/05-group-action-executor.md) / [06](https://github.com/LOVE20BSC/matt-gov/blob/46d0637c3b4f8cd7db432303e71d39302a3db976/docs/specs/action/06-service-executor.md)）。
- 部署脚本：`DeployAction.s.sol` 与 `31_verify.sh` 回填新构造参数；`21_check.sh` 按产物 `immutableReferences` 回填链上 immutable 槽后再逐字节比对，并逐个回读构造派生的地址。

## 轮次轴分层（2026-10-31）

`GroupActionRoundAxis` / `LpRoundAxis` 回归纯换算：只保留 `joinRound` / `verifyRound` / `mintRound` 与 `joinRound` / `mintRound`，不 import 错误接口、不 `revert`。未开始守卫按属主归位：`GroupActionManager.currentJoinRound` 覆盖 `GroupActionJoin` 的 `join` / `withdraw` / `exit` / `removeProviderQuota`（群激活与群配置已改用投票轮 `currentPhase()`，不再经本守卫）；`GroupActionVerify.currentVerifyRound` 覆盖 `GroupActionVerify.submitOriginScores`、GAE / GSE 的 `currentVerifyRound()` public getter 与 GSE `setRecipients` 的轮次实参。`ExecutorBase` 的 `currentVoteRound` / `currentJoinRound` / `currentMintRound` 仍是 ABI 守卫层，按周期调用 `_joinRound` / `_mintRound`。

- ABI 不变：`RoundNotStarted(uint256,uint256)` selector `0xea74f32b`、载荷 `(1, 0)`；错误声明仍只有 `IActionExecutorErrors` 一处，不新增 declarations。
- 行为不变：两个 helper 都是 `internal`，编译期内联，不产生库间 DELEGATECALL；因内联，GAE / GSE 的 runtime 各增加 53 字节，三个 Executor 仍远低于 24,576。
- registry 的 `RoundNotStarted` revert site 收敛为 `ExecutorBase` 三处、`GroupActionManager`、`GroupActionVerify`；轴库与 GAE / GSE 不再直接出现该 revert。

## 参数顺序统一（2026-10-31）

对外签名统一为 `round`/`rounds` 在 `memberId` 之前：`isJoinedByRound`、`memberReward`、`mintMemberReward`、`verificationInfosByRound` 改为 `(tokenAddress, actionId, round, memberId)`；`mintMemberRewards` 改为 `(tokenAddress, actionIds[], rounds[], memberId)`。单轮入口的 selector 不变（三个 `uint256` 同型，仅解码顺序变化），因此旧 ABI 编码不会报错、只会把 `memberId` 当 `round`——前端、索引器与本地脚本必须按新 ABI 重新生成；`mintMemberRewards` 的 selector 由 `0xca7a9a12` 变为 `0xb43cd2aa`，旧 ABI 不可复用。内部辅助同步重排：`_registerMembership`、`_applyVerificationInfos`、`_emitLpWithdrawn`、`_verificationValues`、`_replaceApplication`、`_emitVerifierApplicationSubmitted` 均为 `round` 在 `memberId`/`verifierId` 之前，荷载与标志留在其后；`distribution` 的 `round` 移到 `groupReward` 之前（`groupId` 仍为作用域键）。

## 服务执行器删除 `joinInfo`（2026-10-31）

删除 `IGroupServiceExecutor.joinInfo(address,uint256,uint256,uint256) returns (bool)` 与其实现。它是 `ActionTarget.isJoinedByRound` 的一行转发，服务侧没有独立的加入状态；基座 `IActionExecutor` 已暴露 `ACTION_TARGET_ADDRESS()`，从同一 ABI 即可直达，删除不损失可达性（执行器内部判定也一直直接读 ActionTarget）。

- **同时消除 selector 冲突**：该签名与 `GroupActionExecutor.joinInfo(address,uint256,uint256,uint256)` 完全相同，返回形态却是 `bool` 与 5 元组两种，按错 ABI 静态调用会解出错误数据。删除后该 selector 在 `action` 内只剩一种返回。
- **`GroupActionExecutor.joinInfo` 保留**：它是成员在某一轮的参与记录快照，其中 `ownAmount`、按轮的 `groupId` 与 `joinedRound` 在全仓没有第二个出口，删除即为功能丢失。返回形态同批改为具名记录（见下一节）。
- **查询口径**：`isJoinedByRound(tokenAddress, actionId, round, memberId)`——与 `joinedAmountByMemberId` 的 `(round, memberId)` 同序。
- **门禁**：`N04` 同批收紧为具名单 bool（`returns (bool x)` 也算谓词约束）；删除后四仓 0 违规，`naming-baseline.txt` 仍 0 条。

## `joinInfo` 返回具名记录（2026-10-31）

`GroupActionExecutor.joinInfo` 的返回从 5 个匿名标量改为一个具名结构体：

```solidity
struct JoinInfo {
    uint256 joinedRound;
    uint256 groupId;
    uint256 ownAmount;
    uint256 providerAmount;
}
```

- **删 `joinedAmount`**：它是 `ownAmount + providerAmount` 的派生和，基座 `joinedAmountByMemberId`（GroupAction 的实现是 `memberAmountAt`，同一式子）已是唯一来源；同一和保留两处，语义漂移时无法判断以谁为准。
- **保留 `providerAmount`**：它是独立存储的按轮历史（`providerAmountHistoryByMemberId`），不是对 `providerAmountsByMemberId` 那 N 行的临时求和。
- **selector 不变**（返回值不参与 selector），ABI JSON 由 5 个具名标量变为单个 tuple，SDK 改为按字段名解码。
- `00-executor-interface.md` 中「与基座同键同值为有意并存」的豁免随 `joinedAmount` 一并删除。

## 事件与接口改名（2026-10-27）

事件规范 v1.1 重命名了本文其他小节记录的迁移时点名称；正文保留当时名称，现行名称以 [规格](README.md) 与各仓 `src/interfaces/` 为准：

| 本文旧名 | 现行名称 |
|---|---|
| `forceExit` | `forceClearJoinState` |
| `Joined` / `Withdrawn` / `Exited` | `GroupActionJoined` / `GroupActionWithdrawn` / `GroupActionExited`、`LpJoined` / `LpWithdrawn` / `LpExited`、`ServiceJoined` / `ServiceExited` |
| `DistributeRecipient` | `RecipientPaid` |
| `candidateMemberId` | `verifierId` |
| `CandidateNotRanked` | `VerifierNotRanked` |
| `CandidateNotOpen` | `VerifierNotOpen` |

## 校验分层（2026-10-25）

- 当时的 `ActionTarget`、`LpExecutor`、`GroupActionExecutor`、`GroupServiceExecutor` 的 `init` 依赖代码、派生的非零检查和 splits 空数组/范围/递增检查，移到 `DeployAction` 广播前校验与 `21_check.sh` 部署后复核；`DeployAction` 额外交叉核对 Mint/Stake 的派生图与 Vote/Submit 绑定，21_check 直接读取 Stake 的派生 getter；当时的 `init` 只防重复初始化并保存入参。（ActionTarget 的 `init` 已于 2026-11-07 由构造注入取代，见本文首节。）
- `DeployAction` 部署后核对 `GroupActionExecutor.actionTarget` 与 `GroupServiceExecutor.groupActionExecutorAddress`；后者为本次新增 getter。
- 删除 `DependencyNotContract(address)` 与 `InvalidSplits(index,value)`；错误模型 v3 小节中的对应记录保留为当时状态。

## 错误模型 v3（2026-10-24）

Action 已全部改为 **local-first** 错误模型：每个合约/模块拥有自己的 `I<Name>Errors`，不设中心枚举、不跨仓导入错误。三个 Executor 共享的条件保留在同一本地基座 `IActionExecutorErrors`；执行器专属条件留在各自错误接口。

- 地址/依赖：`InvalidAddress` 拆为具体依赖错误；必填合约依赖以“有代码”为条件，零地址与非零 EOA 统一回 `DependencyNotContract(address)`，载荷带失败地址；非合约参数仍用 `Zero*`。
- Target Data：`InvalidTargetDataLength` 拆为项数 `TargetDataLengthMismatch(expected,actual)` 与项长 `InvalidTargetDataShape(index,length)`；`InvalidExecutor` 拆为 `TargetDataLengthMismatch`/`InvalidTargetDataShape`、`ExecutorNotContract`、`ExecutorTargetMismatch`、`ExecutorHandshakeFailed`。
- 参与/上限：`InvalidParticipationAmount` 拆为零值、低于最小值、超额提取、Provider 超额提取；容量/账户/上限均带 `(actual,limit)` 或 `(count,max)`。
- 轮次：`RoundNotStarted(requiredRound,currentRound)`、`RoundBeforeActionCreated(round,createdRound)`、`RoundAfterMintWindow(round,mintRound)` 分开。
- 结算：`MemberRewardUnavailable` 改名为 `MemberActionRewardUnavailable(token,action,member,round)`，与 Core Mint 的同名条件区分。
- 群管理/验证/接收人/额度：均改为带主体键与边界值的具体错误；非法服务代币父关系回 `ActionTokenParentMismatch(actionTokenAddress, serviceTokenAddress, actualParentTokenAddress)`；删除未使用声明。
- 命名统一：数值/额度/数量上限一律 `<Subject>Exceeded`（`ActionMaxJoinAmountExceeded`、`GroupMaxJoinAmountExceeded`、`ScoreLimitExceeded`、`ScoreCountExceeded`、`WithdrawAmountExceeded`、`ProviderWithdrawAmountExceeded`），不再使用 `Exceeds*` 或 `LimitReached`。
- 链群 owner 解析统一走 `MemberOwner.ownerOrZero`：只把 `ERC721NonexistentToken` 映射为 `GroupNotExist(groupId)`，其他 `MemberNFT` 失败原样冒泡，不再用宽泛 `catch` 伪造不存在。
- 标准错误由来源 ABI 拥有；`SafeERC20FailedOperation` 通过库使用进入 ABI；调用方接口不重复继承透传错误，失败契约登记来源 selector。

Action 门禁：**406 tests 全绿**；`build --deny warnings`、`lint`、`check_caller_auth.sh` 通过；`GroupActionExecutor` runtime 21,600 B（余量 2,976 B）。本文档历史小节里的旧错误名均已被 v3 名称取代。

## 迁移原则

1. **身份统一**：所有参与主体统一使用 MemberNFT 的 `memberId`
2. **时间灵活**：使用 Core Phase 作为时间基础，各 Executor 按自身固定规格映射业务阶段
3. **职责分离**：ActionTarget 只做框架，业务逻辑由各 Executor 实现
4. **随 NFT 转移**：Provider 额度资产和行动加入状态归属于 `memberId`，随 MemberNFT 转移

---

## 组件迁移矩阵

| 组件 | 状态 | 旧位置 | 新位置 | 核心变化 |
|------|------|--------|--------|----------|
| ActionTarget | 重构 | `LOVE20TKM/extension/src/ExtensionCenter.sol` | `action/ActionTarget.sol` | 统一行动 Target，新增 forceExit |
| LP 行动 | 重构 | `LOVE20TKM/extension-lp/src/ExtensionLp.sol`、`LOVE20TKM/extension-lp/src/ExtensionLpFactoryV2.sol` | `action/LpExecutor.sol` | 只迁移 V2，支持部分撤回 |
| GroupAction | 修改 | `LOVE20TKM/extension-group/src/ExtensionGroupAction.sol`、`LOVE20TKM/extension-group/src/GroupJoin.sol`、`LOVE20TKM/extension-group/src/GroupVerify.sol` | `action/GroupAction.sol` | 保留群 ID/成员 ID 索引，统一为 MemberNFT，新增公共验证者 |
| GroupService | 修改 | `LOVE20TKM/extension-group/src/ExtensionGroupService.sol`、`LOVE20TKM/extension-group/src/GroupRecipients.sol` | `action/GroupServiceExecutor.sol`、`action/GroupRecipients.sol` | 保留聚合和 owner 二次分配 |

行动阶段与 Round 是 Action 的共享概念，见 [阶段模型](https://github.com/LOVE20BSC/matt-gov/blob/0522235e6175f42bb1120fefed284a7dda1cb27c/docs/specs/action/02-phase-model.md)，不是独立组件或合约。

---

## 1. ActionTarget（重构）

旧路由层的末期规格、实现和审查记录可按原版本查阅。 [旧规格](https://github.com/LOVE20BSC/matt-gov/blob/56cb97d804ec45ece4a6311c85efc1da246e0855/docs/specs/action/01-action-target.md) · [移除前的 ActionTarget.sol](https://github.com/LOVE20BSC/action/blob/31548e3377b4df448eb9d1609cb225306f890b2c/src/ActionTarget.sol) · [ActionTarget 审查](../../review/action-state-mutation-review-2026-11/01-action-target.md)

### 来源
- 旧 `LOVE20TKM/extension/src/ExtensionCenter.sol`
- 旧 `LOVE20TKM/extension/src/interface/IExtensionCenter.sol`

### ✅ 保留逻辑
- **Proposal → Executor 映射**：参考 `LOVE20TKM/extension/src/ExtensionCenter.sol` 的映射逻辑
- **加入/退出状态**：参考 `addAccount` / `removeAccount` 逻辑
- **按轮加入快照**：参考 `_accountsHistory` 的 RoundHistoryAddressSet 用法，对应 `isJoinedByRound` / `memberIdsByActionId`

### 🔄 关键变化

#### 统一 Target 身份
- **旧**：每个行动类型可能有独立的 Target
- **新**：所有行动类型统一使用 `ActionTarget` 作为 Proposal Target

#### Executor 保留项
- **保留项位置**：`targetData` 的第 `0` 项固定为 `executor`
- **最小长度**：`targetData.length` 必须 >= 1，第 0 项为 executor，其余项由 Executor 解释
- **格式**：`targetData[SLOT_EXECUTOR] = abi.encode(executorAddress)`
- **校验**：第 1～3 步依次为「第 0 项存在」「第 0 项恰为 32 字节（`abi.encode(address)` 形态）、解码后非零且有代码」「`IActionExecutor(executor).actionTarget() == address(this)`」，任一失败回滚 `InvalidExecutor()`；第 4 步同一复合键重复创建回滚 `AlreadyCreated(tokenAddress, actionId)`

#### Target Data 位置契约
- **无键数组**：`targetData` 是 `bytes[]`，没有 keys，只能按位置读取；旧 `ActionBody` 的具名字段与早期设想的 `bytes32[] keys` + `bytes[] values` 写法均作废
- **归属**：除第 `0` 项 executor 保留项外，项数、每项位置与编码由各 Executor 在自己规格中固定并自行校验；ActionTarget 只原样透传，不设通用项数错误
- **回调差异**：创建与推举回调传入同一份 `body.targetData`（core `Submit.sol:301,308`），第 `0` 项均为 executor 保留项、业务项从 `1` 起；投票回调为投票者提供的数据，非空时第 `0` 项须为已绑定 Executor（ActionTarget 用映射校验并定位）、其后为业务项，为空时原样透传

#### 登记入口改名
- **旧**：`ExtensionCenter.addAccount` / `removeAccount`
- **新**：`registerJoinState` / `clearJoinState`
- **原因**：`IActionExecutor` 保留了旧 `ITokenJoin.exit` 的名字（动本金）；ActionTarget 侧只登记加入状态。二者若同名则 selector 相同、效果不同，集成方会误接

#### 查询接口
- **新增**：`actions(tokenAddress, offset, limit, reverse)` 返回 `actionIds[]` 和 `executors[]`（本代币全部已关联行动）
- **新增**：`actionIdsByExecutor(tokenAddress, executor, offset, limit, reverse)`（某 Executor 名下的行动）
- **新增**：`votedActions(tokenAddress, round, offset, limit, reverse)` 返回 `actionIds[]` 和 `executors[]`（指定轮有投票的行动）
- **新增**：`joinedRounds(tokenAddress, actionId, memberIds[])` 批量返回每个成员当前加入状态的加入轮（未加入为 0，与 `JoinStateRegistered` 的 round 同源）
- **设计**：`actions` / `actionIdsByExecutor` 由创建回调维护的追加写入索引派生（绑定建立后永不删除）；`votedActions` 先从 Vote 的 `votedProposalIds` 逐页读取本轮有票 Proposal，再按映射筛选
- **分页**：`actionIdsByMemberId` / `memberIdsByActionId` / `actionIdsByExecutor` / `actions` / `votedActions` 全部使用标准分页签名
- **成员列表按轮读取**：`memberIdsByActionId(tokenAddress, actionId, round, offset, limit, reverse)` 只提供按轮一条完整读取路径；不带 `round` 的当前态列表不单设，当前态用 `isJoined` 点查或传当前轮读取

#### 分页顺序契约
- **声明**：加入态集合（`actionIdsByMemberId` / `memberIdsByActionId`）的 `offset` **不保证跨调用稳定**——旧 `RoundHistoryAddressSet.remove` 已用 swap-and-pop（`LOVE20TKM/extension/src/lib/RoundHistoryAddressSet.sol:34-59`），新实现沿用该原语，删除时末位元素被搬到被删位置
- **调用方影响**：`reverse` 不等于「加入逆序」；前端与索引每次以 `totalCount` 为准重新拉取，不跨调用缓存 `offset`、不增量补页
- `actions` / `actionIdsByExecutor` 由创建回调维护的追加写入索引派生（绑定建立后永不删除，`reverse` 即创建逆序）；`votedActions` 由 Vote 的本轮只追加列表派生，均不受 swap-and-pop 约束

#### 激励领取粒度（成员级 → 行动级）
- **旧**：成员各自调用 `LOVE20Mint.mintActionReward` 领取自己那一份，去重键含 `msg.sender`（成员级，同一行动各成员互不影响）
- **新**：Executor 每轮经 `ActionTarget.mintActionReward` 一次性铸造整笔激励，去重键 `tokenAddress + actionId + round`（行动级，整个行动本轮只能铸一次），再按自身账本分给参与成员
- **对成员不透明**：成员只与 Executor 的成员级入口交互，不需要了解也不依赖 ActionTarget 这一层；ActionTarget 不向成员暴露领取入口
- **事件分层**：行动级整笔由 ActionTarget 发出 `ActionRewardMinted(tokenAddress, actionId, round, amount)`；成员级由各 Executor 发出 `MemberRewardMinted(tokenAddress, actionId, memberId, round, mintAmount, burnAmount)`（声明在共用基座 `IActionExecutorEvents`）。成员归属的销毁并入后者的 `burnAmount`；无成员归属的整批销毁没有入口，不再有行动级 `RewardBurned`
- **共用成员上提**：三个 Executor 签名一致的 1 个事件（`MemberRewardMinted`）与 8 个错误上提到 `IActionExecutor` 的子接口；批量成员结算 `mintMemberRewards` 与参与量查询 `joinedAmount` 族同在基座；ActionTarget 与 Executor 都不再有销毁层。只被两家使用的（如 `InvalidParticipationAmount`）留在各自子接口

#### 行为变更（旧回滚 → 新幂等/不回滚）
- **重复加入**：旧 `ExtensionCenter.sol:187-189` 回滚 `AccountAlreadyJoined`；新 `registerJoinState` 幂等，不改状态、不发事件
- **未加入时退出**：旧 `removeAccount` 返回 `false`；新 `clearJoinState` 无返回值、不改状态
- **round 越界**：旧 `validRound` 修饰符回滚 `RoundExceedsJoinRound`（`ExtensionCenter.sol:112-118`）；迁移时查询返回空数组与真实总数，`isJoinedByRound` 返回 false。当前未来加入轮已统一回滚 `RoundNotStarted(round, joinRound)`，查询范围与无记录语义见[阶段模型](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)。

#### 接口完整性补全
- 补 `initialized()`：与 core 六个接口同形
- `init` 收敛为单参数 `init(mintAddress)`：`voteAddress` / `submitAddress` / `memberNFTAddress` / `phaseAddress` 全部从 Mint 派生，派生值零校验后缓存，不再作为入参
- 补四个依赖 getter：`memberNFTAddress()` / `submitAddress()` / `voteAddress()` / `mintAddress()`，供发布前检查脚本核对绑定结果；另补派生的 `phaseAddress()`（init 时从 `IMint(mintAddress).phaseAddress()` 缓存并暴露，当前投票轮直读 Phase）
- `IActionExecutor` 补 `actionTarget()`（自证绑定）与 `initialized()`
- 删三个不可达错误：`IndexOutOfBounds`、`InvalidRound`、`InvalidKVLength`（ActionTarget 不做分页越界回滚、不校验业务 Round、不校验 Target Data 的业务项）；`InvalidKVLength` 同时从 `ILpExecutor`、`IGroupActionExecutor`、`IGroupServiceExecutor` 删除——无键 `bytes[]` 下不存在「两数组」，需要项数校验时由各 Executor 在自己的 `Errors` 子接口声明
- `RewardAlreadyMinted` 离开 ActionTarget：行动级去重由 Mint 的状态位承担（同一行动同一轮重复铸造回滚 `AlreadyMinted()`），ActionTarget 不再保存行动级铸造状态位，`actionReward` 直接委托 Mint 的 `proposalRewardByProposalId`；成员级去重留在各 Executor
- 行动级激励不再经 ActionTarget 转手：Mint 的 `mintProposalReward` 增加 `recipient` 入参，ActionTarget 把绑定的 Executor 直接作为收款人传入，省掉一次 ERC20 转账；随之删除不可达的 `TransferFailed` 错误
- 销毁机制整个删除：Mint 删除 `burnUnmintedProposalReward`，`BurnReason` 只保留准备期取消池与治理溢出三项；ActionTarget 删除 `burnRewardIfNeeded`/`burnInfo`/销毁账本与行动级 `RewardBurned`；`IActionExecutor` 删除 `needBurnReward` 与各 Executor 的实现，不新增任何销毁接口——不可分配的激励永久停留在未结算状态，预留不释放，理由与代价见 [ADR-004](../../docs/adr/004-action-reward-ledger-owned-by-mint.md)
- 补 `actionReward(tokenAddress, actionId, round) returns (amount, minted)`：铸造信息只读入口，未铸造与未关联都返回 `(0, false)` 不回滚
- `mintActionReward` 权限收紧为该行动**已注册绑定的 Executor**（`executor[tokenAddress][actionId] == msg.sender` 且绑定非零），其他调用者回滚 `UnauthorizedExecutor(tokenAddress, actionId)`

### ➕ 新增能力

#### forceExit（应急退出）
- **入口**：`forceExit(tokenAddress, actionId, memberId)`
- **权限**：当前 MemberNFT 持有人
- **行为**：直接清除 ActionTarget 的加入状态并触发 `JoinStateCleared(..., forced = true)`
- **限制**：不调用 Executor、不转移资产、不承诺资产返还
- **前端**：默认隐藏，只作为最后兜底

### 📍 实现参考
```
旧代码：LOVE20TKM/extension/src/ExtensionCenter.sol（接口定义）
保留：Proposal 映射、加入/退出状态
新增：forceExit、统一查询接口
```

---

## 2. 阶段模型（全新设计）

### 替代对象
- 旧版协议中硬编码的 4 阶段映射（Vote、Join、Verify、Mint）

### 核心设计

#### ActionTarget 框架层
定义所有行动类型的必经流程：
1. **投票阶段**：社区对行动 Proposal 投票（治理层 Phase p）
2. **加入阶段**：获得票的行动开放加入（当前全局 Phase 为 p 时，对应加入 Round 为 p-1）
3. **铸币阶段**：行动完成后铸造激励（Phase p+x，x 由 Executor 决定）

#### 各 Executor 固定映射

**LP 行动执行合约**（3 阶段）：
- 投票 Round = currentPhase()
- 加入 Round = currentPhase() - 1
- 铸币 Round = currentPhase() - 2

Phase 3 起，LP 行动进入稳态运行。

**GroupAction Executor**（4 阶段）：
- 投票 Round = currentPhase()
- 加入 Round = currentPhase() - 1
- 验证 Round = currentPhase() - 2
- 铸币 Round = currentPhase() - 3

Phase 4 起，GroupAction 进入稳态运行。

**GroupService Executor**（4 阶段，与被服务的 GroupAction 对齐）：
- 投票 Round = currentPhase()
- 加入 Round = currentPhase() - 1
- 验证 Round = currentPhase() - 2（复用同轮次 GroupAction 的验证结果，详见 `action/02-phase-model.md`）
- 铸币 Round = currentPhase() - 3

### 为什么改变
- LP 行动不需要验证，3 阶段更高效
- GroupAction 需要验证，保留 4 阶段
- 阶段数和映射由各 Executor 当前规格固定；变更必须同步更新本文件、Executor 规格和验收场景

---

## 3. LP 行动执行合约（重构）

### 来源
- 旧 `LOVE20TKM/extension-lp` 仓库的 V2 实现

### ✅ 保留逻辑

#### 时间权重公式
参考 `LOVE20TKM/extension-lp/src/ExtensionLp.sol` 的时间扣减逻辑：
```text
deduction_i = min(
    amount_i,
    amount_i × (joinBlock_i - joinPhaseStartBlock) / joinPhaseBlocks
)
effectiveAmount = joinedAmount - deduction
```

#### 治理票上限
参考旧版的 `govRatioMultiplier` 和 `govRatioCap` 计算：
```text
govRatio = validGovVotes(currentPhase, memberId) × 1e18 / totalValidGovVotes(currentPhase)
govRatioCap = govRatio × govRatioMultiplier / 1e18
effectiveRatio = min(effectiveLpRatio, govRatioCap)
```

### 🔄 关键变化

#### 主体身份
- **旧**：钱包地址
- **新**：`memberId`

#### 阶段模型
- **旧**：固定 4 阶段（Vote、Join、Verify、Mint）
- **新**：3 阶段（投票、加入、铸币），无验证阶段

#### 激励铸造
- **旧**：`ExtensionLp` 一次性领取行动激励，再在扩展内按成员结算
- **新**：Executor 通过 ActionTarget 一次性取得整笔 Proposal 激励，再内部分配

#### 部分撤回（BSC 新增）
- 撤回只更新当前加入 Round；全额撤回（金额等于当前余额）按退出处理，清空加入状态并调用 `ActionTarget.clearJoinState`，事件记 `Withdrawn`
- 取消旧 `WAITING_BLOCKS = 1` 的退出等待：加入扣减按加入时点计价，同区块加入即退出不产生有效参与量，等待不再提供额外保护

#### 配置单位
- `govRatioMultiplier` 由旧的原始倍数（测试用 `2`）改为 `1e18` 精度（同倍数为 `2e18`）；`minGovRatio` 沿用 `1e18` 精度

### ❌ 删除能力
- **V1 实现**：不迁移，只迁移 V2
- **验证信息落点**：LP 无验证阶段，成员 `join` 不再携带 `verificationInfos`，创建 Target Data 不再包含 `verificationKeys`/`verificationKeyGuides`（F-15 裁决：验证信息不再可查）
- **退出等待**：取消旧退出等待与相关错误

### 📍 实现参考
```
旧代码：LOVE20TKM/extension-lp/src/ExtensionLp.sol、LOVE20TKM/extension-lp/src/ExtensionLpFactoryV2.sol
保留：时间权重公式、治理票上限
修改：主体身份、阶段映射、激励铸造流程
新增：部分撤回（含全额自动退出）
删除：V1 实现、退出等待、验证信息落点
```

---

## 4. GroupAction Executor（修改）

### 来源
- 旧 `LOVE20TKM/extension-group/src/ExtensionGroupAction.sol`
- 旧 `LOVE20TKM/extension-group/src/GroupJoin.sol`
- 旧 `LOVE20TKM/extension-group/src/GroupVerify.sol`

### ✅ 保留逻辑

#### 参与索引
**重构**：旧 `LOVE20TKM/extension-group/src/GroupJoin.sol` 的 17 组「全量数组 + `Count` + `AtIndex`」全局索引不迁移。该组接口为无界集合提供全量读取，违反 [集合读取函数的设计原则](../../docs/dev-standards.md#43-集合读取函数)，且其中 16 组没有具名调用方。改为 `isGroupMember` 加五条按真实问题组织的索引（`joined*` 记号即指这一族：只有真的有人参与过才会入榜）：

- `isGroupMember(groupId, memberId)`：Group Chat 的链上归属判据，跨全部社区和行动聚合
- `joinedGroupIds`：当前有归属成员的链群
- `joinedGroupIdsByMemberId`：某成员当前归属的链群
- `joinedTokenAddressesByGroupIdByMemberId`：某成员在某链群下的归属涉及哪些社区
- `joinedMemberIds`：当前有归属的成员
- `joinedMemberIdsByGroupId`：某链群当前的成员

五条索引使用与 core 同一套标准签名 `(offset, limit, reverse) → (列表, 真实总数)`。加入阶段写入的按轮历史另提供两条读（`groupIdsByRound`、`memberIdsByGroupId`），见下节。

#### 按 Round 参与历史
**保留逻辑**：参考 `LOVE20TKM/extension-group/src/GroupJoin.sol` 的历史快照机制

GroupAction Executor 通过加入阶段内逐笔发生的加入、追加、部分撤回和全部退出交易，自然形成每轮参与快照。同一 Round 内的多笔交易持续更新该 Round 的最终值，不为同一 Round 重复创建版本；退出写入显式零值，供后续 RoundHistory 识别终止点。

#### 公共验证者机制
**BSC 新增**：旧 `LOVE20TKM/extension-group/src/GroupVerify.sol` 只作为连续批次和原始分校验的参考；候选申请、排名和分割线开放不沿用旧机制。

- 候选申请是**常设登记**：行动创建轮及之后的任意轮次都能提交，一份申请自提交轮起对之后每一轮生效，不必逐轮重新申请；修改申请等价于撤销后重新申请（新 ID 从零计票），当前轮排名里的旧项被移除
- **票数与排名按轮隔离**：`voteAmountByApplicationId` 以 `round` 为键，只存该轮票数，排名与查询都读它；不存在跨轮累计值，同一候选上一轮的票不会抬高它这一轮的排名
- **按轮查询**：`applicationIdHistory[token][actionId][memberId]` 用 `RoundHistoryUint256` 记录「哪一轮以哪份申请站台」——申请时写入新 `applicationId`，撤销时写入零值，读取按懒继承取不晚于该轮的最近记录。因此第 3 轮申请、第 5 轮修改后，查第 4 轮仍返回第 3 轮那份申请；票数仍按该轮实际获得读取
- **押金一份**：同一成员在同一行动只质押一次，修改申请既不退还也不再划转，只有撤销才全额退还；`verifierStake` 与「持有当前申请」等价
- **行动未创建的错误**：`createdRound == 0` 时回滚 `ActionNotCreated(tokenAddress, actionId)`，`activateGroup`、`submitVerifierApplication` 与三个 Executor 的成员结算同口径，声明在基座 `IActionExecutorErrors`；不再用 `InvalidRound(0)` 哨兵，也不再把该情形混进 `RoundNotStarted()`（后者只表示 `round` 早于创建轮）
- **行动可跨轮复用**：Proposal 在创建轮之后被重新推举并投票时，该轮重新构建排名、重新聚集参与、独立验证与结算，与创建轮互不影响
- 排名按当轮候选票降序、`applicationId` 升序
- **原始分入口的错误落点**：候选无当前申请回 `NoActiveApplication(memberId)`；有申请但未进入当轮排名回 `CandidateNotRanked(memberId, round)`、分割窗口未开回 `CandidateNotOpen(memberId, round)`
- 分割线开放：`openBlock = verifyPhaseStartBlock + ceil(verifyPhaseBlocks × splits[rank - 2] / 1e18)`
- 验证者押金：候选**首次**申请按行动配置 `verifierStakeAmount` 从成员当前持有人转入执行合约，替换申请不重复划转，撤销当前申请时全额退还；押金只担保持有申请，撤销不收回当轮已得到的验证资格（候选身份按该轮历史解析）；押金独立于链群激活质押与治理票账本

#### 激励计算
**BSC 调整**：所有成员按同一原始得分规则计算，全行动共用分母，不在 Group 内二次按比例分配：
```text
finalScore(memberId) = participationAmount(memberId) × originScore(memberId)
totalFinalScore = sum(finalScore across all GroupAction groups)
memberReward(memberId) = floor(proposalReward × finalScore(memberId) / totalFinalScore)
```

### 🔄 关键变化

#### 主体身份
- **旧**：`groupId` 已是 Group NFT ID；成员参与和服务领取仍使用地址
- **新**：群和成员都使用 `memberId`；`groupId` 即群主体的 MemberNFT，群 owner 是该 NFT 当前持有人

#### 阶段模型
- **旧**：固定 4 阶段
- **新**：GroupAction 按自身阶段规格固定映射 4 阶段（投票、加入、验证、铸币）；其他 Executor 采用各自规格的阶段划分

#### 激励铸造
- **旧**：`ExtensionGroupAction` 一次性领取行动激励，再在扩展内按成员结算
- **新**：Executor 通过 ActionTarget 一次性取得整笔 Proposal 激励，再内部分配

### 📍 实现参考
```
旧代码：LOVE20TKM/extension-group/src/ExtensionGroupAction.sol、LOVE20TKM/extension-group/src/GroupVerify.sol
保留：Round 历史、连续验证和原始分校验
修改：统一 MemberNFT、公共验证者、阶段映射、激励分配、参与索引改分页
```

---

## 5. GroupService Executor（修改）

### 来源
- 旧 `LOVE20TKM/extension-group/src/ExtensionGroupService.sol`
- 旧 `LOVE20TKM/extension-group/src/GroupRecipients.sol`

### ✅ 保留逻辑

#### 服务范围和聚合
**保留逻辑**：参考 `LOVE20TKM/extension-group/src/ExtensionGroupService.sol` 的聚合计算

一个 GroupService Proposal 面向整个 `actionTokenAddress` 社区的 GroupAction 集合。服务 Executor 在铸币阶段通过 ActionTarget 一次性取得 `serviceReward`，随后以该社区本轮全部 GroupAction 激励作为分母；源行动激励查询已包含其自身可结算条件，Service 不重复筛选。

#### 权重计算
**保留公式**：
```text
verifierWeightNumerator(m) = Σ(A[a] × r[a])
    // 仅累加 publicVerifierId[a] == m 的行动

ownerWeightNumerator(m) = Σ(groupReward(a, m) × (1e18 - r[a]))

theoreticalVerifierReward(m) = serviceReward × verifierWeightNumerator(m) / (totalGroupActionReward × 1e18)
theoreticalOwnerReward(m) = serviceReward × ownerWeightNumerator(m) / (totalGroupActionReward × 1e18)
```

`totalGroupActionReward` 统计 `actionTokenAddress` 社区本轮全部 GroupAction 激励，首次按 `actionTokenAddress + round` 计算并缓存。各角色分子为零时直接返回，不执行除法；分母为零时该轮无法结算，整笔服务激励停留在未结算状态（无销毁入口）。

#### 二次分配
**保留逻辑**：groupId 当前持有人可以按 `sourceTokenAddress + sourceActionId + groupId + round` 配置 `recipientIds[]` 和 `ratios[]`；查询轮次没有配置时沿用不晚于该轮的最近配置。

### 🔄 关键变化

#### 治理票上限
- **旧、新**：服务没有 gas 补偿
- **新**：仅 owner 激励受治理票占比上限；公共验证者激励不受上限约束
- owner 超额由 Executor 直接调用服务代币 `burn`，按 owner 单独记录

#### owner 二次分配
- **旧、新**：配置比例总和超过 `1e18` 时拒绝，正好 `1e18` 合法；逐项向下取整，舍入余数归 owner
- **新**：只分配 owner 激励；公共验证者激励直接给锁定的公共验证者
- **新**：逐笔付款由 `DistributeRecipient` 留痕，事件流可完整还原结算的资产变化

#### 加入资格与行动 ID
- **新**：加入资格为两类分支——该成员自身作为链群在社区存在激活行动，或服务轮社区行动集内存在有效公共验证者竞选申请；均不满足回滚 `NotQualified(actionTokenAddress, round, memberId)`；结算资格按轮快照由 `ActionTarget.isJoinedByRound` 持有
- **新**：服务 Proposal 在 Action 层以 `serviceActionId` 称呼（Action ID 别名）

#### 同币或父币服务
- **旧、新**：支持 `serviceTokenAddress == actionTokenAddress`，或 `serviceTokenAddress` 是 `actionTokenAddress` 的直接父币

### 📍 实现参考
```
旧代码：LOVE20TKM/extension-group/src/ExtensionGroupService.sol、LOVE20TKM/extension-group/src/GroupRecipients.sol
保留：服务范围、权重计算、二次分配
修改：公共验证者直接分配、仅 owner 受治理上限和二次分配
```

---

## 6. 体验资产（重构为 Provider 额度）

### ✅ 保留逻辑
- Provider 额度资产按 `tokenAddress + actionId + groupId + providerId + memberId` 独立记账，归 Provider
- 自有资产与 Provider 额度资产可以同时存在

### 🔄 关键变化

#### 资产来源统一
- **旧**：`join` 只收自有资产、`trialJoin` 只收体验资产，两者互斥且按双向禁止校验
- **新**：`join` 增加 `providerId`，`0` 为自有代币、非零为指定 Provider 已授予的额度；`trialJoin` 删除。同一成员可混合多个来源，重复 `join` 按来源分别追加，不再有「已加入不得再体验」之类的方向限制

#### 体验资产只是额度
- **旧**：待体验名单在名单操作时锁定额度，成员以名单内固定额度整笔加入；`trialExit` 把全部退出金额直接转回 Provider 当前持有人
- **新**：Provider 授予、追加或收回额度（`addProviderQuota`/`removeProviderQuota`），成员在额度内自行决定使用多少并可在后续轮次追加未使用部分；额度授予即把代币存入合约，`join` 只扣减额度、不再转移代币，`providerWithdraw` 把已投入部分退回 Provider 当前持有人；成员 `exit` 时 Provider 来源**不转出合约**，已投入按资金归属恢复为该 Provider 对该成员的可用额度，只有 `removeProviderQuota` 把可用额度退回 Provider 当前持有人。`providerAmountsByMemberId` 按成员分页枚举全部来源及金额

#### 错误落点收敛
- **旧**：重复加入、重复加入体验、重复登记名单成员都是错误
- **新**：重复加入与重复授予在统一模型下是追加，`AlreadyJoined`、`TrialAlreadyJoined`、`TrialAccountAlreadyAdded`、`TrialProviderMismatch` 不再迁移；额度类校验统一改名到 `Quota*` 词汇，额度不足由 `InsufficientProviderQuota` 表达
- **零群 ID**：`addProviderQuota` / `removeProviderQuota` 的 `groupId == 0` 或群身份不存在回 `GroupNotExist(groupId)`；`removeProviderQuota` 空名单在群存在时是空操作

#### 部分撤回边界
- **旧**：只支持全部退出
- **新**：LP 和 GroupAction 均支持自有资产部分撤回；按各自聚合账本更新当前 Round，LP 的 `deduction` 按撤回比例向下取整，全额撤回沿用 V2 的 `exit` 清理。撤回只能撤回自己那份：`withdraw` 减自有账本、`providerWithdraw` 减指定 Provider 账本；若该成员总参与量归零，合约自动触发该成员退出
- **退出按资金归属处理**：成员 `exit` 时自有资产返还成员，Provider 来源不转出合约，恢复为该 Provider 对该成员的可用额度（旧代码直接返还 Provider，退出后需 Provider 重新授权才能再次加入）。代币量只由 `Joined`/`Withdrawn` 承载，`exit` 按来源逐条发出 `Withdrawn` 后再发 `Exited`，`Exited` 不带金额

#### forceExit 不处理资产
- **新增**：`forceExit` 只清除 ActionTarget 加入状态，不返还体验资产
- **边界**：后续正常退出或撤回应继续由 Executor 处理；其调用 `ActionTarget.clearJoinState` 时必须幂等成功

### 📍 实现参考
```
旧代码：LOVE20TKM/extension-group/src/GroupJoin.sol（体验资产逻辑）
保留：独立记账、归属 Provider
修改：统一 join 入口、额度语义、撤回边界、forceExit 边界
```

---

## 7. 身份错误统一（阶段 2）

- **群身份/权限**：`GroupNotExist(uint256 groupId)`、`GroupNotActive(uint256 groupId)`、`NotGroupOwner(uint256 groupId)`；旧 `OnlyGroupOwner`、`CannotJoinInactiveGroup`、`InvalidGroupId` 已删除。
- **参与**：`NotJoined(address,uint256,uint256)`、`AlreadyJoined(address,uint256,uint256)`、`AlreadyInOtherGroup(uint256,uint256,uint256)`、`QuotaMemberIsProvider(uint256)`；旧 `NotJoinedAction`、`QuotaMemberZero` 已删除；成员 `0` 由 `ownerOf` 回 `ERC721NonexistentToken`。
- **验证**：`NoActiveApplication(uint256)`、`CandidateNotRanked(uint256,uint256)`、`CandidateNotOpen(uint256,uint256)`、`GroupVerificationAlreadyComplete(uint256,uint256)`；旧 `ApplicationNotActive`、`AlreadyVerified` 已删除；`InvalidCandidate` 已删除，零候选按无当前申请回滚 `NoActiveApplication(0)`。
- **服务资格**：`NotQualified(address,uint256,uint256)`；旧 `NoActiveGroups` 已删除。
- **二次分配**：`RecipientIsGroupId(uint256,uint256)`；旧 `RecipientCannotBeSelf` 已删除。
- **ABI 边界**：同名加参数的 `GroupNotExist`、`GroupNotActive`、`NotJoined`、`AlreadyJoined`、`AlreadyInOtherGroup`、`QuotaMemberIsProvider` 不能与旧无参声明重载，旧 selector 已移除；其余改名类旧声明也已删除，最终 ABI 不含旧错误。

## 删除组件

| 组件 | 原位置 | 删除原因 |
|------|--------|----------|
| LP V1 | LOVE20TKM/extension-lp（V1 历史实现，未迁移） | 只迁移 V2 |
| 地址主体接口 | 所有 Executor | 统一使用 memberId |

---

## 实现检查清单

实现时必须确认：

- [ ] 所有参与主体使用 `memberId`，不使用 `address` 作为长期键
- [ ] ActionTarget 是所有行动类型的统一 Target
- [ ] 创建 Target Data 的第 `0` 项固定为 `executor`，其余项由各 Executor 自定并自行校验
- [ ] LP 行动使用 3 阶段映射
- [ ] GroupAction 和 GroupService 使用 4 阶段映射
- [ ] 参与索引按标准分页收敛为 `isGroupMember` 加五条 `joined*`，按轮历史两读归入 Round 历史
- [ ] 按 Round 参与历史自然形成，不重复创建版本
- [ ] forceExit 只清除加入状态，不调用 Executor
- [ ] GroupService 仅 owner 激励受治理上限和二次分配
- [ ] 100% 二次分配不下溢，超比例配置被拒绝

---

## 验收边界

核心验收场景见 `action/08-testing.md` 和组织级 `docs/acceptance.md`。关键变更的专项验收：

1. **ActionTarget 映射**：Proposal → Executor 映射正确，`votedActionIds` 返回本轮有投票的行动，`actions`/`actionIdsByExecutor` 与创建绑定一致
2. **forceExit**：只清除 ActionTarget 加入状态，不调用 Executor，不返还资产
3. **LP 3 阶段**：Phase 3 起进入稳态，加入后下一 Phase 即可铸币
4. **GroupAction 4 阶段**：Phase 4 起进入稳态，验证在加入和铸币之间插入
5. **参与索引**：跨社区和跨行动查询正确，分页 `offset` 越界返回空数组与真实总数，归属计数在最后一个关系退出后才归零
6. **Round 历史**：同轮多次变更持续更新该 Round 最终值，空轮继承上一轮
7. **公共验证者**：排名平票、分割线开放、NFT 转移续验
8. **服务聚合**：跨整个社区聚合，同币/父币服务，100% 二次分配安全收敛
9. **分页顺序契约**：加入态集合删除后同一 `offset` 的返回内容可变化，`offset` 越界返回空数组与真实总数、`limit = 0` 只返回总数
