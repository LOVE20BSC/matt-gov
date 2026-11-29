# 行动铸造、事件与错误

## 铸造链路

```text
executor -> ActionTarget -> Mint -> executor
```

只有关联 Executor 可发起 ActionTarget 的铸造入口 `mintActionReward`；ActionTarget 作为 Target 调用 Mint 时把该 Executor 作为 `recipient` 传入，Mint 直接把指定 token、Round、Proposal 的完整激励铸给 Executor——激励不落在 ActionTarget，没有「先铸给自己、再转一次」的转发，也没有中转余额需要清理。Executor 再按所属业务完成成员、验证者和 owner 分配。任一步失败回滚，不允许重复铸造。铸造去重由 Mint 持有：ActionTarget 不保存行动级铸造状态位，重复调用由 Mint 回滚 `ProposalRewardAlreadyMinted(tokenAddress, round, proposalId)`（Mint 地址由构造函数注入并固化，ActionTarget 在构造期从 Mint 派生 `VOTE_ADDRESS`/`SUBMIT_ADDRESS`/`MEMBER_NFT_ADDRESS`/`PHASE_ADDRESS`，属构造期绑定的可信依赖；`LOVE20Token.mint` 无回调，外呼不可重入）。**可结算窗口不在本入口**：`mintActionReward` 不判 `round` 与当前阶段的关系，窗口随行动类型不同（LP `phase−2`，Group/Service `phase−3`），由调用方 Executor 负责；新增 Executor 必须实现等价约束（边界同 core 卷 `MNT-01`）。

