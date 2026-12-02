# Action 组件与依赖

## 组件

| 组件 | 职责 |
| --- | --- |
| LP Executor | Proposal Executor、LP 参与状态、时间权重和成员奖励分配 |
| GroupAction Executor | Proposal Executor、链群归属、参与历史、验证者申请与验证 |
| GroupService Executor | Proposal Executor，聚合来源社区锁定质押与 GroupAction 成果，并分配服务角色奖励 |

## Core 依赖

| 依赖 | 用途 |
| --- | --- |
| MemberNFT | 身份与当前控制者 |
| Stake | 质押与治理权查询 |
| Submit | Proposal 创建、推举及回调 |
| Vote | 轮次投票与回调 |
| Mint | Proposal 激励铸造 |
| Phase | 当前阶段和业务轮次映射 |

`GroupActionStorage` / `GroupServiceStorage` 是纯声明的布局库：只定义 `Layout`、常量与槽位切分，不承载业务逻辑、不参与链接部署；边界与例外见 [GroupAction Executor 的部署体积与拆分](05-group-action-executor.md#部署体积与拆分)。

Core 在提案创建时保存 Executor 地址与模式。`Callback` 时，Core 直接调用该 Executor 的创建、推举和投票回调；`NoCallback` 只把该地址作为提案奖励的铸造授权地址。验证者申请、链群、LP、托管和服务分配由各 Executor 自己处理。主体与术语见 [组织上下文](../../../CONTEXT.md)。

LP 与 GroupAction 分别维护自己的参与写入、退出规则和业务索引。三个内置 Executor 共享 `IActionParticipationView` 的三项只读查询，GroupService 的金额查询汇总来源社区锁定质押，不创建服务成员。协议不要求所有 Executor 具有统一成员表、统一 `join` 或统一退出，也不提供跨 Executor 的行动目录和公共清理入口。当前三个内置 Executor 复用 `ExecutorBase`，这是同一开发者的实现选择，不是接入要求。

## 内置 Executor 构造

| Executor | 构造参数 | 业务依赖 |
| --- | --- | --- |
| `LpExecutor` | `mintAddress` | 从 Mint 派生 Submit、Vote、Stake、MemberNFT、Phase 和 Pair Factory |
| `GroupActionExecutor` | `mintAddress` | 从 Mint 派生 Submit、Vote、Stake、MemberNFT 与 Phase |
| `GroupServiceExecutor` | `groupActionExecutorAddress` | 从 GroupAction Executor 的 `MINT_ADDRESS()` 派生 Mint 及其余依赖 |
