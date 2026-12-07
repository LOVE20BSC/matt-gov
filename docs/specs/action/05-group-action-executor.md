# GroupAction Executor

GroupAction 使用 MemberNFT 身份，`groupId` 是链群主体的 `memberId`，不是钱包地址。参与资产见 [共同模型](03-participation.md)，四阶段映射见 [阶段模型](02-phase-model.md)。

## 配置与参与接口

旧 `LOVE20TKM/extension-group/src/GroupManager.sol` / `LOVE20TKM/extension-group/src/GroupJoin.sol` 的 extension 地址改为 `tokenAddress + actionId`；不为每个 Proposal 部署 Executor。构造函数为 `GroupActionExecutor(address mintAddress)`，`ExecutorBase` 从 Mint 读取 Submit、Vote、Stake、MemberNFT 与 Phase 并缓存。依赖有代码与派生值由 `DeployAction` 广播前校验，`21_check.sh` 回读 `MINT_ADDRESS()` 与 `VOTE_ADDRESS()`。构造函数没有 splits 等验证阶段配置：验证者按每轮投票选出唯一当选者。Executor 自己调用 Mint 完成提案奖励结算。

**创建写入的唯一性与部署期不变量**：创建回调先完成 Submit 鉴权，再检查本 Executor 的持久创建记录。同一 `(tokenAddress, actionId)` 的重复创建回滚 `AlreadyCreated(tokenAddress, actionId)`，该检查早于创建数据解码和业务配置校验，因此新 payload 非法也不会把重复创建误报为配置错误。`activationStakeAmount`、验证信息模板与 `createdRound` 等行动配置只写一次。Core 不维护 Executor 白名单，提案创建者选择本 Executor 并承担相应业务风险。

参与、链群配置和历史查询接口见 [`IGroupActionExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionExecutor.sol)。

### 行动建立（`GroupActionManager`）

`GroupActionManager` 负责行动建立、链群的激活与停用、链群配置变更，以及链群集合、质押和描述快照的查询。`onProposalCreated` 写入创建配置和创建轮，供加入、验证与结算读取。

Submit 的内层创建数据传 `abi.encode(GroupActionCreationParams(...))`。`providerTraceDepth` 的取值范围是 0 至 `MAX_PROVIDER_LAYERS`，该上限由 GroupAction 和 GroupService 共同使用。直接 Provider 的层索引为 0，之后每层是上一层 Provider 在同一链群的首次归属。深度为 0 时，各层行动激励均按本群总分归属链群 owner。鉴权与重复创建守卫后验证编码，无法解码时回滚 `InvalidGroupActionCreationData`，追溯深度越界时回滚 `ProviderTraceDepthExceeded`。参与代币的 `totalSupply()` 调用回滚时报告 `InvalidJoinTokenAddress(joinTokenAddress)`。调用成功但返回值无法按 `uint256` 解码时，由 ABI 解码回滚。`maxJoinAmountRatio` 和 `activationMinGovRatio` 最高为 `1e18`，`verifierPunishmentRatio` 必须严格位于 `(0, 1e18)`。`verifierStakeAmount = 0` 表示申请免押金。`GroupActionCreated` 记录完整创建配置，包括追溯深度和验证模板。

创建成功时只解码一次。创建出错时单独复验编码，编码有效则原样传出创建失败的原因，包括 Phase 的错误。

链群配置中，`maxCapacity = 0` 使用理论容量，`maxJoinAmount` 和 `maxAccounts` 为零表示未另设链群级上限。非零最大加入量须大于或等于最小加入量。链群描述与验证者申请说明各限 1024 字节。`descriptionByRound` 按**投票轮**读取链群描述，与 `GroupActivated` 和 `GroupConfigChanged` 的轮次一致。空缺轮继承最近一次记录，从未设置时返回空串。

**验证信息**：由 [`IGroupActionVerify.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionVerify.sol) 继承 [`IVerificationInfo`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IVerificationInfo.sol)，`IGroupActionExecutor` 再继承 `IGroupActionVerify`。验证信息分为两层：

- **Action 级别模板**：由行动创建者在提交提案时定义，通过 `verificationSchema(tokenAddress, actionId)` 查询，返回 `(keys[], descriptions[])`，说明加入者需要提交哪些验证字段（如 `["twitter_handle", "tweet_url"]`）及其含义（如 `["你的推特账号", "转发推文链接"]`）。
- **Member 级别实例**：由成员在加入行动时提交具体值，只按轮读取：`verificationInfosByRound(tokenAddress, round, actionId, memberId)` 返回模板键与该成员在指定 round 的值（历史继承：该轮无记录时取最近一条）。值只在 `join` 写入、写入轮就是当时的加入轮，所以传当前加入轮即「最新值」，尚无加入轮时传 `0` 得等长空串；不设「只取最新值」的并行入口，也不设按键单值读，调用方按 `keys[]` 下标取需要的字段。

验证模板使用 `GroupActionCreationParams` 内的 `verificationKeys` 和 `verificationDescriptions`，无需模板时两者均传空数组。模板在行动创建时确定。两数组不等长回滚 `VerificationInfoLengthMismatch`，超过 16 项回滚 `TooManyVerificationEntries`，名称或说明超过 1024 字节分别回滚 `VerificationKeyTooLong` 或 `VerificationDescriptionTooLong`。名称须非空并按原始字节去重，违规分别回滚 `VerificationKeyEmpty` 或 `DuplicateVerificationKey`。完整创建数据也受 `Submit` 的 16 KiB 上限约束。见 [Submit](../core/05-submit.md)。

成员在加入或追加时可写入验证值。项数须匹配模板，最多 16 项，每项最多 1024 字节。`GroupActionJoined.verificationValues` 为空数组表示本次未提供新值，索引器应延续既有值。

管理操作要求持有 groupId；自有参与操作要求持有 memberId。`activateGroup` 只接受本 Executor 已创建的行动（`createdRound != 0`）：创建回调之前 `activationStakeAmount` 仍为零、gov-ratio 下限未设，放行会让链群零押金入场并绕开下限；未创建时回滚 `ActionNotCreated(tokenAddress, actionId)`。`groupId` 即链群主体的 memberId，同一成员在同一行动上至多激活一个链群：行动内是否激活用 `isGroupActive(tokenAddress, actionId, groupId)` 直查，不设行动维度的按 owner 激活列表与质押查询。跨行动的社区级判定与聚合保留（主体为 memberId，与全员身份模型一致）：`hasActiveGroups(tokenAddress, memberId)` 一次判定该成员（自身作为链群主体）在该社区是否存在激活行动；**第二个形参名为 `memberId`，实为链群主体，即 `groupId`**——读时按水合理解，不要当成普通成员 id，`stakedByMemberId(tokenAddress, memberId)` 返回其全部激活链群的累计质押（各行动 `activationStakeAmount(tokenAddress, actionId)` 可能不同且激活行动数未知，不展开为按行动遍历）。该查询不构成 GroupService 加入或成员资格判据。同一行动中成员只能归属一个 Group，追加不得改链群；换链群须先正常退出。`join` 的资产来源由 `providerId` 决定：`0` 表示成员自有代币，非零表示从该 Provider 已存入合约的额度中扣减。同一成员可在同一行动上混合多个来源，重复 `join` 按来源分别追加；`joinInfo` 分列 `ownAmount` 与 `providerAmount`（总量为其和）、`joinedAmountByMemberId` 与 `joinedAmountByGroupId` 汇总全部来源。Provider-only 参与（`ownAmount = 0`、`providerAmount > 0`）也计入当前参与与 Group Chat 资格。`withdraw` 只减少自有账本，`withdrawProviderQuota` 只撤回指定链群内该 Provider 的未使用额度（可部分），两者不互相抵扣；成员总参与量（自有 + 全部 Provider）归零时自动退出（自有 `withdraw` 或 `removeProviderQuota` 触发）。`withdrawProviderQuota` 由该 Provider 当前持有人调用，代币返还该 Provider 当前持有人；Provider 身份不授予成员 `exit` 或额度管理权限。成员调用 `exit` 时结清全部来源：自有资产返还成员，Provider 来源恢复为该 Provider 对该成员的可用额度、不转出合约（Provider 仍可用 `removeProviderQuota` 取回）。代币量只由 `GroupActionJoined` 与 `GroupActionWithdrawn` 承载：`exit` 对自有金额发一条 `GroupActionWithdrawn`（`providerId = 0`），对每个有余额的 Provider 发一条 `ProviderQuotaRestored`；`GroupActionExited` 只表示退出状态（带链群 `groupId`）、不带金额。无参与记录返回全零的 `JoinInfo`，历史集合无记录返回空数组。