流转由两条事件分别留痕，粒度与所在层一致：ActionTarget 在整笔转出时发出**行动级**的 `ActionRewardMinted(tokenAddress, actionId, round, amount)`，`amount` 即 `mintActionReward` 的返回值，与同层查询 `actionReward` 同源；各 Executor 在成员或角色结算时发出**成员级**的 `MemberRewardMinted(tokenAddress, actionId, memberId, round, mintAmount, burnAmount)`。本轮该行动只能铸造一次（去重键 `tokenAddress + actionId + round`，由 Mint 的状态位判定）；成员不参与这条链路也不需要了解它，成员级入口只存在于各 Executor。成员结算量为零（`mintAmount` 与 `burnAmount` 均为 0）时按成因三分，成员级按量纲独立命名：`ZeroEffectiveJoinAmount(tokenAddress, actionId, memberId)`（LP：有效加入量/份额为零）、`ZeroFinalScore(tokenAddress, actionId, memberId)`（GroupAction：**已验证轮**内最终验证得分为零）、`ZeroRewardWeight(tokenAddress, actionId, memberId)`（Service：该轮未按轮加入，或加入后验证者/owner 两个权重都为零；轮级分母为零时先回 `MemberRewardPoolEmpty`，判定次序与零分母成因见 [Service 权重](06-service-executor.md#权重)）；轮级为 `MemberRewardPoolEmpty(tokenAddress, round)`（轮次未完成验证、轮级分母为零、服务轮分母（全部源行动激励之和）为零或行动激励为零，`GroupActionExecutor` 对未验证轮先判此项，即使成员有票也回此项）；取整为 `MemberRewardRoundedToZero(tokenAddress, round, memberId)`（逐项取整为零）；Service 侧这三项由 `GroupServiceStorage.SettlementCause` 的 `NoEligibleWeight` / `PoolEmpty` / `RoundedToZero` 驱动。不置位已结算状态、不发事件，与 Core 铸造的零额拒绝同口径；有销毁量即允许结算。`MemberRewardPoolEmpty` / `MemberRewardRoundedToZero` 与 core `IMintErrors` 同名同签名；三个成员级错误名是 action 侧独有——core 的 `MemberHasNoVote` 判的是治理票（`Vote.voteAmountByMemberId`），与份额/得分/权重不是同一量，不复用其名字。

**事件例外（推举转发）**：`ActionTarget.onProposalSubmitted` 与各 Executor 的同名回调是纯转发，不新增 action 层的领域事件——推举事实由 Core 的 `ProposalSubmitted` 记录，action 层再发一条只会制造两份同义事实。这是本族「写入口必有事件」的唯一例外，登记在此以免被当成遗漏。

成员级结算支持批量：`mintMemberRewards(tokenAddress, rounds[], actionIds[], memberId)` 以平行数组按下标配对，逐元素执行与 `mintMemberReward` 相同的结算，返回按下标对齐的 `(mintAmounts[], burnAmounts[])`。两数组长度不一致回滚 `BatchLengthMismatch(actionIdsLength, roundsLength)`；任一元素失败整笔回滚（下标对齐、不补空）；空数组在鉴权通过后返回空结果、不改状态。批量入口同样先鉴权，权限与单条入口一致，由各 Executor 规格固定。批量项数上限为 4：超过回滚 `TooManyMemberRewardActions(actual, 4)`（协议级编译期常量，成本上界不随调用方放大）。

有票但未达标的行动 Proposal 由 Core 的 `burnProposalReward` 逐项释放预留额度。达标后因缺少有效执行或验证结果而无法分配的额度继续保留，`ActionTarget.actionReward` 返回理论额和未铸造状态。成员结算时因治理上限销毁的代币单独计入 `MemberRewardMinted.burnAmount`。

Core 的预留、铸造和取消额度账本见 [Mint](../core/07-mint.md)，不能把 Executor 内部转账再次计作 Core 铸造。

事件和错误定义分别见 [`IActionTarget.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IActionTarget.sol)、[`IActionExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IActionExecutor.sol)、[`ILpExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/ILpExecutor.sol)、[`IGroupActionExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionExecutor.sol) 与按业务模块拆分的 [`IGroupActionVerify.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionVerify.sol)、[`IGroupActionJoin.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionJoin.sol)、[`IGroupActionManager.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionManager.sol)、[`IGroupActionIndexes.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionIndexes.sol)、[`IGroupRecipients.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupRecipients.sol) 和 [`IGroupServiceExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupServiceExecutor.sol)。错误按**局部优先**声明：每个合约/模块拥有自己的 `I<Name>Errors`，不设中心枚举或跨仓库错误接口，错误名自带字段（如 `ZeroJoinTokenAddress`）；模块只在拒绝条件与载荷完全相同时复用另一个本地 `Errors` 接口（如三个 Executor 的 `NotActionTarget(caller)`、`NotMemberOwner(memberId)` 与结算族错误）。每个接口只声明自身合约实际拥有的事件和错误：三个 Executor 共用且签名一致的 1 个事件（`MemberRewardMinted`）与 14 个错误（`NotActionTarget`、`ActionNotCreated`、`NotMemberOwner`、`RewardAlreadyMinted`、`ZeroEffectiveJoinAmount`、`ZeroFinalScore`、`ZeroRewardWeight`、`MemberRewardPoolEmpty`、`MemberRewardRoundedToZero`、`BatchLengthMismatch`、`TooManyMemberRewardActions`、`RoundNotStarted`、`RoundBeforeActionCreated`、`RoundAfterMintWindow`）声明在基座 `IActionExecutor` 的子接口中，由三个 Executor 继承；`ActionRewardMinted` 只由 ActionTarget 发出，声明在 `IActionTargetEvents`，各 Executor 不声明。执行器专属错误留在各自 `Errors` 子接口（如链群加入代币 `ZeroJoinTokenAddress`、回调数据格式、比例、链群管理与验证错误），不上提基座；`ActionNotCreated` 被三个 Executor 与链群管理、验证者申请共用，按同签名共用规则声明在基座。Executor 与 ActionTarget 的接口默认不继承标准错误：`ownerOf`/转账的 `ERC721NonexistentToken`、ERC20 标准错误按透传登记，来源 ABI 为 MemberNFT/LOVE20Token；`SafeERC20FailedOperation` 通过 `SafeERC20` 进入执行器 ABI。只有顶层集成面确需自包含 ABI 时才白名单继承。

事件按 BSC 业务主体使用 `memberId`；事件中的地址仅表示代币、合约或调用审计地址。行动级事件（`ActionRegistered`、`ActionRewardMinted`、`GroupActionCreated`、`ServiceActionCreated`、`LpActionCreated`）不含 `memberId`，它们的主体是行动或服务提案本身。

| 错误 | 拒绝条件 |
| --- | --- |
| `ZeroJoinTokenAddress()` / `ZeroActionTokenAddress()` | 创建回调的参与计价代币或服务行动代币为零 |
| `NotSubmit(address caller)` / `NotVote(address caller)` | ActionTarget 三类回调的调用者不是 Submit / Vote |
| `NotActionTarget(address caller)` | Executor 三类回调的调用者不是 ActionTarget |
| `UnboundProposal(tokenAddress, proposalId)` | ActionTarget 的推举/投票回调对应的 `(tokenAddress, proposalId)` 无绑定（结构上不可达，防御 Core 侧缺陷） |
| `UnauthorizedExecutor(tokenAddress, actionId)` | 调用者不是该 `(tokenAddress, actionId)` 已注册绑定的 Executor（含未注册绑定时的任何调用者）。**同一 selector 同时表示「行动未绑定」与「调用者不匹配」**；链下要区分须反查 `executorByActionId`（零地址 = 未绑定），载荷本身没有区分位 |
| `JoinNotOpen(tokenAddress, actionId, currentRound, createdRound)` | 注册加入时当前投票轮不大于该行动创建轮（投票轮未走完，加入未开放） |
| `NotMemberOwner(memberId)` | 调用者非该 NFT 当前持有人 |
| `ProposalNotVoted(tokenAddress, proposalId)` | Proposal 无票或未达门槛 |
| `CreationDataTooShort` | 创建数据不足 20 字节 |
| `ExecutorNotContract(address executor)` | 创建数据中的 Executor 地址无合约代码 |
| `ExecutorTargetMismatch(address expected, address actual)` | 创建握手：`executor.ACTION_TARGET_ADDRESS()` 不是本 ActionTarget |
| `ExecutorHandshakeFailed(address executor)` | 创建握手调用回滚或返回的地址编码无效 |
| `AlreadyCreated(tokenAddress, actionId)` | 同一 `(tokenAddress, actionId)` 的重复创建回调 |
| `InvalidCreationDataLength(uint256 length, uint256 expectedLength)` | LP 的内层创建配置不等于 96 字节，或链群服务的内层创建配置不等于 128 字节 |
| `InvalidCreationDataEncoding()` | LP 或链群服务的内层创建配置中地址编码无效（首字高 96 位非零） |
| `UnexpectedVoteData` | LP 或链群服务收到非空投票数据 |
| `InvalidVoteDataLength(uint256 length, uint256 expectedLength)` | 链群行动收到非空且不等于 32 字节的投票数据 |
| `InexactJoinTokenTransfer(uint256 expected, uint256 received)` | 参与计价代币的转入或退还数量与实际到账/实收不一致：`joinToken` 与社区代币不同时按转账前后余额差校验，`expected` 为应付/应退量、`received` 为实收量 |
| `VerificationInfoLengthMismatch(uint256 expected, uint256 actual)` | 验证信息 schema 两数组不等长，或成员值项数与 schema 不符 |
| `TooManyVerificationValues(uint256 count, uint256 maxCount)` | 成员提交的验证值项数超过协议上限 16（先于长度配对判定） |
| `VerificationValueTooLong(uint256 index, uint256 length, uint256 maxLength)` | 第 `index` 项验证值超过 1024 字节 |
| `DescriptionTooLong(uint256 length, uint256 maxLength)` | 链群描述或验证者申请说明超过 1024 字节 |
| `InvalidMaxJoinAmountRatio(uint256 value)` / `InvalidActivationMinGovRatio(uint256 value)` / `InvalidRatioForPublicVerifier(uint256 value)` / `InvalidProviderIncentiveRatio(uint256 ratio)` | 创建回调的比例非法（按字段分别报错）：前两者超出 `1e18`；`InvalidRatioForPublicVerifier` 为 `== 0` 或 `>= 1e18`（公共验证者比例须严格位于 (0, 100%)）；`InvalidProviderIncentiveRatio` 为 `> 1e18`（0 与 1e18 均合法） |
| `InvalidVerifierPunishmentRatio(uint256 value)` | 链群行动创建配置的 `verifierPunishmentRatio` 不在 `(0, 1e18)` 开区间 |
| `InvalidMinGovRatio(uint256 value)` / `InvalidJoinTokenFactory(address joinToken, address factory)` | LP 最小治理比例超过 `1e18` / 参与代币不是该工厂登记的交易对 |
| `ZeroMinJoinAmount()` / `InvalidMaxJoinAmount(uint256 minAmount, uint256 maxAmount)` | 链群最小加入量为零 / 非零最大加入量低于最小加入量 |
| `GroupAlreadyActivated(uint256 groupId)` / `GroupNotActive(uint256 groupId)` / `GroupNotExist(uint256 groupId)` / `ZeroGroupId()` | 重复激活 / 在未激活链群上操作 / 链群身份不存在 / 链群参数缺省（`groupId == 0`，与「链群身份不存在」分开） |
| `DeactivationLockedInActivatedRound(uint256 groupId, uint256 round)` | 在链群激活的同一投票轮停用（`round` 为投票轮） |
| `InsufficientActivationMinGovRatio(uint256 groupId, uint256 required, uint256 actual)` | 链群 owner 的治理权占比低于激活下限 |
| `ZeroTotalGovPower(address tokenAddress)` | 社区总治理权为零，无法计算激活下限 |
| `ZeroParticipationAmount()` | 加入、撤回或 Provider 撤回金额为零 |
| `BelowMinJoinAmount(uint256 actual, uint256 minAmount)` | 首次加入量低于链群最小加入量 |
| `WithdrawAmountExceeded(uint256 amount, uint256 joined)` | 撤回超过自有余额 |
| `GroupMaxJoinAmountExceeded(uint256 memberId, uint256 actual, uint256 limit)` / `ActionMaxJoinAmountExceeded(uint256 memberId, uint256 actual, uint256 limit)` | 加入后的成员总量超过链群上限 / 行动上限 |
| `GroupCapacityExceeded(uint256 groupId, uint256 actual, uint256 limit)` | 加入后的链群总量超过 `maxCapacity` |
| `GroupAccountsFull(uint256 groupId, uint256 count, uint256 maxCount)` | 首次加入时链群成员数已达 `maxAccounts` |
| `AlreadyInOtherGroup(uint256 memberId, uint256 existingGroupId, uint256 requestedGroupId)` | 同一行动内成员已归属其他链群 |
| `NotJoined(address tokenAddress, uint256 actionId, uint256 memberId)` / `AlreadyJoined(address tokenAddress, uint256 actionId, uint256 memberId)` | 未加入时退出 / 重复加入服务 Proposal |
| `QuotaArrayLengthMismatch(uint256 memberIdsLength, uint256 amountsLength)` / `QuotaMemberIsProvider(uint256 providerId)` / `ZeroQuotaAmount(uint256 memberId)` / `QuotaNotGranted(uint256 groupId, uint256 providerId, uint256 memberId)` | Provider 额度批量参数不合法 |
| `InsufficientProviderQuota(uint256 providerId, uint256 required, uint256 available)` | Provider 额度不足 |
| `OriginScoresEmpty()` / `VerificationBatchTooLarge(uint256 count, uint256 maxCount)` / `ScoreLimitExceeded(uint256 index, uint256 score, uint256 maxScore)` | 验证批次为空 / 超过 100 项 / 原始分超过 100 |
| `ScoreCountExceeded(uint256 startIndex, uint256 count, uint256 maxCount)` | 验证批次越过该链群成员总数；`maxCount` 为该链群该轮成员总数（限定名口径，不再是裸的实际值字段名） |
| `StartIndexMismatch(uint256 expected, uint256 actual)` | 验证批次跳跃、重复或乱序；`expected` 为该链群当前已验证数量，`actual` 为调用者传入的 `startIndex` |
| `ZeroVerifierGovPower(address tokenAddress, uint256 verifierId)` | 验证者没有有效治理权 |
| `NoActiveApplication(uint256 verifierId)` | 没有当前申请或申请已失效 |
| `VerifierNotElected(uint256 verifierId, uint256 round)` | 提交评分者不是当前验证轮该项行动的唯一当选验证者（该轮无当选者，或当选者不是该 `verifierId`） |
| `ApplicationStopped(uint256 applicationId)` | 对已停止接票的申请继续投票、修改说明或重复停止 |
| `ApplicationOverdue(uint256 applicationId, uint256 round)` | 最近三次实际当选中有已逾期未完成验证的轮次（`round` 为该失职轮），申请不能再接票 |
| `ApplicationStillResponsible(uint256 applicationId, uint256 round)` | 仍有未到期的验证责任（`round` 为仍在期限内的当选轮），不能撤回申请取回押金 |
| `ReapplicationInStoppedRound(uint256 round)` | 在同一投票轮停止接票后又重新申请 |
| `GroupVerificationAlreadyComplete(uint256 groupId, uint256 round)` | 已完成验证的链群重复提交 |
| `UnknownSourceAction(address sourceTokenAddress, uint256 sourceActionId)` | 二次分配配置的源行动不是本 Executor 创建 |
| `RecipientArrayLengthMismatch(uint256 recipientIdsLength, uint256 ratiosLength, uint256 remarksLength)` | 二次分配三数组不等长 |
| `TooManyRecipients(uint256 count, uint256 maxCount)` / `ZeroRecipientRatio(uint256 recipientId)` / `DuplicateMemberId(uint256 memberId)` / `RecipientIsGroupId(uint256 groupId, uint256 recipientId)` | 接收人配置不合法 |
| `DistributionOverflow(uint256 configured, uint256 limit)` | 配置比例总和超过上限 `1e18` 时拒绝；正好 `1e18` 合法 |
| `RewardAlreadyMinted(tokenAddress, actionId, memberId, round)` | 重复成员结算（Executor 层）；服务角色整轮领取时只有已领项、没有可领项也回此错误。行动级的重复铸造由 Mint 回滚 `ProposalRewardAlreadyMinted(tokenAddress, round, proposalId)` |
| `BatchLengthMismatch(uint256 actionIdsLength, uint256 roundsLength)` | 批量成员结算的两个平行数组长度不一致 |
| `TooManyMemberRewardActions(uint256 actual, uint256 limit)` | 批量成员结算的项数超过 4（协议级编译期常量） |
| `ProviderRewardAlreadyMinted(address serviceTokenAddress, uint256 serviceActionId, uint256 round, uint256 sourceActionId, uint256 groupId, uint256 providerId)` | Provider 对同一服务行动、轮次、链群与来源行动重复领取 |
| `RecipientRewardAlreadyMinted(address serviceTokenAddress, uint256 serviceActionId, uint256 round, uint256 sourceActionId, uint256 groupId, uint256 recipientId)` | 合伙人对同一服务行动、轮次、链群与来源行动重复领取 |
| `ZeroProviderReward(uint256 sourceActionId, uint256 groupId, uint256 providerId)` | 显式单笔领取 Provider 激励时该来源项计算为零 |
| `ZeroRecipientReward(uint256 sourceActionId, uint256 groupId, uint256 recipientId)` | 显式单笔领取合伙人激励时该来源项计算为零 |
| `ZeroOwnerRewardRemaining(uint256 groupId)` | 成员级合并结算时 owner 预算非零但已全部分给合伙人与 Provider，owner 没有可领余额 |
| `RewardArraysLengthMismatch(uint256 sourceActionIdsLength, uint256 groupIdsLength)` | 合伙人 / Provider 批量领取的两个平行数组长度不一致 |
| `TooManyRewards(uint256 actual, uint256 limit)` | 合伙人 / Provider 批量领取单笔超过 32 个来源项（协议级编译期常量） |
| `ZeroEffectiveJoinAmount(address tokenAddress, uint256 actionId, uint256 memberId)` | LP 成员结算无产出且成因在成员侧：该成员有效加入量（份额）为零 |
| `ZeroFinalScore(address tokenAddress, uint256 actionId, uint256 memberId)` | GroupAction 成员结算无产出且成因在成员侧：已验证轮内该成员最终验证得分为零 |
| `ZeroRewardWeight(address tokenAddress, uint256 actionId, uint256 memberId)` | Service 成员结算无产出且成因在成员侧：该轮没有任何角色权重（未按轮加入，或已加入但 owner 切片、验证者权重、合伙人/Provider 归属来源都为零）；轮级预算或来源分母为零时先回 `MemberRewardPoolEmpty`（先于本项，已加入与未加入相同） |
| `MemberRewardPoolEmpty(address tokenAddress, uint256 round)` | 成员结算无产出且成因在轮级：轮次未完成验证 / 有效参与总量 / 最终得分总量 / **服务轮分母（全部源行动激励之和）** 为零 / 行动激励为零，本轮没有分配路径（Service 侧该判定先于成员侧权重判定） |
| `MemberRewardRoundedToZero(address tokenAddress, uint256 round, uint256 memberId)` | 成员结算无产出且成因是逐项取整：分子非零但结果向下取整为零 |
| `ActionNotCreated(tokenAddress, actionId)` | 行动尚未创建（`createdRound == 0`）：链群激活、验证者申请、LP 与服务 `join`（各自在参数/轮次判定之后、写入之前先判本执行器创建记录）、以及三个 Executor 的成员结算（含批量）都拒绝 |
| `RoundNotStarted(uint256 requiredRound, uint256 currentRound)` | 对应阶段的 Round 小于 1：`requiredRound` 恒为 1，`currentRound` 为推导出的 0（`currentVoteRound` 写作 `(1, phase)`，因 `phase < 1` 时 phase 恒为 0，载荷与 `(1, 0)` 等价） |
| `RoundBeforeActionCreated(uint256 round, uint256 createdRound)` | 成员结算的 `round` 早于行动创建轮（行动已存在），三个 Executor 一致 |
| `RoundAfterMintWindow(uint256 round, uint256 mintRound)` | 成员结算的 `round` 超过当前铸币轮（仅当铸币阶段已开始且 `mintRound != 0`） |
| `ActionTokenParentMismatch(address actionTokenAddress, address serviceTokenAddress, address actualParentTokenAddress)` | 服务代币不是行动代币，且行动代币的实际父币不是服务代币；载荷同时给出行动代币、服务代币与实际父币 |

本表只列常见错误，完整清单以 `registry/errors.md`（并由 `script/check_errors.py` 从各仓 `src/interfaces` 生成）为准；表中不得出现 `src` 未声明的名字。

ActionTarget 读取创建数据里的 Executor 地址，将内层配置原样转发。Executor 按自己的结构体及投票约定校验业务数据。零地址和比例错误按字段命名，参与量按原因分别报 `ZeroParticipationAmount`、`BelowMinJoinAmount` 或 `WithdrawAmountExceeded`。结算轮次在行动创建轮之前时回滚 `RoundBeforeActionCreated`，已开始铸造且超出窗口时回滚 `RoundAfterMintWindow`。阶段未开始时回滚 `RoundNotStarted`，与 `currentMintRound()` 的读面口径一致。以上错误均回滚对应外层交易。

验收见 [Action 验收](08-testing.md)。

## 销毁面

三个 Executor 共用 `MemberRewardMinted` 事件，其中 `GroupServiceExecutor` 与 `LpExecutor` 有真实销毁：GroupService 在治理上限触发时 `burnAmount = ownerBurned`，并把数量写入 `ownerBurnedByMemberId`；LP 在治理上限生效时 `burnAmount = theoreticalReward − mintAmount`，并把数量写入 `burnedRewardByMemberId`，上限关闭或未绑定该成员时为 `0`。两者都在同一笔结算内直接调用行动代币的 `Token.burn`。只有 `GroupActionExecutor` 没有销毁路径，`burnAmount` 恒为 `0`；`GroupActionStorage` 没有对应状态槽（`memberBurnedReward` 已删除），因此 GroupAction 的 `memberReward` 直接返回字面量 `0`，不读任何存储。共享 schema 不因此改变，索引方只需对 GroupAction 按字段取 0 处理，LP 与 GroupService 的 `burnAmount` 必须与行动代币的 `TokenBurned` 一起对账。
