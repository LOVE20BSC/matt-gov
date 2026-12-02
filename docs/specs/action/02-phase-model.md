# 行动阶段与 Round

Action Executor 共享 Core 投票轴，但参与、验证和铸币生命周期由各自定义。LP 与 GroupAction 有加入轴，GroupService 没有独立加入或退出轴。各 Executor 从 `Phase.currentPhase()` 计算所需业务 Round，不把当前 Phase 号直接当作所有阶段的 Round。

## 阶段映射

令 `p = currentPhase()`，下表保留当前 Action 规格的映射：

| Executor | 投票 Round | 加入 Round | 验证 Round | 铸币 Round |
| --- | --- | --- | --- | --- |
| LP（三阶段） | p | p - 1 | 无独立验证阶段 | p - 2 |
| GroupAction（四阶段） | p | p - 1 | p - 2 | p - 3 |
| GroupService | p | 无独立加入轴 | p - 2，复用行动结果 | p - 3 |

计算结果小于 1 时，阶段尚未开始，查询和操作回滚 `RoundNotStarted(1, 0)`（`requiredRound` 为 1，`currentRound` 为推导出的 0），不得返回 0。结果有效只表示阶段已开始，实际参与或铸币条件仍由 Executor 校验。获得票的 LP 或 GroupAction Proposal 在全局 Phase 增加一后开放加入；此时加入 Round 为当前全局 Phase 减一。GroupService 没有加入写入口。

