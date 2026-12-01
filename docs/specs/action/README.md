# Action 规格

Action 实现社群行动 Proposal 类型，包括 LP、GroupAction 和 GroupService。按编号阅读；标为“待确认”的规则尚不能作为实现定案。

| 文档 | 职责 |
| --- | --- |
| [00-components.md](00-components.md) | Executor、依赖和职责边界 |
| [00-executor-interface.md](00-executor-interface.md) | Proposal Executor 回调授权与内置 Executor 公共面 |
| [02-phase-model.md](02-phase-model.md) | 阶段、Round 和服务验证复用 |
| [03-participation.md](03-participation.md) | 参与资产来源、Provider 额度与撤回 |
| [04-lp-executor.md](04-lp-executor.md) | LP 时间权重和激励上限 |
| [05-group-action-executor.md](05-group-action-executor.md) | GroupAction 索引、历史、验证者申请和验证 |
| [06-service-executor.md](06-service-executor.md) | 服务聚合与二次分配 |
| [07-minting.md](07-minting.md) | 铸造链路、事件和错误 |
| [08-testing.md](08-testing.md) | 验收 |

Core 使用 `proposalId`，Executor 使用 `actionId` 业务别名，二者数值相同。Proposal 直接绑定 Executor，不存在 ActionTarget 路由层，也不存在跨行动类型的公共加入或强制退出状态。

[组织约束](../../../CONTEXT.md) · [迁移差异](../CHANGES-action.md)

Action 已实现，ABI 唯一来源是 action 仓库的 [`src/interfaces/`](https://github.com/LOVE20BSC/action/tree/main/src/interfaces)；本仓库不再保留副本。
