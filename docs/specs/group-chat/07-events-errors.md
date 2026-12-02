# Group Chat 事件、错误与安全

## Manager 事件

| 事件 | 内容 |
| --- | --- |
| `TokenGroupActivated(tokenAddress, groupId, operator)` | Token Manager 创建并激活社区群；`tokenAddress`、`groupId`、`operator` indexed |
| `GroupActionChatActivated(tokenAddress, actionId, groupId, operator)` | GroupAction Manager 创建并激活行动群；前三项 indexed，`operator` 在 payload |

行动群只在该 GroupAction Executor 已完成行动初始化后创建。旧的两个行动 Manager 事件与 type code `ag` 已删除。

## 配置与消息事件

- `GroupChatActivated` 记录首次激活的五个配置字段：`postingAllowed`、`scopeSource`、`banSource`、`beforePostPlugin`、`afterPostPlugin`。
- `PostingAllowedChanged`、`ScopeSourceChanged`、`BanSourceChanged`、`BeforePostPluginChanged`、`AfterPostPluginChanged` 记录配置变更和新旧值。
- `MessagePosted` 记录 `groupId`、`messageId`、`senderId`、调用地址、Round、正文、引用和 mention-all 标志。
- `SenderMentioned` 每条提及一条，紧跟对应 `MessagePosted` 并按入参顺序发出。
- `AfterPostPluginFailed` 在 after 插件失败时记录错误哈希、长度与前四字节 selector，不回滚已经生效的消息。

## 成员与黑名单事件

- `AdminChanged`、`MemberStatusChanged` 记录成员与管理员变化。
- `AdminSenderBanChanged` 记录人工黑名单。
- `SenderBanVoteCast` 与 `SenderBanVoteCleared` 记录治理加权封禁票及其撤销。
- `GovSenderBanChanged` 记录阈值结算后的治理黑名单成员变化，并携带当次总权重、支持权重和反对权重。

人工名单与治理名单是两套集合，不合并。每次已结算的权重变化都有完整后置总量，链下按目标与 voterId 折叠。

## 错误

| 模块 | 错误 |
| --- | --- |
| GroupChat | `SourceNotContract`、`PluginNotContract`、`GroupNotExist`、`ChatAlreadyActivated`、`ChatNotActivated`、`PostingNotAllowed`、`RoundNotStarted`、`NotGroupOwner`、`NotGroupOperator`、`NotMemberOwner`、`Reentrant` |
| 内容与规则 | `ContentEmpty`、`ContentTooLong`、`TooManyMentionedSenderIds`、`DuplicateMemberId`、`MessageNotFound`、`QuotedMessageNotFound`、`MentionAllUnauthorized`、`ScopeRejected`、`BanRejected`、`ScopeSourceFailed`、`BanSourceFailed` |
| 成员与人工黑名单 | `NotGroupOperator`、`GroupNotExist`、`ZeroTargetSenderId`、`DuplicateMemberId`、`AdminIdsLimitExceeded` |
| 治理黑名单 | `BanVoteWeightSourceUnavailable`、`ZeroVoteWeight`、`VoteUnchanged`、`VoteNotFound`、`NotMemberOwner` |
| Manager 基座 | `AlreadyManaged`、`ManagerGroupNameUnavailable`、`TokenNotLOVE20`、`UnexpectedManagerERC721Received` |
| GroupAction Manager | `ActionNotExist(address tokenAddress, uint256 actionId)` |

`ActionNotExist` 同时覆盖行动编号无效、提案不是行动、Executor 不是绑定地址、模式不是 `Callback`、以及绑定 Executor 尚未初始化行动五类条件。Manager 不为这些内部原因新增 ABI。

`IManagerBase` 公开 `VOTE_ADDRESS()`，三个 Manager 都返回实际 Vote 绑定。`IGroupActionChatManager` 额外公开 `SUBMIT_ADDRESS()`，其值为 `IVote(VOTE_ADDRESS()).SUBMIT_ADDRESS()`。`DeployGroupChat.s.sol`、`DeployGroupChat.t.sol` 与独立 `21_check.sh` 都直接核对这些 getter，而不是只校验构造参数或依赖注释。

## 已删除的错误与接口

旧 `NotChatOwner`、`SenderNotGroupOwner`、`NotChatOwnerOrDelegateIdOwner`、`UnauthorizedGroup*Manager`、`DuplicateMentionedSenderId`、`DuplicateAdminId`、`DelegateIdCannotBeGroupId`、`TargetMemberIdZero`、委托身份错误、地址主体错误和两个行动范围 Manager 接口均已删除。接口以 group-chat 仓库的 `src/interfaces/` 为准。

## 透传来源

GroupChat 会读取 MemberNFT、`scopeSource`、`banSource`、插件和 `IGroupAdmin`。Manager 会读取 Vote、Stake、Launch、MemberNFT 和具体 GroupAction Executor；GroupAction Manager 的 Submit 只从 Vote 派生。外部调用自行 revert 时，错误原样冒泡；GroupChat 对 scope/ban 的调用失败另有 `ScopeSourceFailed` / `BanSourceFailed` 包装边界。

## 安全

消息只增不改。配置和消息写入按各自入口防重入。Manager 不能绕过 MemberNFT 所有权取得链群管理权，Group Chat 不能改写行动资产。协议没有升级管理员或隐藏恢复入口。
