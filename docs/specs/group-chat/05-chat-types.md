# Chat 类型与资格

保留旧四类 typed Manager 和 owner 管理型群聊；身份查询改用 memberId，不改变原资格组合和黑名单算法。

| 类型 | 资格 | 单个黑名单投票者权重 |
| --- | --- | --- |
| 代币社区 | 余额 > 0（任一最小单位），或治理权 > 0，或当前参与该社区行动 | 投票者在该社区的当前治理权 |
| 代币治理 | 在该社区的当前治理权 > 0 | 投票者在该社区的当前治理权 |
| 代币行动 | 最近 RECENT_ROUNDS 轮给该行动投票，或当前参与该行动 | 投票者在当前治理轮实际投给该提案的累计票数 |
| 代币行动治理 | 最近 RECENT_ROUNDS 轮给该行动投票 | 投票者在当前治理轮实际投给该提案的累计票数 |
| 链群 | 成员名单命中，或当前归属该链群的 GroupAction | 人工黑名单，无治理加权 |

## 资格数据

- 持币判断为 `token.balanceOf(MemberNFT.ownerOf(senderId)) > 0`，任一最小单位即满足；身份解析改为 memberId，“删除地址主体”不删除 ERC20 余额读取。资格均按查询时刻的实时状态判断，不使用快照。
- 成员治理权用 `Stake.govPower` 查询。成员投给提案的票数用 `Vote.voteAmountByMemberIdByProposalId` 查询。两者都使用 `memberId`，行动参与状态从 ActionTarget 读取。
- `RECENT_ROUNDS > 0`；当前部署值 3。检查当前治理 Round 并逐轮向前，遇 BSC 最小有效 Round 1 停止；有一轮给该行动投票即满足资格。它是发言资格窗口，不是黑名单权重窗口。
- GroupMemberScope 只查名单；组合资格源先查名单，再查 `IGroupActionIndexes.isGroupMember(groupId, senderId)`。标准 GroupAction Executor 覆盖其所有社区和行动。
- 行动参与分支只取 `limit = 1` 的第一页并以 `total` 判断「存在参与」，不枚举全部参与记录；`RECENT_ROUNDS = 0` 时 `ag` 的近期投票资格恒 false，`am` 的参与分支不受影响。

## 黑名单

`targetSenderId` 只要求非零，不要求 MemberNFT 存在（允许预黑名单）；`0` 回 `ZeroTargetSenderId()`。批量入口按入参顺序返回第一个零值；`ZeroTargetSenderId()` 无载荷，定位靠调用方按入参顺序回放。人工黑名单的 operator state 记录最后一次实际变更的操作者，重复封禁同一目标不改写，不表示「最后请求者」；名单与 operator state 不随链群 NFT 转移清空，转移后旧 operator 仅作历史字段。批量封禁/解封的顺序为「鉴权 → 链群存在性 → 逐元素零值 → 逐元素重复 → 写入」，首个失败元素决定错误；空批次为 no-op，不写状态、不发事件。

`voteWeight(groupId, voterId)` 使用上表的成员权重。四类 Manager 的 `totalVoteWeight(groupId)` 都使用 `Stake.totalGovPower`，取所属社区当前轮的总治理权作为封禁门槛的分母。

权重源不是独立配置项，而是链群 NFT 的当前持有者：`GovVotedBanSource` 以 `MemberNFT.ownerOf(groupId)` 解析权重合约，再调用其 `voteWeight` / `totalVoteWeight`。四类 Manager 在托管链群 NFT 的同时实现 `IBanVoteWeightSource`，因此只有 Manager 托管的 Chat 具备治理加权封禁。链群不存在回 `GroupNotExist(groupId)`；链群存在但持有者是 EOA，或未实现该接口的合约钱包时，写票回 `BanVoteWeightSourceUnavailable(groupId, source)`（`source` 为解析出的失败权重源地址），只能用人工黑名单；该错误同时覆盖「无代码」与「权重调用失败」两类，属同一「权重源不可用」语义，登记为已知边界，不拆 ABI。`setBanSource` 只校验地址有代码，误配不会在配置期报错。

