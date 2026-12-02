# Manager 与 Executor 绑定

## 三个 Manager

当前只部署三个 Manager：

| Manager | 类型码 | 管理对象 |
| --- | --- | --- |
| `TokenMainManager` | `tm` | 社区主群 |
| `TokenGovManager` | `tg` | 社区治理群 |
| `GroupActionChatManager` | `am` | 具体 GroupAction Executor 下的行动群 |

三个 Manager 各自可管理多个 Chat。每个 `(tokenAddress)` 在同一个 Token Manager 内只能激活一次，每个 `(tokenAddress, actionId)` 在绑定的 GroupAction Manager 内只能激活一次，重复激活回 `AlreadyManaged(groupId)`。

[`IManagerBase.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/managers/IManagerBase.sol) 声明 `VOTE_ADDRESS()`，三个 Manager 都公开实际构造时注入的 Vote 地址。[`IGroupActionChatManager.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/managers/IGroupActionChatManager.sol) 另外声明 `SUBMIT_ADDRESS()`，只有 GroupAction Manager 提供该 getter。`SUBMIT_ADDRESS()` 从 `IVote(VOTE_ADDRESS()).SUBMIT_ADDRESS()` 派生，不从 GroupAction Executor 或提案元数据推断。

## GroupActionChatManager 绑定

构造函数精确为：

```solidity
GroupActionChatManager(
    address groupChatAddress,
    address banSourceAddress,
    address beforePostPluginAddress,
    address afterPostPluginAddress,
    address voteAddress,
    address groupActionExecutorAddress,
    uint256 recentRounds
)
```

`GROUP_ACTION_EXECUTOR_ADDRESS()` 返回构造时固定的 Executor，`RECENT_ROUNDS()` 返回投票资格窗口。部署键为 `GROUP_ACTION_CHAT_MANAGER_ADDRESS`。

激活时校验 `Submit.proposalExecutor(tokenAddress, actionId)` 精确等于该地址、模式为 `Callback`，并以 `joinTokenAddress != 0` 确认 GroupAction Executor 已完成业务初始化。Manager 不为每个行动部署新合约，也不接受其他 Executor 的提案。链群行动群当前参与的正式入口是绑定 Executor 的 `joinInfo(tokenAddress, currentJoinRound(), actionId, memberId)`；GroupService 角色不提供独立群聊参与关系。

## Core 依赖

Manager 从 `GROUP_CHAT_ADDRESS()` 读取 MemberNFT，从传入的 Vote 地址读取 Stake、Launch 和 Phase。GroupAction Manager 再从 Vote 的 `SUBMIT_ADDRESS()` 读取 Submit，并公开 `SUBMIT_ADDRESS()` 供部署与调用方核对。依赖关系直接沿 Vote 与具体 GroupAction Executor 核验：

```text
Vote -> Submit / Stake
Stake -> Launch / Phase
GroupActionChatManager -> GroupActionExecutor -> Mint
```

部署脚本在广播前核对地址有代码、接口关系、`RECENT_ROUNDS > 0` 与名称长度下限。`DeployGroupChat.s.sol` 直接核对三个 Manager 的 `VOTE_ADDRESS()`，并核对 GroupAction Manager 的 `SUBMIT_ADDRESS() == IVote(VOTE_ADDRESS()).SUBMIT_ADDRESS()`。`group-chat/test/DeployGroupChat.t.sol::testT193_managerExposesActualVoteAndSubmitBindings` 和独立只读的 `21_check.sh` 从实际部署地址重复该绑定验证。Manager 构造函数不提供初始化、改绑、升级或恢复入口。

部署预检还以 `LOVE20_TOKEN_ADDRESS` 和 proposal ID `0` 对 `SUBMIT_ADDRESS` 执行 `proposalExecutor(address,uint256)`，要求回滚数据精确等于 `ISubmitErrors.ProposalNotFound(address,uint256)` payload。`21_check.sh` 独立执行同一 probe，直接读取 JSON-RPC `error.data`，不扫描诊断文本。该 probe 用于识别新 Core 入口及其零 ID 行为，不证明生产字节码，也不覆盖所有调用响应。

本仓部署三个 Manager。移除两个行动 Manager 及共享行动 scope 基类属于迁移记录，当前接口、部署配置和运行规则以本节的三个 Manager 为准。

## 激活与付款

1. 校验社区代币已由 Launch 登记。GroupAction Manager 另校验行动属于绑定的 Executor 并已完成初始化。
2. 生成 `type[_payload]_random` 名称，最多尝试 8 个候选名。
3. Manager 按 MemberNFT 报价从 `msg.sender` 收取铸造费。
4. Manager 铸造并持有链群 MemberNFT，以 `memberId` 作为 `groupId`，写入管理映射并激活 GroupChat。
5. 任一步失败整笔回滚。激活付款者不会因此取得 Manager 持有的链群 NFT 管理权。

名称随机后缀为 4 位十六进制；完整 payload 放不下时整段丢弃，使用 `type_<随机串>`。当前最长类型码为 2 字节，部署前要求 `MAX_NAME_LENGTH >= 7`，部署后按每个 Manager 实际 `TYPE_CODE()` 复核。

## 查询

Token Manager 提供 `tokens(offset, limit, reverse)`、`tokenAddressByGroupId` 与 `groupIdByTokenAddress`。GroupAction Manager 提供 `actions(tokenAddress, offset, limit, reverse)`、`actionByGroupId`、`groupIdByActionId`、`groupIdsByActionIds` 与 `actionsByGroupIds`。所有分页查询返回指定窗口与真实总数，越界返回空数组，`limit = 0` 只取总数。

完整 ABI 见 [`IManagerBase.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/managers/IManagerBase.sol)、[`ITokenScopeManagerBase.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/managers/ITokenScopeManagerBase.sol) 与 [`IGroupActionChatManager.sol`](https://github.com/LOVE20BSC/group-chat/blob/main/src/interfaces/managers/IGroupActionChatManager.sol)。
