# ADR-004: 行动级铸造账本归 Mint 所有

已接受 (2026-10-16，2026-10-17 修订)。[ADR-007](007-direct-proposal-executor.md) 取代了 ActionTarget 路由，保留本决策的账本归属。

行动与提案共用编号。原先 ActionTarget 和 Mint 对同一笔激励各自记录金额和铸造标记，结算要写两次并中转代币。改由 Mint 按社区、轮次和提案统一鉴权、去重并铸给指定接收人。应用内的成员和角色分配由执行器记账。[提案与成员分别结算](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md#提案与成员分别结算)

## 为什么取消预留需要业务判断

LP 有效参与、链群验证和服务贡献分别决定成员能否分配。公共路由无法区分成员延后铸造和无人符合铸造条件这两种情况。为避免误销毁，最初接受了预留可能长期占用的代价。

后续将能否释放预留的判断分给掌握证据的一方。Core 按得票和结算状态确定取消权限，内置执行器按各自的冻结记录判断能否分配。[Mint 取消规则](https://github.com/LOVE20BSC/core/blob/main/docs/specs/07-mint.md#取消未使用预留) · [执行器取消规则](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md#取消无法分配的提案激励)
