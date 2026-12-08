# Action 验收

本文件列出当前规格必须覆盖的场景。实现和测试的最终证据由 action 仓库提供。

| 范围 | 场景 |
| --- | --- |
| Proposal Executor | Submit 在 `NoCallback` 接受无代码地址，`Callback` 拒绝无代码地址；Callback Executor 接收创建、推举和投票回调；Mint 拒绝非授权 Executor。三个 Executor 的重复创建测试必须先命中 `AlreadyCreated(tokenAddress, actionId)`，再检查非法新 payload 不会改报配置错误。 |
| LP | 验证构造参数为 Mint；创建配置长度、交易对、比例和代币地址校验；创建后下一阶段开放加入；首次加入检查 `minGovRatio`，追加不重复检查，全部退出后重新加入重新检查。 |
| LP | 部分撤回、全额撤回和 `exit` 的余额、扣减与退款一致；退出不依赖其他应用合约；首次有效领取才触发提案奖励铸造；无效请求不会提前铸造。 |
| GroupAction | 验证构造参数为 Mint；行动配置、链群激活与配置快照；创建后的下一阶段开放加入；同一行动内成员只归属一个链群。 |
| GroupAction | 自有资产与 Provider 额度可在同一成员上混合；`ownAmount = 0` 且 `providerAmount > 0` 的 Provider-only 成员计入当前归属并满足 Group Chat 资格；退出一方关系不误删跨社区、跨行动的其他关系；最后一个关系退出后 `isGroupMember` 才为假。 |
| LP / GroupAction | `IActionParticipationIndexes` 的两个分页入口分别覆盖当前正余额行动与目标加入轮成员快照。当前正余额行动包含本轮无票的行动。LP 与 GroupAction 各自维护自己的索引，结果按社区和 Executor 隔离。GroupAction 查询不扫描链群、行动或成员全集。不同状态快照的调用（包括 `eth_call`）读取完整分页时固定同一区块。只有 `memberIdsByActionId` 可固定读取已结束的目标加入轮快照。标准分页、越界、`limit = 0`、swap-and-pop 顺序、无写入轮继承和未来加入轮错误符合参与及轮次规格。 |
| GroupAction | 参与索引的 Provider-only 与撤回边界。仅 Provider 投入的成员进入当前行动列表和目标轮成员快照。追加、部分自有撤回或 Provider 额度仍为正时不移除。最后余额归零时从当前集合和当前轮快照移除，旧轮快照保留。 |
| GroupAction | 混合来源 `exit` 先清自有账本并退款。退款 token 的只读回调仍读到 Provider 已投入余额，两条参与分页与群归属计数和该尚存余额一致。退款成功后先发 `GroupActionWithdrawn`。每个 Provider 来源只更新自身余额并发 `ProviderQuotaRestored`，逐来源恢复不改索引。全部来源恢复后如该行动与成员归零，移除其当前索引项并更新群归属计数，其他行动或社区关系不变，最后发 `GroupActionExited`。仅自有且归零时退款前完成索引与关系更新。Provider-only 不触发退款回调。普通自有 `withdraw` 每笔发一条金额事件，归零时再发退出事件。退款失败整笔回滚，已结束加入轮快照保持冻结。 |
| GroupAction | `removeProviderQuota` 按输入顺序写账并发已用额度的 `GroupActionWithdrawn` 与 `ProviderQuotaRemoved`，全部项写完后只做一次汇总退款。退款成功后仅为本批真正归零的成员按输入顺序发 `GroupActionExited`。重复项、任一项失败或汇总退款失败整笔回滚。`addProviderQuota` 与 `removeProviderQuota` 保留调用方自定的批次大小，调用者可按交易 gas 预算拆分，失败后缩小输入重试。 |
| LP / GroupAction | 默认 profile 与默认 compiler 的部署尺寸。`forge build --sizes` 使用 `foundry.toml` 的默认优化配置且不使用 `via_ir`。`LpExecutor` 与 `GroupActionExecutor` runtime 均不超过 24,576 字节，共享接口本身不增加 runtime bytecode。 |
| GroupAction | 五条 `joined*` 分页与两份按轮历史符合分页契约；当前参与关系按 `tokenAddress + actionId + groupId + memberId` 维护，无公共强制清理入口。 |
| GroupAction | 每轮唯一当选验证者，批次游标连续，全链群验证完成后冻结分数并记录 `generatedActionReward`。候选人退出后保留已有票和当选责任。本轮有票者结清后通过恢复入口沿用说明及票数，本轮零票者可重新入列并换用新说明。 |
| GroupAction | 首次有效成员领取时铸造整笔提案奖励；有效参与、验证和成员得分任一无效时不会消耗整笔奖励；成员级去重正确，成员激励 `burnAmount` 恒为 0。 |
| GroupService | 构造只接收 GroupAction Executor，并从其 `MINT_ADDRESS()` 派生 Mint 与其余依赖；不存在 `join`、`exit`、`ServiceJoined`、`ServiceExited` 或其他服务参与写入，但实现共享 `IActionParticipationView` 的三项只读查询。`joinTokenAddress` 等于服务绑定的 `actionTokenAddress`（来源社区代币）；来源 GroupAction 的非同代币参与资产只能从来源 Executor 的对应 token/action 查询。 |
| GroupService | 两个金额查询分别汇总来源社区全部 GroupAction 的激活质押与验证候选人质押，两类资金都使用服务的 `actionTokenAddress`。`joinedAmountByMemberId` 对同一 MemberNFT 兼任 owner 和验证者及跨多个来源行动的实际质押求和；当前来源加入轮读取最新余额，过去轮次保持轮末快照，键为 `phase - 1`。覆盖零票、落选、退出候选名单、逾期、修改说明、成功取回后移除全额（含销毁量），以及取回失败时保留全额。 |
| GroupService | owner、公共验证者、Provider 和合伙人资格完全由来源 GroupAction 的按轮结果与配置形成；参与金额查询不创建服务成员、加入、退出或 Group Chat 资格，也不改变候选人、投票、验证和奖励归档。没有独立加入动作的成员仍能按真实角色领取。 |
| GroupService | 首次有效角色领取才铸造服务提案奖励；来源分母、角色权重、逐项取整和错误优先级符合规格；Provider/合伙人平行 `sourceActionIds[]` 与 `groupIds[]` 必须等长，最多 32 项，超限回 `TooManyRewards(actual, 32)`，任一元素失败整批回滚；合伙人及 Provider 候选分页和批量领取可续跑。 |
| Provider 激励 | 来源追溯深度与服务比例数组覆盖 0 至 `MAX_PROVIDER_LAYERS` 层，拒绝超过层数上限或合计超过 100% 的配置。按加入期末归属计分，遇到缺失归属、循环、owner 或来源深度不足时由 owner 承接。每层分别取整，同一来源的多层份额合并领取。服务已铸造时按实际有预算的层分账，整轮 Provider 领取对零分母链群只读一次来源总额。 |
| 群聊集成 | GroupActionChatManager 只接受精确绑定的 GroupAction Executor、`Callback` 模式和已初始化的行动，其他情况统一回 `ActionNotExist`；Provider-only 成员和近期投票者可发言；重复激活回 `AlreadyManaged`；三个 Manager 的 Vote getter 与 Action Manager 的 Submit getter 必须与实际依赖一致。 |