**激活质押随链群 NFT 转移**：`activateGroup` 收取的 `activationStakeAmount` 在 `deactivateGroup` 时退还给 `groupId` 的**当前持有人**，不是原付款人。**同轮不可停用**（`DeactivationLockedInActivatedRound`）：`activatedRound` 记录激活时的**投票轮**，激活当轮不可停用，之后任意轮次可停用并取回押金。激活的**唯一前置条件是该行动已创建**（`createdRound != 0`），不要求加入轮已开始。仍未释放的激活质押会计入 GroupService 的来源社区参与查询。

## 当前归属与索引

事实关系为 `tokenAddress + actionId + groupId + memberId`。跨本 Executor 的全部社区与行动维护一小组**由参与事实驱动**的索引（`joined*` 记号即指这一族：只有真的有人参与过才会入榜），读取按 [集合读取函数的设计原则](../../dev-standards.md#43-集合读取函数) 收敛，不为每个维度组合维护全量索引：

| 查询 | 语义 |
| --- | --- |
| `isGroupMember(groupId, memberId)` | 该成员当前是否归属该链群（跨全部社区与行动聚合），Group Chat 的链上判据 |
| `joinedGroupIds` | 当前有归属成员的链群 |
| `joinedGroupIdsByMemberId` | 某成员当前归属的链群 |
| `joinedTokenAddressesByGroupIdByMemberId` | 某成员在某链群下的归属涉及哪些社区 |
| `joinedMemberIds` | 当前有归属的成员 |
| `joinedMemberIdsByGroupId` | 某链群当前的成员 |
| `groupIdsWithAttributionByProviderId` | 以该身份作为首次归属来源的链群（跨社区） |
| `memberIdsWithAttributionByProviderIdByGroupId` | 该链群下归属该身份的成员，附带按下标对齐的首次归属轮 |

五条 `joined*` 都用标准分页 `(offset, limit, reverse) → (列表, 真实总数)`：越界返回空数组与真实总数、不回滚；`limit` 超剩余按剩余返回；`reverse` 从新到旧。`reverse` 只承诺逆序遍历当前存储顺序，不承诺等于插入顺序——集合用 swap-and-pop 删除，同一 `offset` 的返回内容不保证跨调用稳定，调用方不得跨调用缓存 `offset`，也不得按「先拉首页再增量补页」拼接。`isGroupMember` 与 `joinedTokenAddressesByGroupIdByMemberId` 是同一份存储上的两个读入口：前者是存在性布尔，后者取完整取值。

归属反查只有上面两条，与 `joined*` 族有三处不同：它只由首次归属写入、**永不删除**（退出、撤回、换行动、换社区都不移除），因此 `reverse` 即首次归属的逆序、同一 `offset` 跨调用稳定，调用方可以跨调用缓存 `offset`；两条都不带 `tokenAddress`，因为首次归属跨社区跨行动唯一；两级定位与 `groupIdsWithQuotaByProviderId` / `actionIdsWithQuotaByProviderIdByGroupId` 同构，但额度表可撤销、归属表不可撤销，两者不是同一份名单——`providerId = groupId` 时列的是「自费或经群主额度入群」的成员。索引在首次 `join` 时写入：每个首次归属写一条成员项，每个新的 `(providerId, groupId)` 组合再写一条链群项。名单规模由归属关系数决定（无界），因此只提供分页、不提供全量读取；页内成员是两个 `uint256`，定长。

加入/退出同步维护这些集合与归属计数，不依赖扫描事件；成员在全部社区、全部行动下对同一 `groupId` 的归属计数归零后 `isGroupMember` 才返回假，退出一个行动不影响其他关系。Provider-only 参与也计入归属。不存在会绕过 Executor 修改这些索引的公共强制清理入口。

## 链群与行动索引

链群激活状态是 `tokenAddress + actionId + groupId` 上的当前态（不按轮），由 `activateGroup` / `deactivateGroup` 同步维护四组可增删索引。它们与 `joined*` 同用标准分页 `(offset, limit, reverse) → (列表, totalCount)`：`offset` 越界返回空数组与真实总数、不回滚，`limit` 超剩余按剩余返回；`reverse` 只表示逆序遍历当前存储顺序（swap-and-pop 删除，不承诺等于插入序，调用方不得跨调用缓存 `offset`）。

| 查询 | 语义 |
| --- | --- |
| `activeGroupIds(tokenAddress, actionId, offset, limit, reverse)` | 该行动当前激活的链群；`activateGroup` 加入、`deactivateGroup` 移除 |
| `actionIdsByGroupId(tokenAddress, groupId, offset, limit, reverse)` | 该社区内该链群当前激活的行动 |
| `actionIdsWithActiveGroups(tokenAddress, offset, limit, reverse)` | 该社区内至少有一个激活链群的行动，即上一条的社区级投影 |
| `tokenAddressesByGroupId(groupId, offset, limit, reverse)` | 该链群当前有激活行动的社区；链群在最后一个行动停用后退出该集合 |

`isGroupActive(tokenAddress, actionId, groupId)` 是 `activeGroupIds` 的成员判定，`hasActiveGroups(tokenAddress, memberId)` 是 `actionIdsByGroupId` 的存在性短路，都不另设计数入口。四组索引只反映**当前**激活状态，不保留停用历史；某轮验收集合与被结算对象一律读 `groupIdsByRound` / `memberIdsByGroupId` 的按轮历史，不看这里。Provider 额度与验证者申请的分页分别在 [参与资产](03-participation.md) 与 [验证者申请与当选](#验证者申请与当选) 中定义，分页签名同本节。

## Round 历史

**加入窗口从创建轮之后开始，并对之后每一轮都开放**：`join` 只写当前加入轮（`currentJoinRound()`），不校验「本轮是否等于创建轮」。Executor 直接以 `createdRound != 0` 判断行动存在，并在当前投票轮不大于创建轮时回滚 `JoinNotOpen`。因此同一个行动可以在多个轮次各自聚集一批参与，每轮的参与、验证与激励互不影响。

加入阶段每笔加入、追加、部分撤回及退出（含 Provider 额度来源的加入），都更新当轮参与记录。同一 Round 多次操作只保留该轮最终值，不新增多个版本；无人交互的 Round 继承最近历史，不逐轮复制或同步。同一批历史同时给出两条**按轮读取**：`groupIdsByRound(tokenAddress, round, actionId, offset, limit, reverse)` 是该轮有参与成员的链群，验证者据此逐个验证链群；`memberIdsByGroupId(tokenAddress, round, actionId, groupId, offset, limit, reverse)` 是该轮某链群的成员历史顺序。两者与 `joined*` 同用标准分页签名，越界返回空数组与真实总数。

`joinedActionIdsByGroupId` 反向查询链群在目标轮有成员参与的行动。首位成员加入时写入，最后一位成员退出时从当前加入轮移除。集合使用末项换位删除，当前轮的分页位置会随退出变动，`reverse` 按存储顺序反向读取。

加入结束后目标轮参与快照冻结。验证读取该轮链群及历史成员集合。链群取消激活仅更新当前激活状态，已结束轮次可继续验证和结算。历史成员集合支持用 `offset` 连续翻页，验证按同一顺序使用连续游标。

原存储示意为 `mapping(round => mapping(groupId => mapping(memberId => ParticipationData)))`；外层仍须隔离 token 和 action。沿用旧 RoundHistory 语义：无记录表示继承最近历史，退出通过显式记录零值形成终止点，不能直接删除历史记录。

## 验证者申请与当选

验证者席位申请是**常设登记**：成员在行动创建轮及之后的任意轮次提交一次申请，该申请从提交轮起对之后每一轮都有效，不必逐轮重新申请。申请资格看提交时的治理权。**每项行动每轮至多一位当选验证者**：投票结束时，当轮实际投给各申请的 `voteAmount` 严格最高者当选；平票保留**当前领先者**（先达到该票数者），不按 `applicationId` 或申请时间破平。当选不需要额外操作或锁定交易：投票一结束，结果就由当轮票数确定；没有任何有效票的轮次没有当选者，该轮不能提交评分。排名榜、分割线、按名次开放区块与 `SPLITS` 机制均已删除。

**行动可跨轮复用，申请常设、计票按轮**：Proposal 在创建轮之后的任意轮次都可以再次推举、投票、加入、验证与结算，每一轮是一条独立的流水线。为此：

- **票数按轮隔离**：`voteAmountByApplicationId[tokenAddress][actionId][round][applicationId]` 只存该轮票数，当选判定与一切查询都读该值。不存在跨轮累计值——把不同轮的票加在一起既没有语义（选民集合不同），也会让旧申请压过当轮新申请。
- **申请常设、修改说明不换 ID**：`submitVerifierApplication` 在行动创建轮及之后的任意轮次可用，申请自提交轮起生效并对之后每一轮持续有效。同一成员在同一行动只有一条当前申请；对已有当前申请的成员再次提交**只更新说明**——保持同一 `applicationId`，新说明从下一轮（`effectiveRound = round + 1`）生效，不追加押金、不清除当轮票数、不重置 `electedRounds` 记录，申请停止或失职时回滚 `ApplicationStopped(applicationId)` / `ApplicationOverdue(applicationId, round)`。只有撤回后可再次申请：新申请 `applicationId` 单调递增、从零计票，且在停止轮当轮重新申请回滚 `ReapplicationInStoppedRound(round)`。
- **按轮查询**：`verifierApplication(tokenAddress, round, actionId, verifierId)` 回答「该成员在该轮以哪份申请站台」。该映射用 `RoundHistoryUint256` 按 `[tokenAddress][actionId][verifierId]` 记录：申请时在提交轮写入当时的 `applicationId`，撤回时在该轮写入该申请，读取按 RoundHistory 的懒继承语义取「不晚于该轮的最近记录」；若该轮解析出的申请在更早轮次已撤回，返回零值结构体。无记录返回零值结构体。
- **验证按当轮当选**。`submitOriginScores` 只作用于当前验证轮，只有该轮当选者可以提交。验证者身份按该轮的 `electedApplicationId` 解析，修改说明沿用同一申请。
- **当选历史**：`verifierElectedRounds(tokenAddress, actionId, applicationId, offset, limit, reverse)` 分页返回该申请已结束的当选轮次；进行中的投票轮不计入。当选键与当选历史只由投票回调维护，投票结束后不再变化。

验证者、验证和激励查询接口见 [`IGroupActionExecutor.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionExecutor.sol)。

`submitVerifierApplication` 的校验顺序按默认序（参数 → 存在性 → 资格）：先算当前轮（`RoundNotStarted(1, 0)`），再校 `description` 长度（`DescriptionTooLong(length, 1024)`），再判行动存在性（`ActionNotCreated(tokenAddress, actionId)`），最后判治理权（无治理权回滚 `ZeroVerifierGovPower(tokenAddress, verifierId)`）。`E-GAV-02` 的「资格先于参数、存在性最后」已被本卷重排为上述顺序，链下按新顺序处理即可。公共验证者比例 `publicVerifierRatio` 不属于申请流程，由 GroupService 按服务 Proposal 绑定（见 [Service Executor](06-service-executor.md)）。新申请写入当前申请、按轮申请索引、申请历史、说明历史与押金；修改说明不再走「撤销 + 重建」，说明更新发 `VerifierApplicationDescriptionUpdated(tokenAddress indexed, actionId indexed, applicationId indexed, effectiveRound, description)`，新申请发 `VerifierApplicationSubmitted(tokenAddress indexed, actionId indexed, verifierId indexed, round, applicationId, previousApplicationId, hasPreviousApplication, description)`。`verifierApplication(tokenAddress, round, actionId, verifierId)` 按 RoundHistory 懒继承回答「该轮以哪份申请站台」，无记录时返回零值结构体（`applicationId = 0`）。申请名单只有一个读取入口：`verifierApplicationsByRound(tokenAddress, round, actionId, active, offset, limit, reverse)`，回 `(applications[], voteAmounts[], totalCount)`，按 `active` 二选一读取该轮的两份互不重叠的名册：

- `active = true`：该轮结束时仍在册、未撤回的申请（`activeApplicationIds` 的轮快照）。
- `active = false`：该轮**获得过票之后**撤回的申请（`withdrawnVotedApplicationIds`）。当轮零票就撤回的申请两份名册都不出现，所以两者相加**不等于**该轮全部申请；`totalCount` 只是所选名册的真实条数，`limit = 0` 即取该名册基数。
- `active = true` 的名册**不等于「可接票」名单**：`stopVerifierApplication` 只写 `applicationStoppedRound`、不从集合移除，最近三次当选存在逾期失职的申请也仍在册，两类都会被投票回调拒收（`ApplicationStopped` / `ApplicationOverdue`），调用方须按记录里的 `stoppedRound` 与 `failedRounds` 自行筛选，因此一页里可投条数可能少于 `limit`。

`voteAmounts[]` 与申请下标对齐，给出该申请在该轮的票数；申请记录中的说明按该轮快照展示，停止、失职与扣罚按查询时点计算。这是本接口唯一直接回含变长字段记录体的分页查询——申请记录含变长 `description`（不超过 1024 字节）与最多 3 个失职轮的 `failedRounds[]`，按集合读取原则本应只回 id 再加按 id 批量，但该查询的消费方只有链下展示；若日后出现链上调用方，须改为「只回 id + 按 id 批量」。**页体积上界约为 `limit × 1024` 字节**（每条 `description` 受 1024 字节上限约束，另有固定字段），调用方按此估算返回体积。当轮任意验证者的票数用 `voteAmountsByVerifierIds(tokenAddress, round, actionId, verifierIds[])` 按下标对齐批量读取，无票回 `0`、不回滚。单个验证者的投票名册有两个分页入口：`applicationVoters(tokenAddress, round, actionId, applicationId, offset, limit, reverse)` 按申请 id 直读，`applicationVotersByVerifierId(tokenAddress, round, actionId, verifierId, offset, limit, reverse)` 先用该轮申请历史解析出申请再读同一份集合（该轮没有该成员的申请即返回空数组与 `0`，不回滚）。两者都回 `(voterIds[], voteAmounts[], totalCount)`：下标对齐，`voteAmounts` 是该投票人对该申请在该轮的累计票，`totalCount` 是名册人数；只取总数传 `limit = 0`，不另设计数入口。名册只追加、从不删除，因此 `reverse` 即首次投票的逆序；不变式是 `voteAmountByApplicationId == Σ voteAmounts`，且与 `verifier()` 给出的当选票数恒等。名册以 `(round, applicationId)` 为键：修改说明不改变 `applicationId`，当轮名册与票数保留；撤回后重新申请产生新 `applicationId`，新申请名册从空开始，旧申请的票与名册只能按 `applicationId` 查。名册规模由投票人数决定（无界），因此只提供分页、不提供全量读取；页内成员是两个 `uint256`，定长。其余索引与列表查询按标准分页语义越界返回空数组与真实总数、不回滚。

行动创建时从 `GroupActionCreationParams` 读取 `verifierStakeAmount`。链上配置由 `requiredVerifierStake(tokenAddress, actionId)` 查询。配置非零时，**每次新建申请**（首次申请与撤回后重新申请）都把该数量的行动代币从当前持有人转入 Executor；仅修改已有申请的说明时既不退还也不再划转，余额或授权不足时整笔回滚、不留下申请。押金只在撤回申请时结算：按最近三次实际当选的失职轮次扣罚（`stakeAmount × verifierPunishmentRatio × 失职次数 / (3 × 1e18)`，向下取整，扣罚代币销毁并发 `VerifierApplicationPunished`），余款全额退还给该 verifierId 的当前持有人并发 `VerifierStakeRefunded`。`verifierStake(tokenAddress, actionId, verifierId)` 在持有当前申请时返回配置额，否则返回 0。押金与链群激活质押分属独立账本，不计入 `staked`/`totalStaked`/`stakedByMemberId`，不影响 `hasActiveGroups`。两类锁定资金都不形成服务成员或服务退出状态，但都按来源社区行动计入 GroupService 的参与查询。押金划转由 `VerifierStakeDeposited`/`VerifierStakeRefunded` 带金额留痕；`VerifierApplicationSubmitted` 承载状态并带 `description`、被替换的 `previousApplicationId` 与 `hasPreviousApplication`，`VerifierApplicationCancelled` 只带 `applicationId`，两者都不带金额。

**停止接票与撤回**。`stopVerifierApplication` 只把申请标记为停止接票（`VerifierApplicationStopped(tokenAddress indexed, actionId indexed, verifierId indexed, applicationId, round)`）：已有票数与当选记录保留，停止前获得的票仍可能使其当选，已当选的本轮验证任务仍需完成；停止不退押金，也不能再修改说明（`ApplicationStopped`），重复停止同回该错误。`cancelVerifierApplication` 根据最近三次实际当选的责任判断能否撤回。仍负有待完成的验证责任时，撤回回滚 `ApplicationStillResponsible(applicationId, round)`。已逾期未完成的轮次进入 `failedRounds`，存在逾期失职时申请不能再接票（投票、修改说明回 `ApplicationOverdue(applicationId, round)`）。获准撤回后写入撤回轮、从有效申请集合移除、结算押金并发 `VerifierApplicationCancelled`，已归档的当选记录仍可查询。同一投票轮停止后又重新申请回 `ReapplicationInStoppedRound(round)`。

`IGroupActionVerify` 另提供 `totalVerifierStakeByRound(tokenAddress, round)` 与 `totalVerifierStakeByRoundByVerifierId(tokenAddress, round, verifierId)`，按来源加入轮返回仍未成功取消的申请押金。金额是实际划入时锁定的原始毛额，不扣除预计惩罚，与得票和当选结果无关。修改说明、停止接票、零票落选或逾期失职都不改变读数。成功取消会在该交易所属的 `phase - 1` 轮次移除整笔原押金，包括随后销毁的部分；取消失败时整笔押金保留，所有轮次读数不变。当前加入轮反映最新余额，较早轮次保留轮末快照。两个入口的具体声明以 [`IGroupActionVerify.sol`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IGroupActionVerify.sol) 为准。

普通投票传 `0x`。要同时把这笔票记给验证者，传 `abi.encode(verifierId)`，非空数据须恰为 32 字节，否则回滚 `InvalidVoteDataLength(length, 32)`。Executor 先解析该验证者的当前申请（没有当前申请回 `NoActiveApplication(verifierId)`），再校验申请可接票：已停止回 `ApplicationStopped(applicationId)`，最近三次当选存在逾期失职回 `ApplicationOverdue(applicationId, round)`；票数为零时跳过记票与当选更新。非零票把本次增量累加到该申请在该轮的票数、把投票人并入该验证者在该轮的名册，并更新当选键：新申请票数严格超过当前当选者才替换，平票保留当前领先者，替换时把旧当选者的当轮记录从 `electedRounds` 移除。修改说明不改变 `applicationId`，票数与当选状态因此保留；停止或撤回也不主动回退已获得的票与已产生的当选键——只有票数严格超过才会换人。每次记账发出 `ApplicationVoteRecorded`，带 `voterId`、`applicationId`、`verifierId`、本次 `voteAmountAdded` 与该申请在该轮的 `voteAmountTotal`（后置累计）；投票人不省略也不靠同交易内的 `VoteCast` 关联，投票名册由此事件流可直接折叠。

`submitOriginScores` 只作用于当前验证轮（不收 `round` 入参）；校验顺序固定为「鉴权 → 批级参数 → 逐元素参数 → 当选者 → 状态」：先判批次数组非空（空数组回 `OriginScoresEmpty()`）与单批项数（超过协议上界 100 回滚 `VerificationBatchTooLarge(count, 100)`），再逐项判原始分不超过 100（`ScoreLimitExceeded(index, score, 100)`），随后判是否当轮当选者（否则回 `VerifierNotElected(verifierId, round)`），最后判链群完成游标、`startIndex`/`count` 与该链群历史成员数（已完成回 `GroupVerificationAlreadyComplete(groupId, round)`，`startIndex` 不等于当前已验证数回 `StartIndexMismatch(expected, actual)`，越界回 `ScoreCountExceeded(startIndex, count, maxCount)`）。`E-GAV-03` 的处置是**保持逐元素分数校验在状态检查之前**（不是移到之后）：当选后提交越界分数先看到 `ScoreLimitExceeded(index, score, 100)`，与 `test/GroupActionVerifyFlow.t.sol` 的 `ScoreLimitExceeded(0, 101, 100)` 断言一致。全部校验成功才计分；同一成员记录只消费一次。未验证的分数查询返回 `(0, false)`，与已验证零分区分。提交成功后发 `OriginScoresSubmitted`，除本轮分数数组外还带该轮跨链群后置累计 `totalFinalScore`、`verifiedGroupCount`、整轮的 `roundVerified` 与本批次是否推满该链群游标的 `groupVerified`（该链群 `verifiedMemberCount` 追平该链群该轮成员数）。

存储记「扣分」而非原始分：已验证成员仅当原始分低于 100 时写一次 `100 − 原始分` 的冷槽，满分零写入（沿用旧 `GroupVerify.sol` 的 gas 记法）；「已验证」不占存储位，由成员在目标 Round 链群集合中的位置早于该链群已验证游标推导——该推导依赖前文「加入结束后不得回写目标 Round」：目标轮集合快照冻结后，已验证游标前缀与实际计分集合恒等。查询接口仍按 `(score, verified)` 返回；读路径由单槽读取变为按轮点查（链群归属、已验证游标、集合定位与扣分读取），精确命中为 O(1)，未命中回退到最近已记录轮（二分），结算路径经库调用复用同一解码。每组的轮级累计量用累加器，不按成员二次写。原始分上限 100 仍由 `ScoreLimitExceeded(index, score, 100)` 在写入前显式校验，减法记法的下溢不是校验手段。

`hasVerifierApplicationByRound` 读取社区与验证者维度的历史申请索引：提交时把行动登记进该验证者的按轮有效申请索引；撤回时从撤回轮起移出，并在撤回轮写入撤回集合（该轮仍算有效），下一轮起不再有效。停止接票不改变该索引，因此停止后当轮与后续轮仍返回真，直到撤回。

当轮当选验证者提交评分，NFT 转移后由新持有人续验。整项行动验完之前，`generatedActionReward` 和 `generatedActionRewardByGroupId` 返回零。最后一批完成全行动验证时，总分和 Proposal 激励均为正才登记该行动。行动激励和链群切片查询使用登记时记录的 Proposal 激励。`totalGeneratedActionReward` 返回社区当轮的行动激励总额，`totalGeneratedActionRewardByVerifierId` 返回其中由指定验证者完成验证的行动激励总额。`actionIdsWithGeneratedActionReward` 按指定社区和轮次分页列出已登记的行动，默认按验证完成的先后顺序排列。达标但没有可分配验证结果的 Proposal 激励继续预留。未达标份额由 Core 的逐项销毁入口处理。

合约在评分交易内，以被验证轮加入期结束时的同群首次归属为准，按行动配置归集各层 Provider 得分。**每层计入量 = min(行动者该轮参与量，该层 Provider 该轮自费参与量) × 原始评分**，差额记入链群 owner 的同一层得分槽；各层独立计算，不跨层传递。该层 Provider 在被验证轮不属于本链群时，该层计入量为零、全额归链群 owner。遇到缺失归属、重复身份、链群 owner 或超出配置深度时，从该层起归链群 owner。`providerScoreAtLayer` 查询单层得分，直接 Provider 对应索引 `0`。`providerGeneratedActionRewardsByGroupId` 返回该行动配置的深度和指定 Provider 的各层归属激励，数组固定覆盖 `MAX_PROVIDER_LAYERS`，与 `providerGeneratedActionRewardByGroupIdByLayer` 逐项一致。传入 `providerId = groupId` 可查群主。行动尚未产生激励时，各项金额为零。`totalGeneratedActionRewardByGroupId` 只返回指定链群的整轮行动激励总额。`totalProviderGeneratedActionRewardsByGroupId` 返回某 Provider 在链群内的整轮各层归属，`totalProviderGeneratedActionRewardByGroupIdByLayer` 返回其中指定层的金额。`totalGeneratedActionRewardByProviderIdByLayer` 汇总来源社区的单层归属。单层查询的 `layer` 放在最后。`providerIdsWithPositiveScoreByActionIdByGroupId` 提供跨层去重的分页；分页只保证集合内容，**不承诺 Provider 的先后顺序**（登记顺序取决于批次划分，同一轮拆批不同会得到不同顺序）。 [Service Executor](06-service-executor.md#provider-激励)

单行动和整轮均可传入 `layers` 按需读取，分别使用 `providerGeneratedActionRewardsByGroupIdByLayers` 和 `totalProviderGeneratedActionRewardsByGroupIdByLayers`。结果按入参顺序返回，重复层号返回重复结果，空数组返回空结果。达到或超过 `MAX_PROVIDER_LAYERS` 的层号返回零。

常规铸造直接读取来源行动激励。若汇总使领取交易超出单笔 gas 限制，验证期结束后任何人均可调用 `prepareGeneratedGroupActionRewardStats`。校验先读取当前可铸造轮，尚无铸造轮时回滚 `RoundNotStarted`，请求超过当前可铸造轮时回滚 `RoundAfterMintWindow`。调用从指定 Provider 的上次进度开始，在本群当轮完成评分、总分大于零的行动列表内最多扫描 `maxActions` 项。已领取的行动也计入扫描条数，尚未产生行动激励的条目贡献为零。每笔返回 `processedActionCount` 和 `totalActionCount`，分别是该 Provider 的累计处理数和链群候选行动总数。传 `0` 或已完成时只返回进度。推进时合约汇总链群切片和指定 Provider 的各层归属，并发出 `GroupActionRewardStatsPrepared`。链群总额的游标取各 Provider 进度的最大值，汇总结果可供多个服务提案复用。

整轮查询可以使用已汇总前缀并计算剩余行动。外部 Provider 的来源索引更短时，可从其来源索引读取完整结果。客户端可用 `eth_call` 查询进度或模拟推进。需要写入汇总时提交交易。[Core 推举](../core/05-submit.md)

**验证者信任模型（接受的取舍）**：原始分是验证者的自由裁量输入，合约只约束 `0 ≤ originScore ≤ 100`（`ScoreLimitExceeded`）与累计游标，不提供回避、交叉复核、挑战期或罚没；押金只担保「持有当前申请」，撤回时按最近三次当选的失职轮次扣罚后返还。对失信验证者的约束全部落在治理轮（逐轮投票与当选），而单轮当选后不可替换、无接管，本轮行动激励可能被独占或因全 0 得分永久停留未结算（无销毁路径）；链下必须在投票前读取 `OriginScoresSubmitted` 等链上留痕，不能把当轮纠正寄望于合约。

## 行动激励

公共验证者按同一规则记录原始分和最终分。每条冻结成员记录只计入一次，不允许对同一份参与量重复评分。

```text
finalScore(memberId) = participationAmount(memberId) * originScore(memberId)
totalFinalScore = sum(finalScore across all groups)
memberReward(memberId) = floor(proposalReward * finalScore(memberId) / totalFinalScore)
```

所有 Group 使用同一原始得分和最终得分规则；按目标 Round 已确认参与数据汇总全行动的 `totalFinalScore` 后直接分配。`totalFinalScore` 为零时不除零，行动激励为零；链群 owner 的聚合份额由其成员最终激励之和得到，不在 Group 内再次按比例分配。成员结算无可分配量时按成因三分：成员侧最终验证得分为零（仅已验证轮可达）回滚 `ZeroFinalScore(tokenAddress, actionId, memberId)`；轮级「未完成验证 / `totalFinalScore` 为零 / 行动激励为零」回滚 `MemberRewardPoolEmpty(tokenAddress, round)`（未验证轮先判此项，即使成员有票也回此项）；分子非零但逐项取整为零回滚 `MemberRewardRoundedToZero(tokenAddress, round, memberId)`。三者都不置位已结算、不发事件，验证完成后可重试。

Executor 先按 [统一铸造链路](07-minting.md#铸造链路) 取得整笔激励，再内部分配。

## 实现约束

- 退出零值与无记录继续使用旧 RoundHistory 的显式记录语义；不得通过清空 mapping 伪造退出。
- 每项行动每轮至多一位当选验证者：无申请、全员零票或没有申请严格超过当前领先者时，当轮没有新当选者。当选结果在投票结束时由票数自然确定，不增加冻结或锁定交易；已当选者失联则该轮无法完成验证（无候补、无接管）。
- 验证者席位竞选是 BSC 新逻辑；旧 `LOVE20TKM/extension-group/src/GroupVerify.sol` 的 `submitOriginScores` 仅作为连续批次和原始分校验的参考，不是该机制来源。
- 链群身份不存在的错误落点：链群管理路径回滚 `GroupNotExist(groupId)`；`join`、`addProviderQuota`、`removeProviderQuota` 的链群参数先分校——`groupId == 0` 回滚 `ZeroGroupId()`，非零但不存在回滚 `GroupNotExist(groupId)`。链群未激活的错误落点：`deactivateGroup`、`setGroupConfig`、`join`、`addProviderQuota` 回滚 `GroupNotActive(groupId)`。验证路径不检查链群当前激活状态。
- 行动存在性判定（`createdRound == 0`）统一回滚 `ActionNotCreated(tokenAddress, actionId)`：`activateGroup`、`submitVerifierApplication` 与成员结算的第一段守卫都用它；成员结算的第二段仍按轮次判，`round < createdRound` 归 `RoundBeforeActionCreated(round, createdRound)`（见[铸造](07-minting.md#铸造链路)的错误表）。
- Provider 额度的授予、调整与枚举见 [共同模型](03-participation.md#provider-额度接口)；额度授予即存入合约，`join` 只按使用量消耗可用额度（授权额度只由 Provider 动作变动）、不再转移代币；划转量由 `ProviderQuotaAdded`/`ProviderQuotaRemoved` 逐成员发出，`withdrawProviderQuota` 按链群撤回未使用额度（可部分）并发 `ProviderQuotaRemoved`，成员参与量不变；`removeProviderQuota` 收回整笔授权：已投入部分同额减少参与量并发 `GroupActionWithdrawn`，授权额度清零（`ProviderQuotaRemoved.quotaTotal = 0`）。
- 三个协议级上界是**编译期常量**，不进构造函数、不设 getter：原始分上限 100（`ScoreLimitExceeded(index, score, 100)`）、单个验证批次项数上限 100（`VerificationBatchTooLarge(count, 100)`）、描述字段 1024 字节（`DescriptionTooLong(length, 1024)`）。它们对所有部署、所有社区、所有行动一致，属协议语义的一部分；本协议没有管理员身份（构造函数不保存部署者、不授予特权），做成配置项同样写入即不可改，只会增加部署参数与错配面。
- 参与代币量只由 `GroupActionJoined` 与 `GroupActionWithdrawn` 记录（Provider 额度恢复另发 `ProviderQuotaRestored`）：`GroupActionJoined` 带 `amount`、来源键 `providerId` 与 `verificationValues`；`GroupActionWithdrawn` 自有撤回为 `providerId = 0`，Provider 撤回带其 `providerId`；`GroupActionExited` 带 `groupId`、不带金额。
- 链群配置事件：三个事件的 `round` 都是**投票轮**（`IPhase.currentPhase()`，与 `descriptionByRound` 的快照键同轴），不是加入轮。`activateGroup` 发 `GroupActivated`，携带激活押金 `stakeAmount` 与 4 项初始链群级配置（`maxCapacity`、`minJoinAmount`、`maxJoinAmount`、`maxAccounts`）及 `description`；`setGroupConfig` 发 `GroupConfigChanged`，按新组→旧组携带上述 4 项与 `description` / `prevDescription`；`deactivateGroup` 发 `GroupDeactivated`。旧值不是布尔取反可推，必须逐项携带。`GroupActivated` / `GroupDeactivated` 只带本次增减的 `stakeAmount`；`activationStakeAmountByActionId`、`totalActivationStakeAmount`、`activationStakeAmountByMemberId` 按增量折叠、不设后置锚点（低频两点族），`joinedAmountByActionId` 同理。`deactivatedRound` 取最后一条 `GroupDeactivated.round`；其后出现 `GroupActivated` 即按清零语义取 0。见[事件规范 §7.2](../../event-standards.md#72-action)。
- Provider 额度写批量例外仅覆盖 `addProviderQuota` / `removeProviderQuota`。这两个授权外层入口保留调用方自定的批次大小，不设协议固定上限。批次列表和交易 gas 预算由调用者决定，任一项失败时整笔交易回滚，调用者可缩小输入后重试。该批次长度不会成为第三方必须完整遍历或完成的后续流程。额度事件和 `removeProviderQuota` 的逐项写账、汇总退款及真实归零退出顺序见[共同模型](03-participation.md#provider-额度接口)，这不属于[事件规范 §4.4](../../event-standards.md#44-正常退出与仓位生命周期)的退出四步。
- 代币划转按资金类别各自留痕：参与量走 `GroupActionJoined`/`GroupActionWithdrawn`，Provider 额度恢复走 `ProviderQuotaRestored`，链群激活质押走 `GroupActivated`/`GroupDeactivated`，验证者押金走 `VerifierStakeDeposited`/`VerifierStakeRefunded`；状态类事件不带金额。
- **无锁入口** `submitOriginScores` 与 `setGroupConfig` 仅调用 Phase、Stake、MemberNFT 和 joinToken 的只读接口。评分完成时只记录该轮 `generatedActionReward`，不在验证阶段铸造。若将来加入外部资金操作或回调，须在同批变更中加锁。`setPartners` 适用同一规则。见 [服务 Executor](06-service-executor.md)。
- 退出与退款视图职责见[共同模型](03-participation.md#撤回与退出)和[事件规范 §4.4](../../event-standards.md#44-正常退出与仓位生命周期)。混合来源 `exit` 的自有退款回调仍读到尚未恢复的 Provider 余额，两条参与分页与群归属计数继续保留。每个 Provider 来源只更新自身余额并发 `ProviderQuotaRestored`，逐来源恢复不改索引。全部来源恢复后如该行动与成员归零，移除其当前索引项并更新群归属计数，其他行动或社区关系不变，最后发 `GroupActionExited`。仅自有且归零时，退款外呼前完成上述索引与关系更新。Provider-only 不触发退款回调。普通自有 `withdraw` 每笔发一条金额事件，该行动与成员归零时再发退出事件。
- **库内 modifier 的 `self` 形参**：`GroupActionJoin` / `GroupActionVerify` / `GroupActionManager` 的 `onlyMemberOwner`/`onlyGroupOwner` 保留了 `Layout storage self` 形参但未读取，目的是与库函数调用形状一致；登记为已接受写法，不加 `unused` 标记、不改签名。
- **验证者申请的校验顺序（已由错误卷重排）**：`submitVerifierApplication` 的顺序为「轮次（`RoundNotStarted`）→ 参数（`DescriptionTooLong`）→ 行动存在性（`ActionNotCreated`）→ 资格（`ZeroVerifierGovPower`）」，与 dev-standards §5.2.2 一致。`E-GAV-02` 已在本卷（`action-error-review-2026-11`）落地，不再留待后续。
- **库内回调不判调用者**：`GroupActionVerify.onProposalVoted`（及库内同类回调）不检查 `msg.sender`，由 Executor 包装函数先判投票回调来自 Vote——库函数假定调用方已鉴权。两者的组合才构成完整校验。
- **两个轮次空间并存**：`GroupActionVerify` 同时持有投票轴 `voteRound`（票数、当选与名册按投票轮回溯）与验证轴 `verifyRound`（`submitOriginScores` 只认当前验证轮，`verifyRound = voteRound + 1`）。两者不可合并成一个 `round`；读写时按轴名区分，事件里的 `round` 按各自事件口径。
- **`MemberOwner.ownerOrZero` 的吞错范围**：只捕获 `ERC721NonexistentToken` 并返回零地址，其他错误原样冒泡。不要把它当作「吞掉所有 `ownerOf` 失败」的封装；新增调用方须按这一范围理解返回值。

## 入口与鉴权主体（库内实现）

本 Executor 的写鉴权大多定义在被 `delegatecall` 的业务库里（dev-standards §5.5 第三类位置）。按「入口 → 鉴权主体」列出映射，`check_caller_auth.py` 负责 modifier 形状与「库内 modifier 必须被入口使用」的门禁，本表负责主体语义：

| 入口 | 鉴权主体 | 定义位置 | 调用方附加 |
| --- | --- | --- | --- |
| `join`、`withdraw`、`exit` | `memberId` 当前持有人 | `GroupActionJoin.onlyMemberOwner` | `join`/`withdraw`/`exit` 均 `nonReentrant` |
| `addProviderQuota`、`removeProviderQuota`、`withdrawProviderQuota` | `providerId` 当前持有人 | `GroupActionJoin.onlyMemberOwner` | 全部 `nonReentrant` |
| `activateGroup`、`deactivateGroup` | `groupId` 当前持有人 | `GroupActionManager.onlyGroupOwner` | 全部 `nonReentrant` |
| `setGroupConfig` | `groupId` 当前持有人 | `GroupActionManager.onlyGroupOwner` | 无锁（只读依赖） |
| `submitOriginScores`、`submitVerifierApplication`、`cancelVerifierApplication` | `verifierId` 当前持有人 | `GroupActionVerify.onlyMemberOwner` | 后两者 `nonReentrant` |
| `onProposalCreated` / `onProposalSubmitted` / `onProposalVoted` | Submit / Vote | Executor 包装函数的回调鉴权 | 库内不重复判定 |
| `mintMemberReward`、`mintMemberRewards` | `memberId` 当前持有人 | `ExecutorBase.onlyMemberOwner` | 实现留在 Executor，不走库 |

`groupId`、`providerId`、`verifierId` 都是某个成员 NFT 的 `memberId`，因此四个主体的判据相同（`ownerOf == msg.sender`），区别只在「用哪个 id 做定位键」：权益分别计算、互不抵扣。

## 部署体积与拆分

Executor 是单例，全部逻辑落在一个地址上会超过 EIP-170 的 24,576 字节上限（旧实现实测 39,241 字节），因此把实现体拆进 `action/src/` 的 `public` 库、按业务模块各成一个库，经 delegatecall 执行；部署地址、ABI 与状态都不变。

**状态只有一份，由一个根 Layout 承载。** 全部状态收进 `GroupActionStorage.Layout` 一个 struct，Executor 只声明 `GroupActionStorage.Layout internal _layout`；库函数一律只收一个 `GroupActionStorage.Layout storage self` 加业务参数。状态变量增减只改 Layout，不改任何库的函数签名；多个库共享同一个 Layout，天然读写同一份存储，不出现「这个库要传哪几个变量」的问题。

**布局库保持纯声明**：`GroupActionStorage` 只定义 `Layout`、`Protocol`、常量与槽位切分（外加 `memberAmountAt` 这一无属主的 `internal` 读辅助，见下文「共享状态与共享规则」），不承载业务逻辑、不声明状态变量、不引入错误库，也无需链接部署（由 Executor `internal` 引用）；与接口的唯一耦合是 `GroupConfig` 结构体类型。行动初始化（`onProposalCreated` 写入上述 6 个行动级字段）属创建/配置模块 `GroupActionManager`，不搬进布局库。

**Layout 变更即重新部署**：字段的插入、删除或重排都会移动后续槽位。本仓无生产部署，Layout 变更后必须整体重新部署；若已有部署，只能把新字段追加到结构体末尾，不能把「本仓这次只是追加」当成通用规则。

**库按业务模块划分**，一个业务一个库、一个库一个接口文件，不按调用热度：

| 库 | 接口文件 | 对应旧文件 | 内容 |
| --- | --- | --- | --- |
| `GroupActionVerify` | `IGroupActionVerify.sol`（`is IVerificationInfo`） | `GroupVerify.sol` | 验证提交与连续游标、扣分写入（满分免写）与位置化已验证推导、`finalScore`/`totalFinalScore` 汇总、验证者申请/停止/撤销（含押金划转、扣罚与退还）与当选查询、验证信息查询、投票回调的票数记账与当选更新、投票名册 |
| `GroupActionJoin` | `IGroupActionJoin.sol` | `GroupJoin.sol` | `join`、`withdraw`、`exit`、Provider 额度五件、Round 历史读写、参与索引与归属计数维护、成员验证信息值写入、`joinInfo`、`joinedAmountByGroupId` |
| `GroupActionManager` | `IGroupActionManager.sol` | `GroupManager.sol` | `activateGroup`、`deactivateGroup`、`setGroupConfig`、`groupState`，以及创建回调写入行动配置、验证信息模板与创建轮；链群集合/质押/描述快照查询（`activeGroupIds` 族、`staked` 族、`tokenAddressesByGroupId`、`actionIdsWithActiveGroups`、`descriptionByRound`、`hasActiveGroups`、`maxJoinAmount`——实现即在此；沿用旧 GroupManager 口径（`hasActiveGroups` 判定成员自身作为链群主体在社区是否存在激活行动），按当前加入轮读取行动票占比与 joinToken 当前 `totalSupply`；本 Executor 未创建该行动（无 `joinTokenAddress` 记录）时返回 `0`，不发起 `totalSupply` 外呼）；推举回调当前只校验调用者，无状态写入 |
| `GroupActionRewards` | 无独立接口文件（函数声明在 `IGroupActionExecutor.sol` 与 `IMemberRewardExecutor.sol`） | 窗口内从 Executor 拆出的奖励模块 | 成员级激励查询与铸造、按层 Provider 激励与来源分页、已结束轮次的链群行动激励汇总、按轮产出行动分页 |

成员级激励铸造独立成库 `GroupActionRewards`：成员结算三件（`mintMemberReward`/`mintMemberRewards`/`memberReward`）声明在基座 `IMemberRewardExecutor`，实现与 Provider 归属聚合同库；Executor 只做转发。该库没有独立接口文件，声明散在主接口与基座接口里。

`IGroupActionExecutor` 声明依赖 getter、`currentVerifyRound`、行动激励查询和验证完成后写入的激励聚合查询。现有链群级参与快照继续通过 `IGroupActionJoin` 声明；行动成员名单与成员加入行动名单两条分页由 [`IActionParticipationIndexes`](https://github.com/LOVE20BSC/action/blob/main/src/interfaces/IActionParticipationIndexes.sol) 声明，验证者申请快照通过 `IGroupActionVerify` 声明。

**库不能继承接口**（Solidity 不允许），所以「接口文件 ↔ 库」是**声明归属的映射**，编译期唯一强制的契约是 Executor 继承全部接口、其包装函数再调用对应库：接口签名漂移在 Executor 编译不过，库侧签名漂移则在该调用点编译不过。

**共享状态与共享规则都只留一份，运行时依赖图保持星型**。跨模块共享的状态通过同一个根 Layout 直接读写（创建回调写验证信息模板、验证写分数、分配读分数）。各业务库的 `linkReferences` 不含其他业务库，源级依赖单向指向规则属主。`maxJoinAmount` 由 `GroupActionManager` 实现，`GroupActionJoin` 通过 `internal` 函数内联复用。`memberAmountAt` 由 `GroupActionStorage` 提供，供 `GroupActionVerify` 和 Executor 使用。加入轮换算由 `ActionRoundAxis.joinRoundAtPhase` 定义，激活质押和验证者押金写入历史时用已读取的 Phase。类型专属偏移和阶段守卫见[轴库分层](02-phase-model.md#阶段映射)。`requireMemberOwner` 已按 §5.5 改为各库本地的 `onlyMemberOwner` modifier。属主模块持有的规则不进 `GroupActionStorage`。

Executor 直接执行 `isGroupMember`、行动与社区激励总额、单行动链群切片，以及服务逐项调用的单行动单层与选层 Provider 归属查询。各层归属共用 `GroupActionRewards` 的取分规则。整轮汇总、Provider 来源分页和质押历史读取采用下列拆库安排。

以 `action` 提交 `f43580c` 和仓库默认编译参数为基准，`GroupActionExecutor` 的运行字节码为 24,491 字节，EIP-170 上限为 24,576 字节。在同一个 ABI 面里加入归属反查的两条读入口、删除 `verificationInfos`、`verificationValue` 与 `verifierApplications`，并把 `verifierApplicationsByRound` 的两种名册改为一个 `active` 形参区分之后为 24,072 字节、余量 504 字节；**后续再增读入口必须在本批变更内先删除等量的既有入口**，不许靠调低编译参数腾空间。被删的两个入口的值由按轮的 `verificationInfosByRound` 完全覆盖（值只在加入时写入，传当前加入轮即最新值），不是能力削减。下表记录每次仅将该项实现内联后的对照体积。

| 由业务库读取的链上查询 | 内联后的执行器运行字节码 |
| --- | ---: |
| `totalActivationStakeByRound`、`activationStakeByGroupIdByRound`、`totalVerifierStakeByRound`、`totalVerifierStakeByRoundByVerifierId` 一起内联 | 24,888 字节 |
| `groupIdsWithProviderRewardByProviderId` | 24,804 字节 |
| `actionIdsWithProviderRewardByGroupIdByProviderId` | 24,828 字节 |
| `totalGeneratedActionRewardByGroupId` | 24,636 字节 |
| `totalProviderGeneratedActionRewardByGroupIdByLayer` | 24,860 字节 |
| `totalProviderGeneratedActionRewardsByGroupIdByLayers` | 25,446 字节 |

归属分账的逐行动读取在执行器内完成。群主整轮单层和多层查询在奖励库内遍历一次来源行动，链群整轮总额使用自己的汇总进度。来源索引与整轮汇总在各自的查询范围内进入业务库，调用成本见 [Action 验收](08-testing.md)。

两条硬规则：库调用不得出现在循环体内——成员批量结算与验证批次的循环必须整体位于同一侧，不得按元素跨库；库只承载逻辑，不声明状态变量。

验证气耗随每批成员数、追溯深度和新出现的 Provider 归属记录增长。成员满分时省去扣分槽写入，Provider 正分按层汇总。同一 Provider 在同一来源行动与链群只登记一次。验证者可在 100 人上限内按估算的交易 gas 调整批次大小。

部署脚本按「先部署各库、再链接部署 Executor」执行，库地址与链接关系记入 `script/network/<net>/`；`forge build --sizes` 的 24,576 上限纳入实现门禁。实现对账时按库分别核对 runtime 上限，任一库超限则继续按业务边界细分。

验收见 [Action 验收](08-testing.md)。

## 状态口径

**承重字段**（破坏后不报错，只让账本失去自证能力；按 `dev-standards §5.3` 以规格承载，不在源码加注释）：

- `roundVerified`：`OriginScoresSubmitted` 的重复提交判定与「本轮已验证」的唯一来源；置位后不可回退。
- `groupIdsByRound` / `verifiedMemberCountByGroupId`：链群层与行动计数的对照表；一侧漏写会让 `hasActiveGroups` 与结算名册不一致。
- `slotHistory` / `indexPlusOneHistory`：懒继承的锚点；`indexPlusOne` 用 `0` 表示「该槽未被写过」，写 `0` 与未写不可区分。

**创建轮单一来源**：`createdRound` 由 GroupAction Executor 的创建回调写入共享 Layout，Manager、Join 与 Verify 模块读取同一条记录。行动存在、加入窗口和结算下界都由它校验。

**`joinTokenAddress` 校验**：`joinTokenAddress` 必须是合约。`totalSupply()` 调用回滚时报告 `InvalidJoinTokenAddress(joinTokenAddress)`。调用成功但返回值无法按 `uint256` 进行 ABI 解码时在解码阶段回滚，不承诺统一转为该错误。错误声明在 `IGroupActionExecutorErrors`。

**错误契约**：成员身份严格查表（`ownerOf` 失败即回滚，`ERC721NonexistentToken` 被翻译直言）；链群身份容错（`ownerOrZero` 把「非本链群成员」折成 `0`，不区分「不存在」与「不属于我」）。

**验证面**：验证值按 schema 位置绑定，链下必须保序；`joinedRound` 是当前段起点，退出后重新加入会覆写；归属计数是裸计数，成对性只由三个写点的组合保证；`removeProviderQuota` 与 `withdrawProviderQuota` 批量语义不对称，重复 `memberId` 整批回滚；`_restoreProviders` 先物化 `values()` 快照再删元素，遍历安全。

**申请面**：申请 id 只增，旧申请的票与名册永久保留，该轮各申请票数之和可大于实际投票数；「已验证」只能读 `roundVerified` 集合，不能读扣分槽（满分不占存储位）；当选键无超时、无接管，当选者失联则整轮零激励；已撤回申请的票与名册只能按 `applicationId` 查。

**配置面**：`setGroupConfig` 即时生效，不按轮历史；`activatedRound` / `deactivatedRound` 记录**投票轮**，只用于一处相等判定，链群描述快照也按投票轮记录；三个质押计数器维度不同（自身投入 / Provider 额度 / 可用额度），不可互相换算；验证者当选键与当选历史只由投票回调维护，投票结束后不再变化，没有独立的锁定/冻结入口。

**销毁面**：`memberBurnedReward` 已删除；GroupAction 的 `memberReward` 的 `burnAmount` 固定返回 `0`，`MemberRewardMinted.burnAmount` 恒为 `0`。

## 错误卷补记（2026-11，X-06 / X-09）

- `E-GAM-05`：`_checkActivationMinGovRatio` 在 `minGovRatio == 0` 时提前返回，因此 `ZeroTotalGovPower` 只在配置了治理下限的链群上可达；这是有意口径（未配置下限即无需检查社区治理权），链下不得把 `ZeroTotalGovPower` 当成通用激活路径。
- `E-GAS-01`：`GroupActionStorage` 的 6 个协议常量是错误载荷上界的来源，且刻意不进构造函数、不设 getter；链下断言 `maxCount` 时必须按规格常量取值，不能读链上。
- `E-GAV-05`：`onProposalVoted` 在 `voteAmount == 0` 时先查该验证者当前轮申请，无申请即回滚整个 `vote()`（`NoActiveApplication`）；这是「零票也不得静默通过」的口径。
- `E-GAE-02`：`submitOriginScores` 是唯一不加 `nonReentrant` 的写入口，理由是它只有存储写入、无外部调用与代币转账；新增外呼时必须同时补守卫。
- `E-MO-01` / `E-MO-02`（透传面登记 X-06）：`MemberOwner.ownerOrZero` 对 `ownerOf` 原样 rethrow，意味着链群操作可能携带任意 revert data；归一化只认 `ERC721NonexistentToken` selector、不认来源合约，因此 `memberNFTAddress` 配错时可能把其它含义的同 selector 误判为「身份不存在」并转成 `GroupNotExist`。链下解码链群操作失败时须同时校验 revert data 是否来自预期的 NFT 合约。
