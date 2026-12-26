# Action 生命周期：当前实现行为草稿

> **2026-12-16 后续决定**：LP 行动的治理权上限改为按第 N+1 阶段末（加入阶段末）治理权快照计算，不再按结算时当前治理权。本文其余内容仍锚定下列历史基线；当前规则见 [LP Executor 开发规格](../../../../action/docs/specs/02-lp-executor.md)。

> **总览已由设计者确认。** 本文依据 `LOVE20BSC/action` 提交 `917c4e364e190188bca67786ec4799a29b393f41` 的 Solidity 源码、Core 子模块接口与测试。模块核验结论见[规格差异对照](action-specification-diff-review.md)。

## 一句话概括

Action 为 Core 的 Callback Proposal 提供三类内置 Executor：LP、GroupAction 和 GroupService。LP 记录流动性凭证参与并按时间权重结算；GroupAction 由链群组织参与、由当选验证者提交成员得分并记录参与及 Provider 归属贡献；GroupService 读取已验证的 GroupAction 结果，按自身规则计算和结算公共验证者、链群 owner、Partner 与 Provider 的激励。

## Proposal 与行动的绑定

Core 创建 Proposal 时确定 Executor、回调模式和创建数据。内置 Executor 通过 Core Submit 的创建回调读取创建数据，以 `proposalId` 作为 `actionId` 保存本行动配置；GroupAction 与 GroupService 会拒绝不符合其创建参数规则的数据。Proposal 的投票回调由 Vote 调用：LP 与 GroupService 都要求投票数据为空；GroupAction 则可从投票数据读取验证者候选人编号并累计该候选人的当轮票数。内置行动依赖 Callback 模式；本仓不维护 Executor 白名单，其他 Executor 的规则不由本稿描述。

## 阶段与业务轮

行动共享 Core 的 `Phase`，但业务轮次相对阶段错开。按一个投票轮 `N` 观察：

| 行动 | 当前实现中的主要时间线 |
| --- | --- |
| LP | `N` 投票；`N+1` 加入；`N+2` 起结算 |
| GroupAction | `N` 投票并选验证者；`N+1` 加入；`N+2` 验证；`N+3` 起结算 |
| GroupService | 不单独接受成员加入或验证；在来源 GroupAction 验证完成后读取结果，`N+3` 起结算 |

具体可查询窗口和轮次边界以 `ActionRoundAxis`、`GroupActionRoundAxis` 与 `RewardRoundWindow` 的当前实现为准；表格是生命周期概览，不替代模块规格。

## LP 行动

LP 提案创建时固定参与凭证地址、治理权乘数和最低治理权比例。凭证必须是指定 AMM Factory 登记的交易对。行动开放后，成员 NFT 当前持有人可存入凭证，每轮可追加、部分提取或全部退出。合约按加入时间折算轮内扣减，再按该轮有效参与量占比计算理论激励。启用上限时，按结算时的治理权占比和乘数封顶，超额销毁。每个成员在同一行动每轮只能结算一次。

## GroupAction 行动

GroupAction Proposal 创建时固定参与资产、最大参与量比例、链群激活质押、治理权门槛、验证者质押与惩罚参数、验证信息字段及 Provider 追溯深度。链群 owner 通过共享 `GroupManager` 激活行动并提交链群配置；激活质押由 GroupManager 托管。链群配置可在行动存续期间由 owner 按规则更新。

成员在加入轮选择一个链群，按行动要求提交验证信息。自有参与量和已使用的 Provider 额度共同计入行动的单人上限。在同一行动中，成员须先退出当前链群才能换群。`GroupMemberRelation` 按链群和成员身份记录首次上游关系，跨行动和社区沿用，退出后仍然保留。

每轮投票可通过 Executor 投票数据选出一位验证者。验证候选人需满足治理资格，并按行动参数提供质押；当选者在验证窗口内按链群成员顺序分批提交各成员的原始得分。合约将原始得分与该成员在本轮的参与金额相乘形成加权得分，并据此记录行动总分及 Provider 归属分数。链群全部成员完成得分验证后，该链群验证完成；所有需要验证的链群完成后，该行动轮验证完成。未完成的验证职责会影响候选人后续参选和质押退出资格；失职按已记录的近期职责计算质押惩罚。

GroupAction 按成员加权得分占全行动总分的比例计算成员激励，同时为 GroupService 记录来源行动激励、链群贡献和各层 Provider 贡献。各服务提案可以对同一组贡献采用不同的分配比例。

## GroupService 行动

GroupService Proposal 创建时指定来源行动代币、治理权倍率、公共验证者比例和 Provider 分层比例。来源代币可以是当前社区代币，或其父币为当前社区代币的子币；来源结果来自 GroupAction。GroupService 本身不接受成员参与资产，也不执行独立的成果验证，而是在来源 GroupAction 验证结果可用后计算服务轮份额。

公共验证者按其验证的来源行动激励占比分配。各链群的预算经治理权封顶后，按层计算 Provider 份额。合伙人（Partner）按来源行动分享群主的分账基数，其中包括归属于群主的 Provider 部分。各角色可按身份铸造，Partner 和外部 Provider 也可指定来源明细铸造。

## 身份、授权与结算

成员级写操作由对应 MemberNFT 当前持有人调用，身份转让后由新持有人操作。链群 NFT 当前持有人通过 GroupManager 激活或停用链群。Executor 的提案创建和投票回调分别由 Core Submit 和 Vote 调用。铸造由对应身份的当前持有人主动发起。

首笔有效结算时，Core Mint 将该轮整笔提案激励铸造给 Executor。Executor 按规则向当前持有人转账并执行适用的销毁。详见 [LP](action-lp-behavior.md)、[GroupAction](action-group-action-behavior.md) 和 [GroupService](action-group-service-behavior.md)。