## 自动检查

- `forge test` 或仓库提供的完整测试入口。
- ABI 与规格中的构造函数、事件、错误和查询名称对账。
- 活跃规格中对 `ActionTarget`、`ACTION_TARGET_ADDRESS`、`registerJoinState`、`clearJoinState`、`forceClearJoinState`、`mintActionReward`、`ActionRewardMinted` 的残留搜索。
- GroupService 活跃规格中对 `ServiceJoined`、`ServiceExited`、`AlreadyJoined`、`NotJoined` 的残留搜索。
- `git diff --check`。

## 当前测试矩阵

| 主题 | 测试 |
| --- | --- |
| 重复创建 | `action/test/LpExecutor.t.sol::testCreateRejectsDuplicateBeforeConfigValidation`、`GroupActionManager.t.sol::testOnProposalCreatedRejectsDuplicateBeforeConfigValidation`、`GroupServiceConstructor.t.sol::testOnProposalCreatedRejectsDuplicateBeforeConfigValidation` |
| 成员批量上限 | `action/test/MemberRewardBatchLimit.t.sol`：三个 Executor 的超限、鉴权先于尺寸、形状先于尺寸、4 项成功、对齐返回和 gas |
| 服务批量上限 | `action/test/GroupServiceProviderIncentives.t.sol`：Provider/Partner 平行数组不等长、32 项成功、33 项回滚、原子回滚与重试 |
| 多层 Provider 规模验收 | `GroupActionTenThousandMemberships.t.sol` 覆盖 10,000 个独立地址各参与 10 个行动，共 100,000 条参与记录。复用 Provider，混合 1、3 和 `MAX_PROVIDER_LAYERS` 层，核对逐项归属和四类角色实付。`GroupActionProviderIncentives.t.sol` 另用 20 名行动者和 140 个首次写入得分的 Provider 核对大批回滚和逐项重试。 |
| 按需读取与准备后续领 | `GroupServiceProviderIncentives.t.sol` 覆盖实际铸造后跳过零预算层、取整为零的错误分类、零分母链群只读一次。`GroupServiceClaimGas.t.sol` 覆盖 A、C 已领时准备扫描 A、B 后只支付 B，以及第二个服务提案复用来源统计。千行动用例验证缩小准备批次至 1 后可推进，部分和全部汇总均保持群主报价。 |
| GroupService 无加入面 | `action/test/GroupServiceEdgeCases.t.sol::testServiceHasNoJoinOrExitRegistrationSurface` |
| GroupService 来源错误 | `action/test/GroupServicePartners.t.sol::testSetPartnersRejectsUnknownSourceAction` |
| 参与索引与尺寸 | `action/test/LpParticipationIndexes.t.sol` 与 `action/test/GroupActionParticipationIndexes.t.sol` 覆盖当前与目标轮分页、Provider-only 移除、追加与部分撤回、跨行动关系、历史快照和社区隔离。默认 profile 另运行 `forge build --sizes` |
| 退款视图与额度事件 | `action/test/GroupActionParticipationIndexes.t.sol` 覆盖自有退款视图、混合来源退出、逐 Provider 恢复与索引清理时机、额度批次的汇总退款与退出顺序、退款失败回滚 |
| GroupAction 无成员激励销毁 | `action/test/GroupActionEvents.t.sol::testMemberRewardMintedEvent` 明确断言 `burnAmount = 0`；`GroupActionExecutor.t.sol::testFullRoundSettleMatchesFinalScore` 断言成功结算只增加 `minted` |
| Group Chat Manager getter | `group-chat/test/TypedManagers.t.sol` 的三个 `VOTE_ADDRESS()` 断言与 Action Manager `SUBMIT_ADDRESS()`；`DeployGroupChat.t.sol::testT193_managerExposesActualVoteAndSubmitBindings` |
| Group Chat 重复与 Provider-only | `TypedManagers.t.sol::testT110_tokenMainManagerStoresTokenAndCombinesEligibility`、`testT112_groupActionChatManagerStoresParamsAndUsesRecentVotes` 的 `AlreadyManaged` 断言；`testT113E_groupActionChatAllowsProviderOnlyParticipation` |

