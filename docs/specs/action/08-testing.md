# Action 验收

本文件列出当前规格必须覆盖的场景。实现和测试的最终证据由 action 仓库提供。

| 范围 | 场景 |
| --- | --- |
| Proposal Executor | Submit 在 `NoCallback` 接受无代码地址，`Callback` 拒绝无代码地址；Callback Executor 接收创建、推举和投票回调；Mint 拒绝非授权 Executor。 |
| LP | 验证构造参数为 Mint；创建配置长度、交易对、比例和代币地址校验；创建后下一阶段开放加入；首次加入检查 `minGovRatio`，追加不重复检查，全部退出后重新加入重新检查。 |
| LP | 部分撤回、全额撤回和 `exit` 的余额、扣减与退款一致；退出不依赖其他应用合约；首次有效领取才触发提案奖励铸造；无效请求不会提前铸造。 |
| GroupAction | 验证构造参数为 Mint；行动配置、链群激活与配置快照；创建后的下一阶段开放加入；同一行动内成员只归属一个链群。 |
| GroupAction | 自有资产与 Provider 额度可在同一成员上混合；Provider-only 成员计入当前归属；退出一方关系不误删跨社区、跨行动的其他关系；最后一个关系退出后 `isGroupMember` 才为假。 |
| GroupAction | 五条 `joined*` 分页与两份按轮历史符合分页契约；当前参与关系按 `tokenAddress + actionId + groupId + memberId` 维护，无公共强制清理入口。 |
| GroupAction | 每轮唯一当选验证者、批次连续游标、全链群验证完成后冻结分数；验证完成只记录 `generatedActionReward`，不提前铸造。 |
| GroupAction | 首次有效成员领取时铸造整笔提案奖励；有效参与、验证和成员得分任一无效时不会消耗整笔奖励；治理上限销毁与成员级去重正确。 |
| GroupService | 构造只接收 GroupAction Executor，并从其 `MINT_ADDRESS()` 派生 Mint 与其余依赖；不存在 `join`、`exit`、`ServiceJoined`、`ServiceExited` 或成员登记状态。 |
| GroupService | owner、公共验证者、Provider 和合伙人资格完全由来源 GroupAction 的按轮结果与配置形成；没有独立加入动作的成员仍能按真实角色领取。 |
| GroupService | 首次有效角色领取才铸造服务提案奖励；来源分母、角色权重、逐项取整和错误优先级符合规格；合伙人及 Provider 候选分页和批量领取可续跑。 |
| 群聊集成 | GroupActionChatManager 只接受精确绑定的 GroupAction Executor、`Callback` 模式和已初始化的行动；Provider-only 成员和近期投票者可发言；社区主群资格来自持币余额或治理权。 |

## 自动检查

- `forge test` 或仓库提供的完整测试入口。
- ABI 与规格中的构造函数、事件、错误和查询名称对账。
- 活跃规格中对 `ActionTarget`、`ACTION_TARGET_ADDRESS`、`registerJoinState`、`clearJoinState`、`forceClearJoinState`、`mintActionReward`、`ActionRewardMinted` 的残留搜索。
- GroupService 活跃规格中对 `ServiceJoined`、`ServiceExited`、`AlreadyJoined`、`NotJoined` 的残留搜索。
- `git diff --check`。
