# Action 旧规格与确认行为对照

> **2026-12-16 后续决定**：LP 行动的治理权上限改为按第 N+1 阶段末（加入阶段末）治理权快照计算，取代本文“结算时治理权封顶”的当时对照结论；当前规则见 [LP Executor 开发规格](../../../../action/docs/specs/02-lp-executor.md)。

2026-12-14 核对了 `action` 的 `917c4e364e190188bca67786ec4799a29b393f41`，其中 `lib/core` 固定在 `b544b11`。原规格入口引用 `56a8e09`，两个提交之间的 `src/` 和 `test/` 没有变化。本记录区分设计问题、文稿更正和正式规格的组织建议。

## 已确认的设计决定 · 后续资助资格

修订前的[术语表](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md#provider)和[行动说明](https://github.com/LOVE20BSC/docs/blob/main/extensions/action/index.md)要求资助者是群主或在本群已有首次归属的身份。合约和旧规格 `03-participation.md` 只在受资助者尚无本群归属时要求这一资格。

| 受资助成员在本群的状态 | 谁可以提供额度 | 使用额度对首次归属的影响 |
| --- | --- | --- |
| 从未建立归属 | 群主或已有本群归属的身份 | 若首次成功加入使用这笔额度，提供者成为直接上游 |
| 已建立归属，包括退出后重新加入 | 也允许从未加入本群的身份资助 | 保留原上游，后续资助本身不产生新的上游贡献 |

两种情形都要求链群已在该行动激活。不得给自己或群主授额。授额和实际使用额度是两个操作。

**设计者确认保留当前实现。** 首次归属决定后续贡献沿哪条关系计算。关系确定后，其他成员可帮助行动者继续参与，同时原有关系保持稳定。已同步修订公开说明、术语表和行动指南。重新运行 `GroupActionProviderQuotaGate.t.sol`，18 项测试通过。

依据为 `GroupActionJoin._addProviderQuota`、`_join`、`GroupMemberRelation.hasRelation` 和 `GroupActionProviderQuotaGate.t.sol` 中的 `testFirstAttributionNeedsAProviderThatHasJoinedTheGroup`、`testExistingRecipientAttributionLetsNewFunderTopUpQuotaWithoutJoining`。

## 需要更正的文稿

| 位置 | 核验结果 | 依据 |
| --- | --- | --- |
| GroupAction 行为稿的“行动总参与上限” | 比例公式计算每个成员的上限。比较值是该成员已有自有参与量、已用资助额度与本次增量之和。链群容量另算。 | `GroupActionManager._maxJoinAmount`、`GroupActionJoin._checkGroupConstraints`、`GroupActionEdgeCases.t.sol` |
| 旧 `05-group-action-executor.md` 的“链群 owner 的聚合份额由其成员最终激励之和得到” | 链群贡献按全群得分之和折算一次。成员分别计算自己的激励。群主实际服务激励还需按服务提案另算。 | `GroupActionStorage.generatedActionRewardByGroupId`、`GroupActionRewards._mintMemberReward` |
| 生命周期稿的首次上游归属 | 关系以链群和成员身份为键，同一群跨行动、跨社区沿用。成员在同一行动退出后可以换群。 | `GroupMemberRelation`、`GroupActionIndexes.t.sol` |
| GroupAction 行为稿的“失职阻止退出” | 可退出候选名单，已有职责保留。待履职会阻止取回质押。失职会阻止继续获得新票，结算时按失职次数扣罚。 | `GroupActionVerify.exitVerifierCandidate`、`_recentDuties`、`_checkAcceptingVotes`、`GroupActionVerifyFlow.t.sol` |
| GroupService 行为稿中的“代币树” | 每个服务提案只指定一个来源社区。可选本社区或直接子币，按 Launch 的直接父币记录核对。 | `GroupServiceExecutor.onProposalCreated`、`GroupServiceConstructor.t.sol` |

## 影响经济结果的核验

### 成员激励和链群贡献各自在何时取整

`GroupActionExecutor.t.sol` 的 `testFullRoundSettleMatchesFinalScore` 中，唯一链群的两名成员分别投入 100 和 150，原始得分为 100 和 60，加权得分之比是 10∶9。提案激励为 `1000 × 10^18` 个最小单位，记作 `A`。

| 统计对象 | 计算结果 |
| --- | --- |
| 两名成员合计 | `floor(A × 10 / 19) + floor(A × 9 / 19) = A − 1` |
| 该链群的来源贡献 | `floor(A × 19 / 19) = A` |

这一个最小单位的差异来自取整。链群来源贡献只用于计算服务激励权重。整项行动完成验证、总分和提案激励均为正时即登记，成员无需先铸造。部分验证、总分为零、个人得分为零或个人金额取整为零时，该成员不能结算。

### 四类服务激励的取整

[四角色计算与完整例子](action-group-service-behavior.md)已确认。公共验证者与各链群分别按同一个来源总量计算，均在算出各自金额时向下取整。治理权封顶只作用于链群预算。外部 Provider 逐来源行动、逐层折算。Partner 的分账基数按行动计算，包含该行动归属于群主的 Provider 部分。群主按层汇总跨行动贡献后折算，再扣除各 Partner 的应得金额。

以下两例均以最小单位计。服务激励为 12，公共验证者比例 50%，一个链群有两项等权来源行动，治理权封顶关闭。链群预算 6 中，Provider 层预算和非 Provider 预算各 3。两项行动均设置 100% Partner 分账。

| Provider 归属 | 公共验证者 | 外部 Provider | Partner | 群主 | Executor 尾差 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 全部归群主 | 6 | 0 | 4 | 2 | 0 |
| 全部归同一个外部 Provider | 6 | 2 | 2 | 1 | 1 |

第一例每项分账基数为 `floor(3/2) + floor(3/2) = 2`，群主保留 `6 − 4 = 2`。第二例外部 Provider 在两项行动各得 1，剩下的 1 留在 Executor。Partner 只能分享非 Provider 预算，每项得 1，群主保留 `3 − 2 = 1`。第一例按公式列出验证者可铸造额，测试实际结算了群主与 Partner。第二例测试覆盖全部角色及剩余余额。

依据为 `GroupServiceMemberRewards._groupOwnerProviderReward`、`_actionPartnershipBudget`、`_ownerRewardAfterDistribution`，以及 `GroupServiceProviderIncentives.t.sol` 的 `testOwnerAsSoleProviderUsesRoundedPartnershipBudgets` 和 `testRoundMarketRoundingLeavesDustAfterOwnerProviderAndPartnersClaim`。

### 身份、配置和结算时点

- **身份转让**。四类角色的结算入口都要求对应 MemberNFT 的当前持有人调用。历史份额随身份转移，已结算记录保留。`ExecutorBase.onlyMemberOwner` 和各角色入口证明授权范围，`testHistoricalPartnerRewardFollowsTheCurrentNFTHolder` 直接覆盖 Partner 的转让场景。
- **历史配置**。同一个 GroupService Executor 内，按来源社区、行动和链群共用 Partner 表。写入当前验证轮，同轮覆盖，空缺轮继承最近有效配置，清空后继承空表。每群每来源社区最多同时配置 16 项行动，每项最多 8 名 Partner。`GroupServicePartners.t.sol` 验证了同轮更新、清空、历史查询和跨提案复用。
- **结算顺序**。同源服务提案各自计算预算。首次有效结算按 Core Mint 实际铸造额分配。汇总结算跳过已结算项，明确指定来源时重复项会使整批回滚。只有群主结算执行封顶差额销毁，纯销毁也可完成结算。见 `GroupServiceShareBudgetRefresh.t.sol`、`GroupServiceEvents.t.sol`、`GroupServiceProviderRewardPages.t.sol`。

## 正式规格的组织建议

沿用 Core 的双入口，按流程阅读或从合约名查找。总览说明提案绑定、轮次与三个 Executor 的职责。共同规则统一说明身份、快照、批量原子性和铸造。分别为 `LpExecutor`、`GroupManager`、`GroupMemberRelation`、`GroupActionExecutor`、`GroupServiceExecutor` 提供可定位的规格。链群行动按参与和验证分节，四角色公式只在链群服务中维护。

LP 的首次加入门槛、按时间扣减、结算时治理权封顶和销毁与确认稿一致。保留影响金额与互操作的约束，统一使用“激励”和“铸造”。完整 ABI 链接接口。测试矩阵与历史审查材料不复制进规格。替换 `08-testing.md` 前核对跨仓验收要求和 `matt-gov` 中的引用，迁移时同步检查旧路径和章节锚点。

本轮仅核验上述范围。执行 `forge test --offline --match-path 'test/Group{Action,Service}*.t.sol'`，29 个测试套件共 371 项通过，0 失败，0 跳过。
