# Chat 类型与资格

## 内置 Manager

群聊保留三个内置 Manager 和 owner 管理型链群。业务身份统一使用 `memberId`，资格在查询时实时计算。

| Chat 类型 | Manager | 资格 |
| --- | --- | --- |
| 代币社区主群 | `TokenMainManager` | 成员 NFT 当前控制地址的社区代币余额大于零，或成员在该社区的当前治理权大于零 |
| 代币治理群 | `TokenGovManager` | 成员在该社区的当前治理权大于零 |
| 链群行动群 | `GroupActionChatManager` | 最近 `RECENT_ROUNDS` 轮给该行动投过票，或当前参与该 GroupAction |
| owner 管理型链群 | 无 Manager | 链群 owner 配置的 `scopeSource` 决定；可使用成员名单，或成员名单与具体 GroupAction 归属的任一满足 |

代币社区主群的资格只来自持币余额与治理权。链群行动群由一个 `am` 类型 Manager 管理，当前参与和近期投票共同构成发言资格。

## 链群行动资格

`GroupActionChatManager` 构造时精确绑定一个 `GROUP_ACTION_EXECUTOR_ADDRESS`。`activate(tokenAddress, actionId)` 只接受满足以下全部条件的提案：

1. 提案存在且 `actionId != 0`。
2. `Submit.proposalExecutor(tokenAddress, actionId)` 精确等于绑定的 GroupAction Executor。
3. Executor 模式为 `ExecutorMode.Callback`。
4. 该 GroupAction 的 `joinTokenAddress(tokenAddress, actionId)` 非零，证明 Executor 已执行该行动的业务初始化。

创建条件不满足统一回滚 `ActionNotExist(tokenAddress, actionId)`。一个 Manager 可以管理多个行动，每个行动只能激活一个群。Manager 只按构造时绑定的 GroupAction Executor 和该 Executor 已初始化的行动判断资格。

当前参与直接读取该 Executor 在 `currentJoinRound()` 的 `joinInfo(tokenAddress, round, actionId, memberId)`。`groupId`、`ownAmount` 或 `providerAmount` 任一非零即满足。Provider-only 成员也是当前参与成员。加入轮尚未开放时，当前参与分支返回 false，近期投票分支仍独立判断。

`RECENT_ROUNDS` 必须大于零。检查从当前治理 Round 开始向前逐轮读取 `Vote.voteAmountByMemberIdByProposalId`，到达 Round 1 后停止。它是发言资格窗口，不是黑名单权重窗口。

## owner 管理型链群

`GroupMemberScope` 只检查成员名单。`GroupJoinScopeSource` 同时绑定 `GroupMember` 与具体 `GroupActionExecutor`，成员名单命中或 `IGroupActionIndexes.isGroupMember(groupId, memberId)` 命中任一即可。最后一个 GroupAction 归属退出后，归属分支才返回 false。

链群行动群的参与资格直接来自 GroupAction Executor 的 `joinInfo`，并随该 Executor 的实际加入、追加或退出实时变化。GroupService Proposal 的 owner、验证者、合伙人和 Provider 资格只形成奖励领取权，不形成群聊参与权。

## 黑名单

`targetSenderId` 只要求非零，允许对尚未铸造的身份预先设置人工黑名单。人工名单与 operator 状态不随链群 NFT 转移清空。

三个 Manager 都实现 `IBanVoteWeightSource`：

| Manager | 单票权重 | 社区分母 |
| --- | --- | --- |
| `TokenMainManager` | 所属社区当前治理权 | 当前轮社区总治理权 |
| `TokenGovManager` | 所属社区当前治理权 | 当前轮社区总治理权 |
| `GroupActionChatManager` | 成员当前轮实际投给该行动的票数 | 当前轮社区总治理权 |

`GovVotedBanSource` 从链群 NFT 当前持有人解析权重源。支持票须严格大于反对票的 `10` 倍，并达到总治理权的 `0.3%`。投票权重按 `settledWeight` 保存，社区总治理权实时读取。重复投票、撤票、刷新与名单同步遵循既有规则，任何地址可以刷新已有票，但只有 voterId 当前持有人可以改票或撤票。

列表与查询接口见 [`IGroupChatBanList.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/IGroupChatBanList.sol) 与 [`IGovVotedBanSource.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/sources/ban/IGovVotedBanSource.sol)。
