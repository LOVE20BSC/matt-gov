# GroupService Executor

服务 Proposal 的代币为 `serviceTokenAddress`，面向整个 `actionTokenAddress` 社区的 GroupAction，不绑定单个源 actionId。两者必须相同，或服务代币是行动代币的直接父币；其他关系在创建时拒绝。服务 Proposal 绑定本 Executor，其 Proposal ID 在 Action 层统一以 `serviceActionId` 称呼（Action ID 别名）。

阶段和源行动查询见 [服务验证复用](02-phase-model.md#服务验证复用)。GroupService 直接读取来源社区的当轮总激励与验证者权重。这两个量由 GroupAction 在完成各行动最后一批评分时累加。服务 Proposal 的预算来自 Core 的单项提案激励。

状态集中在 `GroupServiceStorage.Layout`；字段的插入、删除或重排都会移动后续槽位。本仓无生产部署，Layout 变更后必须整体重新部署；若已有部署，只能尾部追加。

## 权重

| 符号 | 含义 |
| --- | --- |
| `A[a]` | 源 GroupAction a 的行动分配总额，即 `generatedActionReward` 返回的 proposalReward；按链群切片 floor 后其和不超过 `A[a]` |
| `r` / `publicVerifierRatio` | 服务 Proposal 绑定的公共验证者比例，`1e18` 精度，取值严格位于 `(0, 1e18)`；各源行动统一取该值（不再由验证者在申请时自报） |
| `p` / `providerIncentiveRatio` | 服务 Proposal 绑定的 Provider 市场比例，`1e18` 精度，取值 `[0, 1e18]`（0 与 `1e18` 均合法；0 关闭 Provider 分账） |
| `totalGroupActionReward` | `actionTokenAddress` 社区本轮全部 GroupAction 的 `A[a]` 之和，即本服务轮次的分母 |
| `publicVerifierId[a]` | 行动 a 在目标轮当选的验证者 verifierId |
| `m` | 结算主体 memberId；作为链群 owner 时也是 groupId |
| `groupReward(a, m)` | Group m 在行动 a 的激励切片，按链群得分占比从 `A[a]` 向下取整 |
| `groupTotalSourceReward(m)` | `totalGeneratedActionRewardByGroupId(actionTokenAddress, round, m)`，Group m 本轮已登记产出行动的激励之和 |
| `providerSourceReward(a, m, pid)` | Provider `pid` 在行动 a / 链群 m 的归属激励，即 `generatedActionRewardByGroupIdByProviderId(actionTokenAddress, round, a, m, pid)` |
| `serviceReward` | 本服务 Proposal 的整笔激励 |
| `ownerBudget(m)` | 治理上限后的链群 owner 预算，即下节 `actualOwnerReward(m)` |

```text
A[a] = generatedActionReward(actionTokenAddress, round, a)                 // 该行动自身的行动激励
D    = Σ_a A[a]                                                          // 验证完成时累计

verifierWeightNumerator(m) = Σ_{a: verifier(actionTokenAddress, round, a) == m} A[a]
ownerWeightNumerator(m)    = Σ_{a: A[a] > 0} groupReward(a, m) = groupTotalSourceReward(m)

theoreticalVerifierReward(m) = mulDiv(serviceReward, r * verifierWeightNumerator(m), D * 1e18)
theoreticalOwnerReward(m)    = mulDiv(serviceReward, (1e18 - r) * ownerWeightNumerator(m), D * 1e18)
```

每个 GroupAction 在所有参与链群完成评分、且总分与来源激励均为正时，将 `A[a]` 计入来源社区的轮次总额与该轮当选验证者的权重。投票已在验证前结束，Core 的奖池自首票预留，单项激励在该轮关闭后固定。`totalGroupActionReward` 直接读取 `totalGeneratedActionReward`。验证者权重读取 `totalGeneratedActionRewardByVerifierId`，服务行动在结算时应用自己的 `publicVerifierRatio`。

Owner 结算和预览从 GroupAction 的 `totalGeneratedActionRewardByGroupId` 读取权重：已固化的按轮链群总额（`totalSourceRewardByGroupId`，首次有金额的结算写入）优先，没有固化值时直接读 GroupAction；之后逐项用 `generatedActionRewardByGroupId` 与该链群历史得分现算 `groupReward(a, m) = floor(A[a] × finalScore(a, m) ÷ totalFinalScore(a))`。链群在目标轮没有参与记录时权重为零；链群无正分时该项切片为零。取消激活或后续轮次的退出不影响已结束轮次的切片。所有 Owner 权重之和至多为 `D`。逐项舍入产生的剩余份额留在服务合约。

父币服务使用父币 Proposal 预算，并以子币的总额和权重计算分配比例。来源权重与用于计算治理上限的治理权都取该轮验证阶段。

完整 ABI 见 [`IGroupServiceExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupServiceExecutor.sol)（继承 [`IGroupRecipients.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupRecipients.sol) 的二次分配配置面）。

内层创建配置传 `abi.encode(GroupServiceCreationParams(...))`，含 `actionTokenAddress`、`govRatioMultiplier`、`publicVerifierRatio` 和 `providerIncentiveRatio` 四项，共 **128 字节**（4 × 32）。创建回调先校验调用者是 Submit，再检查本 Executor 的持久创建记录；同一 `(tokenAddress, actionId)` 重复创建回滚 `AlreadyCreated(tokenAddress, actionId)`，且该守卫早于长度与配置校验。首次创建时，长度不等于 128 回滚 `InvalidCreationDataLength(length, expectedLength)`；长度正确但首字高 96 位非零（地址编码无效）回滚 `InvalidCreationDataEncoding()`。解码后按序校验：`actionTokenAddress` 为零回滚 `ZeroActionTokenAddress()`；`publicVerifierRatio == 0 || publicVerifierRatio >= 1e18` 回滚 `InvalidRatioForPublicVerifier(value)`；`providerIncentiveRatio > 1e18` 回滚 `InvalidProviderIncentiveRatio(ratio)`；`actionTokenAddress != serviceTokenAddress` 时要求 `actionTokenAddress` 的直接父币是服务代币，否则回滚 `ActionTokenParentMismatch(actionTokenAddress, serviceTokenAddress, actualParentTokenAddress)`。`govRatioMultiplier` 不设范围校验。四项配置按 `serviceTokenAddress + serviceActionId` 读取，创建时由 `ServiceActionCreated` 完整记录。投票传 `0x`，非空回滚 `UnexpectedVoteData()`。

`constructor(groupActionExecutorAddress)` 只收 GroupAction Executor。`ExecutorBase` 从 `IGroupActionExecutor(groupActionExecutorAddress).MINT_ADDRESS()` 派生 Mint，并缓存 Submit、Vote、Stake、MemberNFT 与 Phase；GroupService 另从 Stake 派生 Launch。依赖有代码由 `DeployAction` 广播前校验；`21_check.sh` 复核 `MINT_ADDRESS()`、`SUBMIT_ADDRESS()`、`VOTE_ADDRESS()`、`STAKE_ADDRESS()`、`MEMBER_NFT_ADDRESS()`、`PHASE_ADDRESS()`、`LAUNCH_ADDRESS()` 与 `GROUP_ACTION_EXECUTOR_ADDRESS()`。构造函数没有重复初始化或改绑入口。

**没有独立加入与退出**。GroupService Executor 不提供 `join`、`exit`、`ServiceJoined`、`ServiceExited`、`AlreadyJoined` 或 `NotJoined`，也不保存服务成员登记。链群 owner、公共验证者、Provider 和合伙人的资格与权重，完全由来源 GroupAction 在目标轮的参与、验证与分账结果形成。完成来源验证并进入服务可结算阶段后，各 MemberNFT 当前持有人可以直接通过角色汇总、单角色或批量领取入口结算，无须先登记服务成员。

### 参与查询

三个内置 Executor 共享 [`IActionParticipation.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IActionParticipation.sol) 中 `IActionParticipationView` 声明的 `joinedAmountByActionId`、`joinedAmountByMemberId` 与 `joinTokenAddress` 三项只读能力。`IActionParticipation` 继承该视图并增加 `exit`，完整接口由 LP 与 GroupAction 实现。GroupService 只实现共享只读视图，没有服务参与写入。三个查询以服务的 `serviceTokenAddress + serviceActionId` 定位服务 Proposal，`serviceActionId` 不选择单个底层来源 GroupAction。

`joinedAmountByActionId` 返回来源社区全部 GroupAction 在指定来源加入轮仍未释放的链群激活质押与验证者申请押金之和。`joinedAmountByMemberId` 返回同一总量中归属于指定 `memberId` 的部分。作为链群 owner 时，用于匹配激活质押的身份键是 `groupId`。作为验证者时，用于匹配申请押金的身份键是 `verifierId`。`groupId` 与 `verifierId` 都是 MemberNFT 的 `memberId`。同一 MemberNFT 同时持有两种角色或涉及多个来源行动时，各笔实际锁定金额相加。

两类锁定资金都使用来源社区代币，也就是服务的 `actionTokenAddress`。`joinTokenAddress` 返回该社区代币。当服务代币是来源社区代币的直接父币时，两者不同。它不是来源 GroupAction 的成员参与资产，后者可能使用 LP token 等其他代币。来源资产须以来源社区 `tokenAddress` 和来源 `actionId` 调用 `GroupActionExecutor.joinTokenAddress` 查询，服务行动 ID 不能代替来源行动 ID。

两个金额按来源加入轮读取，轮次等于 `phase - 1`。查询当前来源加入轮时反映最新锁定余额，查询过去轮次时返回该轮结束时快照。来源端 `totalActivationStakeByRound`、`activationStakeByGroupIdByRound`、`totalVerifierStakeByRound` 与 `totalVerifierStakeByRoundByVerifierId` 都按同一轮次键保存记录。

验证者申请押金按全部申请人的原始锁定金额计数，与申请是否获得票、是否当选或是否逾期失职无关。已停止或已逾期但在成功取消前的申请仍计入，查询不扣除按失职记录估算的惩罚。修改说明或停止接票不改变金额。成功取消申请会从该交易所属的 `phase - 1` 轮次起移除整笔原始押金，包括退款前销毁的部分。取消失败时整笔押金保留，所有轮次读数不变。较早轮次在之后发生取消时仍保留原有轮末快照。

这些查询只表示来源社区的锁定质押参与量，不创建服务成员、服务加入或服务退出状态。它们不改变 Group Chat 参与资格、角色奖励资格、申请与投票归档、验证结果或既有惩罚与奖励结算。

[组织验收](../../acceptance.md#groupservice-结算) 按「服务预算 → 轮级来源分母 → 角色权重 → 取整」的顺序判断：服务 Proposal 激励为零、轮次未完成验证或来源分母为零时先回滚 `MemberRewardPoolEmpty(tokenAddress, round)`；分母非零而该成员没有任何角色权重时回滚 `ZeroRewardWeight(tokenAddress, actionId, memberId)`；有权重和预算但结算额取整为零时回滚 `MemberRewardRoundedToZero(tokenAddress, round, memberId)`。无效请求不会提前触发整笔提案奖励铸造。

## 治理上限

只约束链群 owner，公共验证者、合伙人与 Provider 按各自工作量与分账规则获得权重激励，不受该上限影响。owner 超出上限的部分销毁，不转给其他角色：

```text
W(m)   = (1e18 - r) * ownerWeightNumerator(m)                            // 不提前取整
govPhase    = round + 2
communityGovPower = totalGovPower(actionTokenAddress, govPhase)
govRatio(m) = communityGovPower == 0 ? 0 : mulDiv(govPower(actionTokenAddress, govPhase, m), 1e18, communityGovPower)
cap(m)      = multiplier == 0 ? 上限关闭 : mulDiv(govRatio(m), multiplier, 1e18)

actualOwnerReward(m) = (multiplier == 0 || cap(m) >= ceilDiv(W(m), D))
    ? theoreticalOwnerReward(m)
    : mulDiv(serviceReward, cap(m), 1e18)
ownerOverflow(m) = theoreticalOwnerReward(m) - actualOwnerReward(m)
```

上限判定等价于交叉相乘 `cap(m) * D >= W(m)`，即 `cap(m) >= ceilDiv(W(m), D)`；实现对 ratio 不先取整，但按后一形式比较：除法形式不会溢出，任意 `govRatioMultiplier`（含极大值）都不会让结算回滚并锁死该行动。上限未触发时 `actualOwnerReward == theoreticalOwnerReward`，不产生取整粉尘销毁；触发时按 `cap(m)` 全额向下取整。

其中 `theoreticalOwnerReward(m)` 使用上节权重公式。治理上限按来源社区的验证阶段（`round + 2`）读取成员治理权与社区总治理权。上限启用且社区总治理权为零时，销毁 owner 理论激励。乘数为零时关闭上限。已结算的查询返回记录结果。

`govRatioMultiplier`、`publicVerifierRatio` 与 `providerIncentiveRatio` 来自服务 Proposal 的创建配置。Owner 超额按人记入 `ownerBurnByGroupId`，由 Executor 在 owner 领取时调用服务代币的 `burn(amount)` 并发出 `ServiceOwnerRewardBurned(serviceTokenAddress indexed, serviceActionId indexed, round, groupId indexed, amount)`。这是已铸代币的余额销毁。未达标服务 Proposal 的预留额度可通过 Core 的 `burnProposalReward` 释放。

## Provider 激励

链群 owner 的整轮预算 `ownerBudget(m)` 先按 `p` 划出 Provider 市场预算；外部 Provider 按其在来源 GroupAction 中登记的归属得分分享市场预算，群主自身作为 Provider 的归属份额不付给 Provider，而是计入二次分配基数。比例 `p` 随创建配置固定，同一服务 Proposal 的所有来源行动、链群与轮次共用。

```text
providerBudget(m)             = floor(ownerBudget(m) × p / 1e18)
ordinaryBudget(m)             = ownerBudget(m) - providerBudget(m)
providerReward(a, m, pid)     = floor(providerBudget(m) × providerSourceReward(a, m, pid) / groupTotalSourceReward(m))
```

- 归属口径：GroupAction 在验证时按 Provider 得分登记归属——成员首次加入链群时确定的归属 Provider（没有外部归属时归群主）获得该成员当轮 `participationAmount × originScore` 的得分，Provider 的归属激励为 `floor(A[a] × Provider 得分 ÷ totalFinalScore(a))`。`pid == m`（群主自身）的归属份额返回 `0`，不能作为外部 Provider 领取；它计入二次分配基数。
- `p == 0`：`providerBudget = 0`，Provider 分账整体关闭；`providerReward` 查询返回零，身份汇总与合并领取跳过 Provider 候选份额，二次分配以整笔 `ownerBudget(m)` 为基数。`p > 0` 时 `ownerBudget(m)` 严格按上式切分，`providerBudget` 的逐项取整余数留在服务合约，不转给 owner、合伙人或验证者。
- 领取按 `(serviceTokenAddress, serviceActionId, round, groupId, sourceActionId, providerId)` 记账，鉴权为 `providerId` 当前 NFT 持有人且 `nonReentrant`。单笔入口 `mintProviderRewardBySourceActionIdByGroupId` 只能领取该来源项；批量入口 `mintProviderRewards` 用两组平行数组按下标配对（长度不等回滚 `RewardArraysLengthMismatch(sourceActionIdsLength, groupIdsLength)`，单项超过 32 项回滚 `TooManyRewards(actual, 32)`）；整轮入口 `mintProviderReward` 枚举 GroupAction 登记的该 Provider 候选链群与行动并只领取剩余的项。同一来源项重复领取回滚 `ProviderRewardAlreadyMinted(serviceTokenAddress, serviceActionId, round, sourceActionId, groupId, providerId)`；显式单笔领取的金额取整为零回滚 `ZeroProviderReward(sourceActionId, groupId, providerId)`；整轮入口没有可领取项时按成因回滚 `RewardAlreadyMinted` / `ZeroRewardWeight` / `MemberRewardRoundedToZero`。
- 逐笔转账由 `ProviderPaid(serviceTokenAddress indexed, serviceActionId indexed, round, groupId indexed, sourceTokenAddress, sourceActionId, providerId, amount)` 留痕，每个来源项一条；已领取额按同一键保存，`providerRewardBySourceActionIdByGroupId` 返回单笔金额与 `isMinted`，整轮 `providerReward` 返回待铸造量、已铸造量与状态。Provider 与合伙人可先于群主领取，也可在群主之后领取；首次有效结算会触发整笔服务预算的铸造，领取顺序不影响分账与销毁金额。
- 候选来源枚举：`groupIdsWithProviderRewardByProviderId` 与 `actionIdsWithProviderRewardByGroupIdByProviderId` 按 `(offset, limit, reverse)` 分页转发 GroupAction 的 Provider 归属索引；未绑定来源代币或轮次不可结算时返回空数组与 `0`，不回滚。

## 二次分配

groupId 的当前 NFT 持有人按 `sourceTokenAddress + sourceActionId + groupId + round` 配置 `recipientIds[]`、`ratios[]`、`remarks[]`；查询指定 `round` 没有配置时，回退到不晚于该轮的最近配置，不使用未来轮次；不存在更早配置时视为未配置。所有对同一源行动提供激励的服务 Proposal 复用该配置。接收者为 memberId，比例使用 `1e18` 精度。

二次分配的基数是 `partnershipBudget(a, m)`：普通预算（`ownerBudget(m) - providerBudget(m)`）按该行动的链群切片占比分摊，Provider 市场中群主自身归属份额也计入基数；外部 Provider 的市场份额按 [Provider 激励](#provider-激励) 直接给 Provider，不参与二次分配；公共验证者份额直接给当轮当选验证者，不参与二次分配。

```text
partnershipBudget(a, m) = floor(ordinaryBudget(m) × groupReward(a, m) / groupTotalSourceReward(m))
                        + floor(providerBudget(m) × providerSourceReward(a, m, m) / groupTotalSourceReward(m))
recipientReward(a, m, rid) = floor(partnershipBudget(a, m) × recipientRatio(a, m, rid) / 1e18)
ownerRemaining(m) = ownerBudget(m) - providerBudget(m)
                  + floor(providerBudget(m) × groupProviderSourceReward(m) / groupTotalSourceReward(m))
                  - Σ_{a, rid} recipientReward(a, m, rid)
```

`groupProviderSourceReward(m) = totalGeneratedActionRewardByGroupIdByProviderId(actionTokenAddress, round, m, m)` 是群主作为 Provider 的整轮归属份额；`ownerRemaining` 即 owner 最终自留额，包含无配置行动的整份切片与全部逐项取整余数。

二次分配配置接口见 [`IGroupRecipients.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupRecipients.sol)（实现库为 `GroupServiceRecipients`，接口文件名沿用旧名）：配置枚举 `actionIdsWithRecipients`、按链群分页的 `groupIdsByRecipientId` / `actionIdsByGroupIdByRecipientId`、`recipients` / `recipientRatio`。结算结果查询在 [`IGroupServiceExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupServiceExecutor.sol)：`recipientReward` 返回整轮待铸造/已铸造/状态，`recipientRewardBySourceActionIdByGroupId` 返回单笔金额与 `isMinted`。

setRecipients 沿用旧 GroupRecipients 语义：只写当前验证 Round，不允许指定已结束轮次；同轮更新覆盖该轮配置。源行动未由本 Executor 创建时回滚 `UnknownSourceAction(sourceTokenAddress, sourceActionId)`；三数组等长回滚 `RecipientArrayLengthMismatch(recipientIdsLength, ratiosLength, remarksLength)`、最多 8 项回滚 `TooManyRecipients(count, MAX_RECIPIENTS_PER_ACTION)`（协议级编译期常量）、逐项比例为正回滚 `ZeroRecipientRatio(recipientId)`、接收 NFT 有效（无效由 `IMemberNFT.ownerOf` 回滚）、不得重复回滚 `DuplicateMemberId(memberId)`、不得等于 groupId 回滚 `RecipientIsGroupId(groupId, recipientId)`；缺失链群回 `GroupNotExist(groupId)`，非 groupId 当前持有人调用回滚 `NotGroupOwner(groupId)`，且鉴权先于轮次校验。**校验次序（实现口径）**：链群存在性与调用者（`onlyGroupOwner`：`GroupNotExist` → `NotGroupOwner`）→ 轮次（`currentVerifyRound()` 作为实参先求值）→ 参数（`_checkRecipients`：三数组等长 / 条数 / 比例 / 重复 / 自身 / 接收 NFT 有效）→ 源行动存在性（`UnknownSourceAction`）→ 上限资格（非空配置、该 action 不在累计集合、集合已达 `MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP` 时回滚 `RecipientActionsLimitExceeded(address sourceTokenAddress, uint256 groupId, uint256 actual, uint256 limit)`，`actual` 为判定时集合内的源行动数、`limit` 为该上限常量）。`E-GR-02` 的处置范围是**库内顺序**：参数先于源行动存在性；外层修饰器的链群存在性与调用者顺序未变，也没有被重排。全部传空表示显式清空，该轮及后续回退到空配置，不能重新找到清空前配置。没有配置时 owner 保留全部该项预算。转账对象是**结算时**接收 NFT 的当前持有人：配置只固定名单与比例，所有权在结算那一刻判定，NFT 转让后新持有人取得该轮分配。配置变更发 `RecipientsChanged`，按新表→旧表携带 `recipientIds`/`ratios`/`remarks` 与 `prevRecipientIds`/`prevRatios`/`prevRemarks`；`remarks` 每条不超过 `256` 字节，条数不超过 `MAX_RECIPIENTS_PER_ACTION`；单条超出回滚 `RemarkTooLong(index, length, maxLength)`。

配置按 `sourceTokenAddress + groupId` 维护按轮枚举：本轮非空写入登记源行动、显式清空移除，`actionIdsWithRecipients(sourceTokenAddress, groupId, round, offset, limit, reverse)` 分页返回该轮有效的已配置源行动与真实总数（懒继承到不晚于该轮的最近记录；同轮配置更新会重写该轮快照）。该集合是**累计集合**而非本轮集合：跨轮继承的项仍占位并计入上限，单个 `(sourceTokenAddress, groupId)` 最多登记 `MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP`（16）个源行动；配满后须先对其中一个已登记行动显式清空（传空表）才能为新行动让位。该集合用 swap-and-pop 删除：同一 `offset` 的返回内容不保证跨调用稳定，`reverse` 也不等于「新到旧」；调用方不得跨调用缓存 `offset`，也不得按「先拉首页再增量补页」拼接。

配置比例总和不得超过 `1e18`，超过回滚 `DistributionOverflow(configured, limit)`；正好 100% 合法。判据逐项前置：单项大于 `1e18` 时 `configured` 为该单项值，累计超过 `1e18` 时为「已累计 + 本项」，两种情况都不进入 `uint256` 溢出（不产生 `Panic`）。金额逐步向下取整：

```text
amount[i] = mulDiv(partnershipBudget(a, m), ratios[i], 1e18)
```

各项取整后的总支出不得超过对应预算，预算层与 recipient 层的舍入余数都归 owner；100% 分配不得下溢。旧版两处双重 floor 曾使「单链群理论激励之和」超过可铸造量，100% 分配时 `mintReward - distributed` 下溢、整笔铸造回滚；本版全部中间量不提前截断，**`Σ 转账 + 销毁 ≤ serviceReward` 为承重不变量**，回归用例见 [Action 验收](08-testing.md)。

**结算事件与资产还原**。成员级合并结算（`mintMemberReward` / `mintMemberRewards`）每次结算发出两条事件：基座的 `MemberRewardMinted(tokenAddress, actionId, memberId, round, mintAmount, burnAmount)` 记公共口径，本接口的 `ServiceRewardsDistributed(serviceTokenAddress indexed, serviceActionId indexed, round, actionTokenAddress indexed, memberId, verifierReward, ownerReward, ownerRemaining)` 追加 owner 与验证者细分。`MemberRewardMinted.mintAmount` 是**聚合值**：owner 自留 + 验证者份额 + 逐笔 `RecipientPaid` + 逐笔 `ProviderPaid`；`burnAmount = ownerBurned`。`ServiceRewardsDistributed` 的 `verifierReward` 是本次给验证者的金额，`ownerReward` 是本次结算的治理上限后 owner 预算（owner 无份额时为 0），`ownerRemaining` 是 owner 自留；合并结算且 `ServiceRewardsDistributed` 发出时满足 `verifierReward + ownerRemaining + Σ RecipientPaid + Σ ProviderPaid == mintAmount`。按角色单独领取的入口不发 `MemberRewardMinted`，只发自己的明细事件与（owner / 验证者路径的）`ServiceRewardsDistributed`。角色金额与状态分别读 `groupOwnerReward`、`verifierReward`、`recipientReward`、`providerReward`，四组汇总读 `memberRewardDetail`；`groupOwnerRewardBudget` 给出治理上限前后的 owner 预算（差值为应销毁量，销毁由 `ServiceOwnerRewardBurned` 留痕）。

逐笔转账由 `RecipientPaid(serviceTokenAddress, serviceActionId, round, groupId, sourceTokenAddress, sourceActionId, recipientId, amount)` 留痕（每个收款人一条；`serviceTokenAddress`、`serviceActionId`、`groupId` 为 indexed，即第 1、2、4 个字段，`round` 不 indexed，字段顺序以 `IGroupServiceExecutor.sol` 为准）；Provider 的逐笔转账由同形的 `ProviderPaid(...)` 留痕（见 [Provider 激励](#provider-激励)）。事件流连同 `MemberRewardMinted`、`ServiceOwnerRewardBurned` 与服务代币的 `TokenBurned` 可完整还原结算的全部资产变化。

结算内的事件顺序固定为：写成员账本 → 首次有效结算经 `ProposalReward.mintIfNeeded` 铸造整笔服务预算（Core 的 `ProposalRewardMinted`，由 Mint 发出）→ `TokenBurned` / `ServiceOwnerRewardBurned`（若有销毁）→ 一次 `safeTransfer`（owner 余量与验证者份额合并转出）→ 逐笔 `RecipientPaid` → 逐笔 `ProviderPaid` → `MemberRewardMinted` → `ServiceRewardsDistributed`。`MemberRewardMinted` 晚于最后一条 `RecipientPaid` / `ProviderPaid`，并早于 `ServiceRewardsDistributed`。

## 入口与鉴权主体

按 dev-standards §5.5 列出映射；本合约的链群 owner 判定留在自身（没有对应业务库），成员判定走基座：

| 入口 | 鉴权主体 | 定义位置 | 调用方附加 |
| --- | --- | --- | --- |
| `setRecipients` | `groupId` 当前持有人 | 本合约 `onlyGroupOwner`（`GroupServiceRecipients` 库不判调用者） | 无锁（只读依赖） |
| `mintGroupOwnerReward`、`mintVerifierReward` | `memberId` 当前持有人 | `ExecutorBase.onlyMemberOwner` | 均 `nonReentrant` |
| `mintRecipientReward`、`mintProviderReward` | `recipientId` / `providerId` 当前持有人 | `ExecutorBase.onlyMemberOwner` | 均 `nonReentrant` |
| `mintRecipientRewards`、`mintProviderRewards` | `recipientId` / `providerId` 当前持有人 | `ExecutorBase.onlyMemberOwner` | 均 `nonReentrant`；平行数组长度检查在鉴权之后 |
| `mintMemberReward`、`mintMemberRewards` | `memberId` 当前持有人 | `ExecutorBase.onlyMemberOwner` | 合并结算入口 |
| `onProposalCreated` / `onProposalSubmitted` / `onProposalVoted` | Submit / Vote | Executor 回调鉴权 | 库内不重复判定 |
| `groupOwnerReward`、`verifierReward`、`recipientReward`、`providerReward`、`memberRewardDetail`、`recipientRewardBySourceActionIdByGroupId`、`providerRewardBySourceActionIdByGroupId` 等查询 | 无（只读） | — | — |

`GroupServiceRecipients` 是被 `delegatecall` 的库：它只提供配置写入与查询的内部实现，鉴权由调用方（本合约）先行完成——库单独被调用不具备鉴权能力（同 `05-group-action-executor.md` 的库内回调口径）。接口文件名 `IGroupRecipients.sol` 沿用旧名，实现库改名为 `GroupServiceRecipients`，二者不是同一概念，代码搜索按库名。

## 实现约束

- `DistributionOverflow(configured, limit)` 在配置比例总和超过 `limit`（协议上限 `1e18`）时触发；正好 `1e18` 合法。单项超过 `1e18` 直接以该项为 `configured` 触发，不先累加，因此超大比例不会先冒 `Panic(0x11)`。
- **协议常量默认不进 ABI**（与 `05-group-action-executor.md` 的编译期常量段一致）；`PRECISION`、`MAX_RECIPIENTS_PER_ACTION` 与 `MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP` 例外地以 `public constant` 暴露，只为链下对齐取整精度与配置上限，登记为口径偏差，不改变语义。批量领取上限 `MAX_REWARDS_PER_BATCH = 32` 是 `GroupServiceStorage` 的内部常量，**不暴露 getter**；链下按超过上限时的 `TooManyRewards(actual, 32)` 回滚确定该值。
- **`setRecipients` 不设锁**：它只调用只读外部依赖（`IMemberNFT.ownerOf`、本合约自身存储），不动钱；若将来加入外呼或资金路径，必须同批加 `nonReentrant`。
- **轮次契约由调用方保证**：`setRecipients` 的 `round` 必须是当前验证轮，由调用方在提取时确认；库与合约都不把 `round` 与 `currentPhase()` 比较，只把它写成按轮快照。链下按已配置轮读取，不要用未来轮。
- 二次分配配置键为 `sourceTokenAddress + sourceActionId + groupId + round`；分配事件另带服务 Proposal 上下文。
- 二次分配配置面单独声明接口 `IGroupRecipients.sol`，实现落在独立业务库 `GroupServiceRecipients`：与单体 Executor 合并会超过 24,576 字节部署上限。
- ownerBurned 按 `serviceTokenAddress + serviceActionId + round + memberId`（groupId）保存实际销毁量，`ownerRemaining` 按同一键记录；不影响源行动激励的读取；铸造与销毁失败时标记、转账和代币 burn 全部回滚。
- 来源为旧 `LOVE20TKM/extension-group/src/ExtensionGroupService.sol`、`LOVE20TKM/extension-group/src/GroupRecipients.sol` 与 `LOVE20TKM/extension/src/ExtensionBaseReward.sol`。公共验证者份额及全社区分母以本文件 BSC 规则为准。

铸造见 [统一链路](07-minting.md#铸造链路)，验收见 [Action 验收](08-testing.md)。

### 客户端领取与续跑

1. 从服务行动取得来源代币与 GroupAction Executor 地址，按角色读取整轮汇总（`memberRewardDetail` 或 `groupOwnerReward` / `verifierReward` / `recipientReward` / `providerReward`）与逐来源状态。Provider 与合伙人的候选来源先按链群、再按来源行动分页枚举。服务没有“先加入再领取”的前置操作。
2. 预算按目标网络的单笔交易限制估算。首次有效结算会铸造整笔服务预算；其后各笔从服务合约余额支付。Provider / 合伙人的批量领取每笔最多 32 个来源项，超出时按来源链群与行动成对拆批，必要时逐笔领取。
3. 遇到回滚或客户端重启时，先核对交易回执与链上 `isMinted` / 已领取额再重试；重复领取会回滚 `ProviderRewardAlreadyMinted` / `RecipientRewardAlreadyMinted`，整轮入口只会领取剩余项。领取顺序不影响分账与销毁金额。见 [Action 验收](08-testing.md)。

## 状态口径

- 验证阶段结束后，该轮治理上限使用来源社区的固定快照（`round + 2`）。客户端另外读取角色结算状态与铸造状态。
- 分母和验证者权重随评分完成增长。进入服务铸造窗口后直接读取对应来源社区的最终总量，零表示该轮没有正数来源激励。
- 服务代币必须实现 `burn(uint256)`；合约不校验，上限绑定时才暴露，由部署期代币选择保证。
- `RecipientsChanged` 的 `prev*` 是懒继承解析后的**有效值**，不是本轮原值；配置懒继承意味着「配一次永久生效」，集合无法区分「本轮配过」与「继承来的」。
- 角色结算只随候选来源条目增长：合伙人维度由单个 `(sourceTokenAddress, groupId)` 的 `MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP`（16）封顶，上界为 `MAX_RECIPIENT_ACTIONS_PER_TOKEN_GROUP × MAX_RECIPIENTS_PER_ACTION` = 128 次收款人级外呼（每次 `ownerOf` + `safeTransfer` + 一条 `RecipientPaid`）；Provider 维度由 GroupAction 登记的归属链群与行动集合决定，单笔批量最多 32 项。成本由份额承担，与社区行动总数无关。`setRecipients` 不校验链群激活状态，任意链群 owner 可在停用链群上配比例。
- Owner 权重计算的遍历范围最多为来源社区当轮的 1,000 个提案。跨轮累积的参与行动数量不影响遍历长度。

## 错误卷补记（2026-11，X-06 / X-09）

- `E-GR-03`：没有「比例之和为零」的独立错误——空表是显式清空（合法），非空表每项比例必须 `> 0` 故和 `≥ 1`，`Σ ratio == 0` 只能由空表达成，语义自洽。
- `E-GSE-05`：`onlyGroupOwner` 用裸名引用本地 `IGroupServiceExecutorErrors`，`GroupActionManager` 用限定名引用 `IGroupActionManagerErrors`；两处同名同签名，协议级「一名一签名」不受影响。
