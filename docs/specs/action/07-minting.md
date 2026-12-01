# 行动铸造、事件与错误

## 铸造链路

```text
Proposal Executor -> Mint -> Executor -> member or role
```

Proposal Executor 是 Mint 的授权调用者。Executor 自身先检查目标轮的参与、验证、分母和成员权重，确认存在有效领取后调用 `Mint.mintProposalReward(tokenAddress, round, actionId, executorAddress)`。Mint 直接铸造给 Executor，Executor 再按业务规则分配给成员或角色。

内置 Action 使用 `ProposalReward.settlement` 和 `ProposalReward.mintIfNeeded`：

- `settlement` 读取 Mint 的 `proposalRewardSettlement`。`Minted` 返回已铸金额和 `true`，`Unsettled` 返回理论金额和 `false`，`Burned` 映射为金额 `0`、状态 `false`。
- `mintIfNeeded` 只在金额非零且尚未铸造时调用 Mint。无效领取先被 Executor 拒绝，不会提前消耗整笔提案奖励。

行动级铸造金额与去重状态只由 Mint 保存。重复铸造回滚 `ProposalRewardAlreadyMinted(tokenAddress, round, proposalId)`。成员结算去重由各 Executor 自己的成员或角色状态位完成。

## 懒铸造时点

| Executor | 何时铸造整笔提案奖励 |
| --- | --- |
| LP | 首次有效成员领取时 |
| GroupAction | 验证完成时只记录本轮 `generatedActionReward`；首次有效成员领取时才铸造 |
| GroupService | 首次有效角色领取时，来源验证与角色权重均通过后铸造 |

提案未达标时，Core 可按 `burnProposalReward` 释放其预留。达到门槛但 Executor 没有有效领取路径时，奖励保持未铸造，不会转给其他成员。

## 事件

| 层 | 事件 | 含义 |
| --- | --- | --- |
| Core | `ProposalRewardMinted` | 一笔提案奖励已按授权铸造给 Executor 指定的接收地址 |
| Action | `MemberRewardMinted` | Executor 已完成某成员或角色的业务结算 |
| LP | `LpJoined` / `LpWithdrawn` / `LpExited` | LP 参与和退出事实 |
| GroupAction | `GroupActionJoined` / `GroupActionWithdrawn` / `GroupActionExited` | 链群参与与退出事实 |
| GroupAction | `ProviderQuotaAdded` / `ProviderQuotaRemoved` / `ProviderQuotaRestored` | Provider 额度变化 |
| GroupService | `RecipientPaid` / `ProviderPaid` / `ServiceRewardsDistributed` | 服务角色分账事实 |

Core 的 `ProposalSubmitted` 是推举事实，Executor 不重复发出同义事件。Action 不再发 `ActionRewardMinted`。

## 关键错误

| 错误 | 条件 |
| --- | --- |
| `NotSubmit(caller)` / `NotVote(caller)` | 回调调用者不是对应 Core 合约 |
| `ActionNotCreated(tokenAddress, actionId)` | 该 Executor 没有创建此行动 |
| `JoinNotOpen(tokenAddress, actionId, currentRound, createdRound)` | LP 或 GroupAction 在当前轮尚未允许加入 |
| `NotMemberOwner(memberId)` | 调用者不是成员 NFT 当前持有人 |
| `RewardAlreadyMinted(tokenAddress, actionId, memberId, round)` | 成员或角色重复结算 |
| `MemberRewardPoolEmpty(tokenAddress, round)` | 轮级参与、验证、分母或提案预算为空 |
| `ZeroEffectiveJoinAmount(...)` | LP 成员有效参与额为零 |
| `ZeroFinalScore(...)` | GroupAction 已验证轮中成员最终得分为零 |
| `ZeroRewardWeight(...)` | GroupService 成员没有角色权重 |
| `MemberRewardRoundedToZero(...)` | 有非零理论份额，但向下取整后金额为零 |
| `BatchLengthMismatch(...)` / `TooManyMemberRewardActions(...)` | 批量成员结算参数非法 |
| `RoundNotStarted(...)` / `RoundBeforeActionCreated(...)` / `RoundAfterMintWindow(...)` | 结算轮次不在允许区间 |

每个 Executor 在自己的接口中声明业务错误。完整 ABI 以 action 仓库的 `src/interfaces/` 为准。