GovVotedBanSource 的接口见 [`IGovVotedBanSource.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/sources/ban/IGovVotedBanSource.sol)，其 voter 和 target 均使用 `memberId`。

支持/反对按 `groupId + targetSenderId + voterId` 保存。保留 GovVotedBanSource 的增量结算：改票先移除旧 settledWeight，再加入新权重；撤票移除旧权重；任何地址可刷新已存在的 voterId 票，权重归零时清除该票。写入/撤票需校验该 voterId 当前 owner；刷新不能改变支持/反对立场。撤票与刷新归零（删除该票）发 `SenderBanVoteCleared`，携带原立场 `prevSupportBan` 与原权重 `prevSettledWeight`；其余结算发 `SenderBanVoteCast`，其 `settledWeight` 恒非零。

```text
totalVoteWeight > 0
supportWeight > opposeWeight * 10
supportWeight * 1e18 >= totalVoteWeight * 3e15
```

同时满足才进入黑名单，保留严格比较、0.3% 门槛及无变化/无投票记录的处理：重复投票（方向与权重都未变）回 `VoteUnchanged(groupId, targetSenderId, voterId)`，不做名单同步（source 不可用时先回 `BanVoteWeightSourceUnavailable`）。方向相同但权重已变的重复投票按实时权重重新结算并发 `SenderBanVoteCast`；「不结算权重漂移」指的是权重未变的情形。该 target 上任何投票/撤票/刷新都会按实时分母重算名单；无需重新投票即可刷新本票权重的入口是 `refreshVoteByTargetSenderId`。撤票或刷新找不到记录回 `VoteNotFound(groupId, targetSenderId, voterId)`；若 source 不可用，先回 `BanVoteWeightSourceUnavailable`，记录存在性检查在其后。投票权重为 0 回 `ZeroVoteWeight(groupId, voterId)`。`minSupportToOpposeMultiplier > 0` 与 `banThresholdRatio <= 1e18`（0 合法）是部署期静态不变量，由部署脚本在广播前校验（dev-standards §5.7）。投票/撤票/刷新后同步目标名单；`isBanned` 读取已结算名单，不全量扫描重算。

不设版本字段：每次已结算变更都由 `SenderBanVoteCast` / `SenderBanVoteCleared` / `GovSenderBanChanged` 携带完整事实，链下缓存按事件失效即可。

`supportWeight` / `opposeWeight` / `isBanned` 都是**已结算**值，分母 `totalVoteWeight` 是**实时**值；跨轮或 Stake 变化不会自动刷新其他人的票，名单因此可能双向过期（该进未进、该出未出）。`refreshVoteByTargetSenderId` 无鉴权、幂等、结果与调用者无关，任何地址都可提前结算。该刷新在权重不变时先按实时 `totalVoteWeight` 同步名单再返回；若分母变化导致名单翻转，日志中只有 `GovSenderBanChanged`、没有任何投票事件，消费方不得假设派生事件必有前置投票事件。`GovSenderBanChanged` 携带该次判定的完整快照（`totalVoteWeight`、`supportWeight`、`opposeWeight`），可直接复核阈值；投票事件不带分母。

投票身份按 voterId 该 MemberNFT 的**当前**持有人校验，不保存 owner 快照，与 admin 的双快照模型不同：NFT 转移后旧票仍按原 `settledWeight` 计数，新持有人可改票、撤票或刷新，旧持有人不再能操作该票。

查询视图对 source 无代码的处理：单条与批量口径一致——`voteStatusBySenderId`、`voteWeightsBySenderIdsByVoterId`、`votedSenderIds`、`votersBySenderId`、`voteStatusBySenderIds`、`isBanned`、`isSenderIdBannedBatch` 都不检查 source，直接读已结算名单与权重。source 不可用时读到的仍是已结算事实（可能已陈旧），与发帖拦截所依据的 `isBanned` 一致；写入路径仍先回 `BanVoteWeightSourceUnavailable`。

## forceClearJoinState 与资格

采用组合资格源的链群，满足以下任一条件即可通过成员资格检查：在该链群的成员名单中，或仍在该链群下参加至少一个 GroupAction。仅名单型资格源只看成员名单。

- ActionTarget.forceClearJoinState 不修改 GroupAction 的链群归属与 Executor 仓位，所以不会取消上述链群资格；但会取消代币社区/行动 Chat 中由该行动加入状态提供的资格。参与分支实现上只查 `isJoined`，`forceClearJoinState` 后返回 false 即不再满足。持币、治理权、近期投票等其他条件仍独立判断。
- GroupAction 实际退出（包括 Provider 额度撤回至总参与量为零）后，若成员已不在该链群下参加任何行动，便不再满足行动归属条件；名单仍有效时，仍能通过成员资格检查。

例：成员同时在链群成员名单中、也在该链群下参加一个行动。退出该行动后，因为仍在名单中，成员资格仍成立。实际发言还须通过发言开关、黑名单等检查。

## 成员与管理员

成员/管理员和人工黑名单的旧批量增删、枚举、事件、owner 快照及幂等行为不变，只删除地址目标和默认身份查找。`MAX_ADMIN_IDS` 按已登记集合计数，失效（快照不再匹配）的条目仍占名额，需显式撤销后才能新增管理员；重复添加且快照变化会刷新快照并发出 `listed = true, prevListed = true`。`removeAdmins` / `removeMemberIds` 要求对应 NFT 当前存在，当前无 burn，未来引入 burn 后这两条删除入口会拒绝已销毁 ID。批量入参长度不设协议上限，去重为 O(n²)，整批失败整体回滚，gas 由调用者自担；空批次为 no-op。`addMemberIds` / `addAdmins` 的顺序为「鉴权 → 链群存在性 → 逐元素 NFT 存在性 → 逐元素重复 → `addAdmins` 上限 → 写入」，首个失败元素决定错误；`remove*` 不校验上限。成员名单以 `groupId + memberId` 为键，不随链群 NFT 或成员 NFT 转移清空或改写。权限见 [生命周期](01-lifecycle.md#权限范围)。

成员、管理员和人工黑名单接口见 [`IGroupAdmin.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/IGroupAdmin.sol)、[`IGroupMember.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/IGroupMember.sol) 与 [`IGroupChatBanList.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/IGroupChatBanList.sol)。写操作显式传入操作者 `operatorId`。

核对来源：旧 `LOVE20TKM/group-chat/src/managers/TokenMainManager.sol`、`LOVE20TKM/group-chat/src/managers/BaseTokenActionScopeManager.sol`、`LOVE20TKM/group-chat/src/managers/BaseTokenScopeManager.sol`、`LOVE20TKM/group-chat/src/sources/ban/GovVotedBanSource.sol`、`LOVE20TKM/group-chat/src/sources/scope/GroupJoinScopeSource.sol`，提交见 [入口](README.md#已核对来源)。