## 多层 Provider gas 对照

使用 `action` 提交 `f43580c` 的默认 Foundry 配置，对每个来源行动启用 `MAX_PROVIDER_LAYERS` 层追溯。对同一批来源行动，比较配置一层和配置全部层的两个服务提案。每次测量后恢复到领取前的状态。

| 来源行动 | 一层直接领取 | 全部层直接领取 | 一层准备后领取 | 全部层准备后领取 |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 458,606 | 682,158 | 294,929 | 336,833 |
| 1,000 | 17,488,250 | 37,408,763 | 1,068,394 | 1,608,129 |

千行动用例中，单行动准备测得 307,692 gas，循环中最大准备批次测得 4,560,610 gas。万人场景复用 Provider 链，100 人评分批次的测量只对应其夹具。大量不同 Provider 首次写分时，按估算 gas 缩小验证批次可继续评分。

## Provider 折扣后的验证 gas（`action` 提交 `a78308f`）

启用追溯深度 `MAX_PROVIDER_LAYERS` 后，逐层归集对每层 Provider 的自费参与量做上限折算，并把差额记入链群 owner 的同一层得分。夹具为 `action/test/stress/GroupActionProviderDiscountGas.t.sol`；上一节的领取数字钉在 `f43580c`，早于本改动，仅供对照。

| 场景 | 改造前 `ee49dc5` | 改造后 `a78308f` |
| --- | ---: | ---: |
| 100 成员 × 7 层，共享 7 个 Provider（ID 连续、无缓存冲突） | 5,557,464 | 6,418,573 |
| 同上，7 个 Provider 的 ID 同余（每趟撞同一缓存槽） | 5,557,464 | 7,145,173 |
| 700 个不同 Provider 的首轮 100 人评分 | 115,052,909 | 126,010,136 |

- 自费量缓存在前两行是承重的：旁路缓存后，共享 Provider 批次即超过 8,000,000 并失败。
- 独立 roster 共 800 行（100 个行动者 + 700 个 Provider），按每批 6 行、每笔 8,000,000 上限，需要 **134 笔**提交结清整轮，单笔峰值 7,823,462，总计 217,915,383。`testDistinctRosterSettlesTheWholeRoundWithinTheBudget` 对该结论有硬断言；碰撞 roster 另有硬门禁 `testGasSharedProvidersWithCollidingIdsStayWithinBudget`。验证窗口是否够用需按实际 roster 计算。
- 部署字节码余量：`GroupActionExecutor` 24,491 / 24,576（85 B），`GroupActionVerify` 24,333（243 B），`GroupActionJoin` 20,726（3,850 B）。
