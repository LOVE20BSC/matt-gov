# ADR-007: Proposal 直接绑定 Executor

已接受 (2026-12-01)。取代 ADR-003 的统一 ActionTarget 接入层，沿用 [ADR-004 的 Mint 账本归属](004-action-reward-ledger-owned-by-mint.md)。

## 为什么移除统一路由

ActionTarget 曾统一登记参与、强制清理和转发激励。它要求每个应用采用同一套加入、退出和结算流程，还会把应用错误带入公共状态。链群服务可直接根据行动贡献分配激励，独立的加入流程对它没有意义。[行动模型](https://github.com/LOVE20BSC/action/blob/main/docs/specs/00-action-model.md)

## 决策与代价

- 创建提案时直接指定 Executor，授权它调用 Mint 并指定收款人。普通账户和合约均可用 `NoCallback`，需要同步处理提案操作的合约可用 `Callback`。回调成功只证明调用完成，业务结果由应用定义。[Core 回调](https://github.com/LOVE20BSC/core/blob/main/docs/specs/01-common-rules.md#executor-与同步回调) · [提案激励](https://github.com/LOVE20BSC/core/blob/main/docs/specs/07-mint.md#提案激励)
- 各执行器独立管理参与、退出、验证和分配。应用可以复用同一基类，也可以自定义生命周期。代价是失去公共成员索引、强制退出兜底和统一的应用激励事件。[执行器接入](https://github.com/LOVE20BSC/action/blob/main/docs/developing-an-action.md)
- 前端自行发现并支持能解释的执行器，索引器按具体应用解码。行动群聊也需从对应提案解析执行器，再按群类型判断资格。[共治群聊](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/04-autonomous-chat-managers.md)
