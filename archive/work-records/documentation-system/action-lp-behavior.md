# Action 行为稿：LP Executor

> **2026-12-16 后续决定**：设计者确认统一激励铸造上限的治理权取值时点，按该轮首次可铸造阶段的前一阶段末快照。LP 行动改取第 N+1 阶段末（加入阶段末）治理权快照，链群服务维持第 N+2 阶段末（验证阶段末）。下方“结算时按当前治理权计算”的旧描述及此前“按当前权力封顶”的确认已被本次决定取代；当前规则以 [LP Executor 开发规格](../../../../action/docs/specs/02-lp-executor.md) 和 [LP 行动公开说明](../../../../docs/extensions/action/lp-action.md) 为准。

> **设计者已确认。** 本文依据 `LOVE20BSC/action` 提交 `917c4e364e190188bca67786ec4799a29b393f41` 的源码和测试描述 LP Executor 当前行为。

## 行动创建

LP Proposal 的创建数据包含参与凭证地址 `joinTokenAddress`、治理权比例乘数 `govRatioMultiplier` 和首次加入最低治理权比例 `minGovRatio`。创建数据必须符合固定编码长度；参与凭证必须是 Stake 指定 Factory 登记的有效交易对；`minGovRatio` 不得超过 `1e18`。行动配置在创建时写入，不可通过 LP Executor 修改。LP 的投票回调要求投票数据为空。

成员身份使用 MemberNFT 的 `memberId`。任何需要成员授权的 LP 操作都要求调用者是该 NFT 的当前所有者。加入时接收当前所有者实际支付的 LP token，撤回时将 token 退给调用者，也就是调用时的 NFT 当前所有者。

## 加入与时间权重

行动创建后，后续加入轮开放。当前加入轮为 `currentPhase - 1`，因此某次加入发生在阶段 `p` 时，记入加入轮 `p - 1`。首笔加入前，成员当前治理权占社区总治理权的比例必须达到 `minGovRatio`；已有正余额的成员追加时不再检查此最低比例。加入金额必须大于零。

每笔加入根据该加入轮对应 Phase 的起始区块和长度，在加入时记录时间扣减：

```text
deductionAdded = min(amount, floor(amount * elapsedBlocks / phaseBlocks))
memberEffectiveAmount = joinedAmount - memberDeduction
roundEffectiveAmount = roundJoinedAmount - roundDeduction
```

同一轮的余额及扣减分别累计。成员跨轮持续参与时，RoundHistory 将未变余额延续到新轮，但新轮扣减从零开始。因而每轮有效参与量由该轮总参与量减该轮扣减得出，旧轮扣减不会带入新轮。

## 撤回与退出

成员可在当前加入轮部分撤回或全部退出，没有额外退出等待期。撤回金额必须大于零且不超过当前轮余额。部分撤回时，扣减按撤回金额占撤回前余额的比例向下取整减少：

```text
deductionReduction = floor(deduction * amount / joinedAmount)
joinedAmount -= amount
deduction -= deductionReduction
```

成员扣减和行动总扣减同步减少同一数额。全额撤回及 `exit` 都清除当前轮成员余额、该成员扣减和本轮逐笔加入记录，历史轮数据保留。部分撤回保留逐笔加入区块和金额记录，因此这些数组不再等同当前余额的拆分明细。

部分撤回发出 `LpWithdrawn`。全部撤回或 `exit` 在退款后发出 `LpWithdrawn` 和 `LpExited`。资产和相关事件在同一笔交易内完成，任何一步失败都会回滚。

## 激励计算与铸造

对于 LP 行动轮 `N`，成员在阶段 `N` 投票支持行动，在阶段 `N+1` 参与，从阶段 `N+2` 起可以铸造该轮激励。一个有效成员的理论激励按其该轮有效参与量占全行动有效参与量的比例计算：

```text
theoreticalAmount = floor(proposalIncentive * memberEffectiveAmount / roundEffectiveAmount)
effectiveLpRatio = floor(memberEffectiveAmount * 1e18 / roundEffectiveAmount)
govRatio = floor(memberGovPower * 1e18 / totalGovPower)
govRatioCap = floor(govRatio * govRatioMultiplier / 1e18)
```

治理上限使用结算时当前 Phase 的成员治理权和社区总治理权计算。若 `govRatioMultiplier` 为零，则关闭治理权上限，成员取得理论激励。否则可铸金额受 `min(effectiveLpRatio, govRatioCap)` 限制，未能分配的理论激励由协议销毁。社区总治理权为零且上限启用时，理论激励全部销毁。上限未约束成员份额时，合约直接使用理论金额，避免比例中间值向下取整造成额外的最小单位销毁。

MemberNFT 当前持有人主动调用结算入口。首次有效结算时，LP Executor 通过 Core Mint 将整笔提案激励铸造给自身，再向当前持有人转出可铸金额，销毁超出上限的部分。后续成员结算从 Executor 持有的同一提案激励余额分配。相同成员、行动和轮次只能成功结算一次。若铸造额与销毁额都为零，结算失败。

结算轮参数用于选择历史参与轮次，必须不早于行动创建轮且不晚于当前 LP 铸造轮。当前 LP 铸造轮为 `currentPhase - 2`。最低治理权比例只在首次加入时检查，治理权上限则在结算时按当前治理权计算。
