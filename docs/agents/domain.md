# 领域资料与架构决策

术语和跨仓关系从[领域查询](../../CONTEXT.md)定位，现行行为查[所属仓规格](../specification-structure.md)。定义冲突且影响行为或验收时，先核对版本，仍有分歧再列明差异请用户裁决。

## 架构决策

按需查阅决策理由，先看状态与后续修订。

| 主题 | 决策与修订 |
| --- | --- |
| 提案与激励 | [007 提案直接绑定 Executor](../adr/007-direct-proposal-executor.md) · [004 Mint 持有铸造账本](../adr/004-action-reward-ledger-owned-by-mint.md) |
| 发射与空投 | [Launch 创建代币](../adr/2026-09-14-merge-tokenfactory-into-launch.md) · [分发地址索引](../adr/2026-11-12-distributor-token-list-onchain.md) · [Core 空投分发器](../adr/2026-11-12-genesis-distributor-becomes-airdrop-distributor.md) |
| 质押与组 LP | [Stake 和 Hub 分工](../adr/2026-11-13-periphery-hub-single-token-staking.md) · [双边输入和 DEX 费率](../adr/2026-11-14-periphery-hub-dual-sided-and-generic-lp.md)修订了初版单币方案 |
| 群聊 | [005 身份与权限](../adr/005-remove-group-chat-delegation.md) · [006 消息上限](../adr/006-group-chat-limits-as-protocol-constants.md) |

常规功能和修复直接更新所属规格与测试。只有难以逆转、仅看代码难以理解且确有方案取舍的决定，才在 [ADR 目录](../adr/)记录背景、选择、理由与代价。修订时注明取代范围，保留仍有效的决定，将完全失效的旧方案归档。
