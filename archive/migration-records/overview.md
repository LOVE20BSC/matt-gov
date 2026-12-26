# LOVE20BSC 协议概览

LOVE20 是基于可验证共识行动的社群铸币协议。它通过 MemberNFT 统一身份、治理投票分配 Proposal 激励，并由不同 Executor 处理 LP、GroupAction 和 GroupService 行动。

## 协议分层

| 层 | 负责内容 |
| --- | --- |
| Token Tree | WETH → 首个 LOVE20 代币 → 子币 |
| Core | MemberNFT、Stake、Phase、Submit、Vote、Mint、Launch |
| Action | LP、GroupAction、GroupService 三类 Executor，以及共享链群激活和首次上游关系 |
| Group Chat | 群聊配置、消息、资格和成员管理 |

具体规则只看对应模块规格；本文件不定义 ABI、默认参数或新的边界。

## 四个核心概念

- **MemberNFT**：业务状态绑定 `memberId`；NFT 转移改变控制者，不改写历史，未结算权益由新持有人操作。
- **Phase / Round**：Phase 是无业务语义的时钟刻度（阶段）；Core 将 Phase N 解释为治理 Round N，Action 各 Executor 按自身规格固定映射阶段。具体映射见 [Core Phase](https://github.com/LOVE20BSC/core/blob/main/docs/specs/03-phase.md) 和 [Action 阶段](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)。
- **Governance Reward / Proposal Reward**：每个社区每轮的首笔正数投票触发 Mint 预留并冻结本轮治理池和 Proposal 池；轮末按最终票数结算，未达标 Proposal 的份额按 Core 规则释放。
- **Action / Group Chat**：Action 负责可验证的链上行动；Group Chat 只负责沟通、资格和消息索引，不持有行动资产。

## 最小流程

1. `Launch` 构造函数创建首币，将首批代币交给部署时指定的分发方。标准部署使用 Core 的 `AirdropDistributor`。[空投分发规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md) · [公平发射历史](https://github.com/LOVE20BSC/docs/blob/main/core/fair-launch.md)
2. 用户空投铸造或取得首币后铸造 MemberNFT。
3. MemberNFT 持有人质押、创建/推举 Proposal 并投票。
4. 每轮首笔正数投票时，Vote 同笔触发 Mint 预留并冻结两池。Round 结束后，成员或 Proposal Executor 按冻结结果结算激励。
5. 每个 Action Executor 按自己的规则开放参与、验证和行动激励结算。
6. Group Chat 使用 MemberNFT 身份发言，资格和黑名单由规则模块判断。

## 入口

- [Core](https://github.com/LOVE20BSC/core/blob/main/docs/specs/README.md)
- [Action](https://github.com/LOVE20BSC/action/blob/main/docs/specs/README.md)
- [Group Chat](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/README.md)
- [Compatibility 当前规格](https://github.com/LOVE20BSC/compatibility/blob/main/SPEC.md)
- [组织上下文](../../CONTEXT.md)
- [组织验收](../../docs/acceptance.md)
- [规格撰写指南](../../docs/specification-structure.md#撰写规格)
- [文档审查指南](../../docs/acceptance.md#规格评审)

历史差异见 `CHANGES-*.md`；历史票据不是当前规范。