投票、加入、铸币 Round 见 [`IActionExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IActionExecutor.sol)。GroupAction 和 GroupService 额外提供 `currentVerifyRound()`；LP 不提供虚构的验证接口。只有 LP 与 GroupAction 的加入类写操作写当前加入 Round。GroupService 的 `currentJoinRound()` 与 `joinedAmount*` 不形成服务成员、服务加入或服务退出状态；其中 `joinedAmount*` 是 `IGroupServiceExecutor` 直接声明的兼容读取，金额为来源社区激活质押。验证只接受当前验证 Round，历史铸造允许 `1 <= round <= currentMintRound()`。

**按加入轮读取历史**：令 `joinRound = ActionRoundAxis.joinRound(PHASE_ADDRESS)`。下列查询在 `round > joinRound` 时统一回滚 `RoundNotStarted(round, joinRound)`，两个载荷分别为请求轮次和当前加入轮；即使没有行动或成员记录，也先检查轮次。`phase` 为 0/1 时，任何正轮次都尚未开始。`round = 0` 沿用历史原语的起点查询语义；已开始但没有记录时，金额与加入标记仍为 `0` / `false`，成员等名单为空，验证资料按模板返回空字符串值；分页 `offset` 越界仍返回空列表与真实总数。

| 范围 | 受此边界约束的查询 |
| --- | --- |
| `joinedAmount*` 查询（LP/GroupAction 参与量，GroupService 来源激活质押） | `joinedAmountByActionId`、`joinedAmountByMemberId` |
| GroupAction 参与历史 | `joinInfo`、`joinedAmountByGroupId`、`groupIdsByRound`、`memberIdsByGroupId`、`providerAmountsByMemberId`、`verificationInfosByRound` |
| GroupAction 激活质押历史 | `totalActivationStakeByRound`、`activationStakeByGroupIdByRound`（快照键为激活/停用时的 `phase - 1`） |

实现分层：`GroupActionRoundAxis`（join/verify/mint）与 `LpRoundAxis`（join/mint）只做 `phase → round` 纯换算，入参是 Phase 地址、不 import 错误接口。未开始守卫由消费方承担：Executor 基座的 `currentVoteRound`/`currentJoinRound`/`currentMintRound` 是 ABI 查询入口；业务模块内部用到时，`GroupActionManager.currentJoinRound` 与 `GroupActionVerify.currentVerifyRound` 是共享实现，其他模块以 `internal` 内联复用。两条路径回滚同一载荷 `RoundNotStarted(1, 0)`。

**轴库分层**：加入轮（`phase < 2 ? 0 : phase − 1`）由内置 Executor 共用的 `ActionRoundAxis` 定义。`GroupActionRoundAxis` 与 `LpRoundAxis` 的加入查询委托它。类型轴只保留各自类型专属的偏移：`GroupActionRoundAxis` 的 `verifyRound`（`phase − 2`）与 `mintRound`（`phase − 3`）、`LpRoundAxis` 的 `mintRound`（`phase − 2`）。这些偏移按业务类型不同，不合并。

冷启动示例：

| 当前 Phase | 已开始的最早业务 |
| --- | --- |
| 1 | 治理轮 1 / LP 行动轮 1 / 链群行动轮 1 / 链群服务轮 1 投票 |
| 2 | LP 行动轮 1、链群行动轮 1 加入；治理轮 2 投票。GroupService 仍没有加入写入口 |
| 3 | LP 行动轮 1 铸币及链群行动轮 1、链群服务轮 1 验证；LP 行动轮 2、链群行动轮 2 加入 |
| 4 | 链群行动轮 1、链群服务轮 1 与 LP 行动轮 2 铸币；其他轮次继续流水运行 |

例：Phase 5 时，LP 行动轮与链群行动轮的加入轮为 4；LP 行动轮铸币轮为 3，链群行动轮、链群服务轮铸币轮为 2。GroupService 没有独立的服务加入轮。

## 服务验证复用

服务 Proposal 面向整个 `actionTokenAddress` 社区的 GroupAction。来源行动在 Phase `N + 2` 完成 Round N 验证时累计社区总激励和验证者权重。Phase `N + 3` 开放同轮的服务结算，直接使用这两个累计值。Owner 权重只计算 Round N 产出行动中的链群切片。源行动完成验证即可计入，无需先铸造其成员激励。公式见 [服务 Executor](06-service-executor.md)。

链群生命周期是唯一的旁路家族：`activateGroup` / `deactivateGroup` / `setGroupConfig` 及其描述快照直接用**投票轮**（`IPhase.currentPhase()`）记录，不落在上表的加入/验证/铸币轴上——它们只借用投票轮做「同一轮不可停用」的相等判定与快照键，激活只要求行动已创建，不要求加入已开放。

实现与组织上下文一致：LP 为三阶段，GroupAction 和 GroupService 为四阶段。

## 轴库与哨兵

- 加入轮由 `ActionRoundAxis.joinRound` 唯一定义（`phase < 2` 时为 `0`）；`ExecutorBase._joinRound()` 是内置 Executor 的单一实现点，GroupAction 的加入模块读取同一函数。铸币轮由各类型轴派生（GroupAction `phase < 4`、GroupService `phase < 4`、LP `phase < 3` 时为 `0`）。`0` 是「阶段未开始」的唯一哨兵，真实轮次从 `1` 起。
- 哨兵有两种消费方式：守卫式（调用方先判 `== 0` 并报 `RoundNotStarted(1, 0)`）与透传式（原样返回 0 交给下游比较）。铸币面已统一为守卫式；加入面仍为透传式，但 `round == 0` 在加入入口不可达。
- 同一 `round` 在各 Executor 的可结算时点相差一个 Phase（LP 三阶段、GroupAction/GroupService 四阶段），链下必须按 Executor 分窗口取数，不能按统一 `mintRound` 聚合。
- LP 与 GroupAction 的加入入口直接读取本 Executor 的创建记录，并在当前投票轮不大于创建轮时回滚 `JoinNotOpen`。GroupService 没有加入入口，只保留 `IGroupServiceExecutor` 直接声明的兼容读取。

## 错误卷补记（2026-11，X-09）

- `E-LRA-01`：三条轴函数签名为裸 `uint256`，「未开始」只能靠 `0` 约定表达，类型上不可区分；所有消费方必须显式判 `== 0`，新增调用点漏判会静默得到 0。`LpRoundAxis.mintRound`（LP 无加入轴）同受该约束，类型上同样不可区分。
- `E-GAA-01`：`joinRound` 的守卫有两条入口（库 `GroupActionManager.currentJoinRound` 与 `ExecutorBase._joinRound`），两处都读同一 `ActionRoundAxis`，载荷一致 `(1, 0)`，不存在分叉。
