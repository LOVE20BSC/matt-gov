# 跨仓领域查询

[正式术语表](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md) · [Core 协议模型](https://github.com/LOVE20BSC/core/blob/main/docs/specs/00-protocol-model.md) · [行动模型](https://github.com/LOVE20BSC/action/blob/main/docs/specs/00-action-model.md) · [群聊模型](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/00-chat-model.md)

- 页面上的 `Phase` 对应哪一轮投票、参与、验证或铸造？查 [Core 治理轮](https://github.com/LOVE20BSC/core/blob/main/docs/specs/03-phase.md#core-治理轮)和[行动各环节的轮次](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md#轮次与历史状态)。
- 提案和成员分别结算了多少？按社区地址、轮次、提案编号查 [Mint 提案结算](https://github.com/LOVE20BSC/core/blob/main/docs/specs/07-mint.md#提案结算查询)，再加 `memberId` 查[执行器成员结算](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md#提案与成员分别结算)。
- 成员能否在行动群聊发言？先查[对应群聊的资格](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/04-autonomous-chat-managers.md#行动资格)，区分[上游关系](https://github.com/LOVE20BSC/action/blob/main/docs/specs/04-group-member-relation.md)与[链群参与和指定行动参与](https://github.com/LOVE20BSC/action/blob/main/docs/specs/07-group-join.md#参与名单查询)。
- 链群服务从哪个社区取贡献、用哪个社区的代币支付？查[行动社区与提案社区](https://github.com/LOVE20BSC/action/blob/main/docs/specs/06-group-service-executor.md#创建与社区)。
