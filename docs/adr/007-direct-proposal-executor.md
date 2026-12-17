# ADR-007: Proposal 直接绑定 Executor

## 状态

已接受 (2026-12-01)

取代 [ADR-003](003-action-target-interface-simplification.md) 中保留统一 ActionTarget 接入层的决策。本文保留 [ADR-004](004-action-reward-ledger-owned-by-mint.md) 的核心原则：行动级或提案级的铸造金额与去重状态仍由 Mint 唯一持有。

## 背景

ActionTarget 曾作为社群行动提案的统一 Proposal Target。它把 Proposal 路由到 Executor，保存跨行动类型的当前加入状态，提供强制清理，并把整笔行动奖励路由给 Executor。这一层适合由少数开发者统一维护的应用，但去中心化协议不能要求社区中每个 Executor 都实现同一接入接口，也不能假设所有应用都接受相同的参与、退出和结算生命周期。

如果继续保留 ActionTarget，每个新应用都必须服从 ActionTarget 的握手、回调和全局加入状态。前端还可能把这层索引误解为所有应用的统一目录。对于一个允许大量不同提案类型的协议，这会限制应用的自主性，并把应用业务错误扩散到公共路由状态。

## 决策

Proposal 创建时直接指定 Proposal Executor。Core 使用 `IProposalExecutor` 和 `ExecutorMode` 替代 `IProposalTarget` 与 `TargetMode`。

- `NoCallback` Executor 只作为提案奖励铸造的授权地址。它可以是 EOA，也可以是合约。用户指定的地址不要求在链上有代码，也不要求它与提案主题存在额外的链上证明关系。
- `Callback` Executor 必须是合约，并处理 `onProposalCreated`、`onProposalSubmitted` 和 `onProposalVoted`。Core 只保证这些回调在对应 Core 操作中执行，不保证提案业务已经达到应用定义的成功状态。
- Mint 校验 `msg.sender == proposalExecutor`。授权 Executor 可以指定非零的最终接收地址；内置 Action Executor 通常把自身作为接收地址，再按成员或角色业务分配。

删除 ActionTarget、行动级公共 join 状态、`forceClearJoinState`、ActionTarget 注册表、行动奖励路由和相关的统一 join/exit 接口。LP、GroupAction 与 GroupService 各自的参与、退出、验证、结算和领取规则由 Action Executor 自己维护。现有三个 Executor 可以复用同一个开发者维护的基础合约，这种复用不是其他 Executor 的接入要求。

GroupService 不再维护服务加入或退出状态。链群 owner、验证者、Provider 和合伙人的资格与权重，从链群行动的按轮参与和验证结果推导。这项决策也移除了当时的通用行动范围 Group Chat Manager。当前实现分别部署行动主群（`GroupActionMainManager`，`am`）与行动治理群（`GroupActionGovManager`，`ag`），以及社区主群、治理群各自的 Manager；两个行动 Manager 在激活 action 时按该提案的 `proposalExecutor` 解析并记录 executor。`am` 接受近期投票者或当前参与者，`ag` 只接受近期投票者，详见[自治群聊规格](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/04-autonomous-chat-managers.md)。

前端的应用发现方式随去中心化程度变化。协议不提供一份经 ActionTarget 统一认证的全部 Executor 列表，也不保证所有 Executor 能由同一前端解释。前端可以只支持自己认识的 Executor，并由相应应用呈现自己的参与和领取界面。

## 后果

社区开发者可以直接设计提案执行和奖励分配，不需要先满足一个公共 ActionTarget 接口。一个应用失败或停止维护时，不会阻塞其他应用管理自己的状态。

代价是公共索引不再提供统一行动成员状态、统一退出兜底或统一行动奖励事件。用户和索引器必须认识具体 Executor 的接口。不同 Executor 的参与阶段和成员资格可以不同，不能仅凭 Proposal 字段推断一套通用成功状态。

Core 保存的仍是投票门槛与奖励结算事实。Callback 返回成功只表示执行成功，业务是否完成由 Executor 自己定义并公开。

## 相关文档

- [领域上下文](../../CONTEXT.md)
- [Core Submit](https://github.com/LOVE20BSC/core/blob/main/docs/specs/05-submit.md)
- [Core Vote](https://github.com/LOVE20BSC/core/blob/main/docs/specs/06-vote.md)
- [Core Mint](https://github.com/LOVE20BSC/core/blob/main/docs/specs/07-mint.md)
- [Action 执行器共同规则](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)
- [ADR-003](003-action-target-interface-simplification.md)
- [ADR-004](004-action-reward-ledger-owned-by-mint.md)
