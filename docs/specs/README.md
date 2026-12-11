# 迁移差异与历史草稿

Core、Action、Group Chat 与 Compatibility 的当前规格分别由对应代码仓维护。这里仅保存迁移差异、早期草稿和迁移前的过程材料，不作为实现规范。面向社区的协议说明见 [LOVE20BSC 协议文档](https://github.com/LOVE20BSC/docs/blob/main/index.md)。

| 历史资料 | 入口 | 当前规格 |
| --- | --- | --- |
| Core 迁移差异 | [CHANGES-core](CHANGES-core.md) | [core/docs/specs](https://github.com/LOVE20BSC/core/tree/main/docs/specs) |
| Action 迁移差异 | [CHANGES-action](CHANGES-action.md) | [action/docs/specs](https://github.com/LOVE20BSC/action/tree/main/docs/specs) |
| Group Chat 迁移差异 | [CHANGES-group-chat](CHANGES-group-chat.md) | [group-chat/docs/specs](https://github.com/LOVE20BSC/group-chat/tree/main/docs/specs) |
| Compatibility 迁移记录 | [Compatibility 批次归档](../../.scratch/interface-diff/compatibility-batch-transfer.md) | [compatibility/SPEC.md](https://github.com/LOVE20BSC/compatibility/blob/main/SPEC.md) |

## 使用边界

- [概览](overview.md) 仅作为跨仓模块导航；具体规则以模块代码仓的规格为准。
- [CONTEXT](../../CONTEXT.md) 定义共享术语，[组织验收](../acceptance.md) 定义跨仓库门槛。
- [撰写指南](../spec-writing-guide.md) 约束表达，[文档结构](../specification-structure.md) 规定规格归属，[审查指南](../review-guide.md) 规定核查方法。

迁移决策与过程见 [迁移地图](../../.scratch/bsc-protocol-migration/map.md) 及各模块的 `CHANGES-*`。这些材料只说明历史差异，不构成当前开发要求。

可按原提交查看接口及迁移前的规则。 [固定接口快照](../../interfaces/README.md) · [ActionTarget 旧规格](https://github.com/LOVE20BSC/matt-gov/blob/56cb97d804ec45ece4a6311c85efc1da246e0855/docs/specs/action/01-action-target.md) · [专项迁移记录](../../.scratch/interface-diff/README.md#专项迁移记录)

早期草稿保留原条款编号，仅供追溯，不能据此判断当前实现是否采纳。[阶段与轮次](drafts/02-time.md) · [空投铸造](drafts/07-airdrop.md) · [Proposal Target 框架](drafts/proposal-target-framework.md)
