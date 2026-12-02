# Group Chat 验收

本表列出当前实现必须覆盖的场景。运行证据由 group-chat 仓库提供。

| 范围 | 场景 | 预期 |
| --- | --- | --- |
| 身份 | 一 MemberNFT 一 Chat、转移 | owner 实时变化，历史消息和黑名单快照不回写 |
| 删除项 | 默认身份、地址主体、群内委托 | 对应 ABI、状态、索引、事件与错误均不存在 |
| 发言 | 鉴权、激活、scope、ban、插件 | 鉴权失败先回所有权错误；scope/ban 拒绝或失败可定位 source；before 失败回滚，after 失败保留消息 |
| 查询 | Round、sender、mention、分页 | 越界返回空页和真实总数，`limit = 0` 只取总数，reverse 按当前存储顺序 |
| 社区主群 | 余额与治理权 | 余额 `0` 不满足，`1` 个最小单位满足；正治理权也满足；不要求参与任何 Action |
| 治理群 | 治理权 | 当前治理权大于零才满足 |
| 链群行动群 | 精确 Executor 绑定 | 只接受 `proposalExecutor == GROUP_ACTION_EXECUTOR_ADDRESS` 且模式为 `Callback`、`joinTokenAddress != 0` 的行动；无效、非行动、错 Executor、错模式或未初始化行动统一回 `ActionNotExist`。`TypedManagers.t.sol::testT112_groupActionChatManagerStoresParamsAndUsesRecentVotes`、`testT113B_groupActionManagersRejectZeroActionId` 与 `testT113C_groupActionManagerRejectsPlainProposal` 覆盖这些分支 |
| 链群行动群 | 当前参与 | `joinInfo` 的 `groupId`、`ownAmount` 或 `providerAmount` 任一非零即可发言；Provider-only 成员通过。`TypedManagers.t.sol::testT113E_groupActionChatAllowsProviderOnlyParticipation` 使用 `ownAmount = 0`、`providerAmount > 0` 断言成功，并在清空参与后断言失败；加入轮未开放时不能凭当前参与通过 |
| 链群行动群 | 近期投票 | 从当前 Round 向前查 `RECENT_ROUNDS` 轮，Round 1 停止；近期票和当前参与任一满足即可；`RECENT_ROUNDS > 0` 由部署检查保证 |
| owner 管理型链群 | 成员名单与 GroupAction 归属 | 仅名单型只查成员；组合源在名单命中或具体 Executor 的当前归属命中时通过；最后一个 GroupAction 关系退出后才失去归属分支 |
| 当前参与 | GroupAction 的 `joinInfo` | 链群行动群直接按绑定 Executor 当前轮的 `joinInfo` 判定；加入、追加和退出会实时改变发言资格，GroupService 角色不会创建 Action 群参与关系 |
| 黑名单 | 管理者与治理票 | 人工名单和治理票独立；支持票严格超过反对票 `10` 倍且达到总治理权 `0.3%`；settledWeight、改票、撤票、刷新和 stale 状态按现有规则运行 |
| 黑名单权重 | 两类权重源 | 社区 Manager 使用成员当前治理权；GroupAction Manager 使用成员当前轮实际投给该行动的票数；三个 Manager 的分母都是当前轮社区总治理权 |
| Manager | 激活、付款、NFT 持有 | 调用者支付，Manager 持有；失败整笔回滚；付款者不能取得管理权。重复激活同一 token/action 回 `AlreadyManaged(existingGroupId)`，由 `testT110_tokenMainManagerStoresTokenAndCombinesEligibility` 与 `testT112_groupActionChatManagerStoresParamsAndUsesRecentVotes` 的末段断言 |
| Manager | 分页与映射 | Token/action 分页返回窗口和真实总数；groupId、token、action 三向映射一致；一个 Manager 可管理多个 Chat |
| Manager | 名称 | `tm` / `tg` / `am` 名称符合规则，8 次重名重试后回 `ManagerGroupNameUnavailable` |
| 部署 | Vote、Submit 与 Executor 依赖 | 三个 Manager 都公开实际 `VOTE_ADDRESS()`；GroupAction Manager 另公开从 Vote 派生的 `SUBMIT_ADDRESS()`，并精确核对 GroupAction Executor。`TypedManagers.t.sol` 直接断言三个 Vote getter 与 Action Manager Submit getter，`DeployGroupChat.t.sol::testT193_managerExposesActualVoteAndSubmitBindings`、`DeployGroupChat.s.sol` 与 `21_check.sh` 直接验证部署地址；`GROUP_ACTION_CHAT_MANAGER_ADDRESS` 与 `RECENT_ROUNDS` 部署后回读一致 |
| 部署 | Core Submit probe | `DeployGroupChat.t.sol::testT194` 至 `testT196` 覆盖 typed、legacy-return 与 missing-method。`deploy_scripts_test.py` 使用本地 JSON-RPC mock body，直接读取 `error.data`，覆盖非空 68 字节 payload 精确通过，以及诊断文本命中、data 错误、空、缺失和调用成功拒绝；失败输出不得回显 RPC URL |
| 部署 | 合约数量与配置 | 部署 `TokenMainManager`、`TokenGovManager` 与 `GroupActionChatManager`；名称长度、内容上限、提及上限、依赖代码与地址关系由部署脚本检查 |

运行 `forge test`，并执行部署脚本测试、地址回读、ABI 差异检查与 `git diff --check`。活跃规格残留扫描应只允许历史 ADR、变更记录和明确的删除说明命中旧名称。
