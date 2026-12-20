# LOVE20BSC 领域上下文

协议的公开说明和正式术语见 [LOVE20BSC 协议文档](https://github.com/LOVE20BSC/docs/blob/main/index.md)和[术语表](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md)（本地 `../docs/`）。本文件补充跨仓库领域关系，行为细节查各代码仓的[当前开发规格](docs/specification-structure.md)，迁移票据用于查决策过程和证据。

## 参与主体

- **MemberNFT**：BSC 版统一的业务参与主体。`memberId` 是主体身份，钱包地址只是当前控制者或交易调用者；除明确的技术性特殊情况外，业务不以裸地址作为主体。
- **成员与治理状态**：治理质押、解锁状态和治理权归属于 `memberId`。转移 MemberNFT 只改变当前控制者，不改变主体身份、历史记录或既有归属。
- **链群主体**：链群使用 MemberNFT 作为主体，以 `groupId` 作为业务标识；不存在第二套 GroupNFT 身份。链群主指该链群 MemberNFT，不是钱包地址。
- **质押类型**：流动性质押产生治理权；加速质押不单独产生治理资格，只参与治理激励分配。两类质押可以同时存在，并共享解锁生命周期。
- **历史与铸造激励**：按 `memberId` 记录的未铸造治理激励，只能由当前 `MemberNFT` 持有人触发铸造；Proposal/行动激励由 Proposal 绑定的 Executor 按授权流程铸造。NFT 转移不回写历史投票、快照、已结算激励或事件。

## 质押与发射

- **治理质押账本**：BSC 版不使用独立的 SL/ST 质押凭证；质押份额和可赎回状态属于核心 `Stake` 账本。
- **治理权与治理票**。治理权等于尚未申请解锁的流动性质押份额乘以承诺解锁期的阶段数。`Stake.govPower` 查询成员治理权，`Stake.totalGovPower` 查询社区总治理权。申请解锁时扣除治理权，流动性质押份额保留到撤出。成员每次投票时，本轮累计投出的治理票数以当时的治理权为上限。已投票数由 Vote 记录，治理权后续变化时票数照原值结算。
- **统一解锁**：流动性质押和加速质押不能分别解锁；等待期按底层 `Phase`（阶段）理解，不使用上层业务 `Round` 计数。
- **放弃质押**。身份 NFT 持有人可放弃尚未申请解锁的质押，放弃的资产无法取回。两类质押并存时须先放弃加速质押，销毁相应的社区代币，治理权不变。放弃流动性质押后，治理权归零，对应的流动性凭证转为社区费用。[质押规格](https://love20bsc.github.io/core/specs/04-stake.html#放弃质押)
- **质押融合**：按 `tokenAddress` 社区隔离；来源 MemberNFT 在当前治理 Round 已推举或投票后不能再融合，上一 Round 的使用不影响下一 Round；已发生的治理、投票和激励历史仍归原 `memberId`。
- **发射次数**：发射权直接记录在 `tokenAddress + memberId` 的 `launchCount` 账本中，并保留未消耗的累计发射额度 `launchCredit`；每次治理激励实际铸造后，按本次铸造前剩余供应量计算并向上取整阈值，达到完整阈值就增加整数次数并扣除对应额度，余数继续累计。每个代币社区累计最多 `X` 次，达到上限后不再新增次数，发射时消耗次数。`X` 为协议初始化的每社区上限。
- **发射次数融合**：同一代币社区内，源 MemberNFT 可向目标 MemberNFT 原子转移部分整数次数；调用者只需控制来源 MemberNFT，不要求控制目标 MemberNFT，且不能跨社区或回写历史发射记录。它与质押融合是两个独立操作。
- **发射分配**：发射者必须指定非零的首批代币 `distributor`；中心化或去中心化只描述 `distributor` 后续分配方式，不是发射调用权限。零地址不表示销毁或丢弃。

## Phase 与 Round

用词见[阶段与轮次词条](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md#phase)。共同的阶段与治理轮规则见 [Core 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/03-phase.md)，行动轮次的阶段安排见 [Action 规格](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)。

## Proposal 与 Executor

- **Proposal（提案）** 由 `Submit` 创建和推举，由 `Vote` 表决，由 `Mint` 铸造提案激励。创建者提供标题、正文、`executor`、`executorMode` 和独立的 `creationData`。作者以 `memberId` 标识，创建轮通过 `Submit.proposalCreatedRound` 查询。[推举规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/05-submit.md)
- **Proposal Executor（提案执行地址）**：Proposal 创建时指定的地址，也是该 Proposal 奖励铸造的授权地址。它是统一的授权角色，不意味着所有 Executor 共享同一套业务接口。
- **NoCallback Executor**：只作为提案奖励的授权铸造地址，不接收 Core 回调。该地址可以是普通地址；用户指定该地址时不要求在链上有代码，也不要求它通过链上规则证明与提案主题相关。
- **Callback Executor**：必须是合约，并由它接收创建、推举和投票回调，处理提案对应应用的业务状态。Core 只保证投票门槛和奖励结算，不保证回调提案已经完成业务执行。
- **行动 Executor**：Action 应用自己部署和维护的提案执行地址，负责该应用的参与、验证、资产、退出和行动激励分配。每个 Executor 可以有不同的生命周期和接口，不能假定它们共享统一成员表、统一 `join` 或统一退出。
- **链群激活与成员关系**。共享 `GroupManager` 托管激活质押并记录激活状态。共享 `GroupMemberRelation` 按 `groupId + memberId` 记录直接上游，成员关系首次建立后保持不变。使用同一关系合约的行动可沿用该关系。[链群成员关系](https://github.com/LOVE20BSC/action/blob/main/docs/specs/04-group-member-relation.md)
- **链群当前参与**。链群行动执行器汇总自己服务的各社区、行动与成员之间的有效参与关系。仅用资助额度加入的成员也计入。群聊可通过对应执行器的 `isGroupMember(groupId, memberId)` 检查当前参与。当前参与与链群成员关系分别记录。[链群行动规格](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md)
- **链群服务的两个社区**。服务激励以提案社区的代币铸造，贡献和治理权取自行动社区。行动社区可以是提案社区自身，也可以是同一发射合约登记的其他社区。
- **链群服务角色**。链群行动执行器记录贡献。链群服务执行器读取贡献，结合服务提案配置和链群主设置的合伙人分账比例，计算公共验证者、链群主、代币提供者和合伙人的激励。链群服务没有独立加入或参与量。[链群服务规格](https://love20bsc.github.io/action/specs/06-group-service-executor.html)
- **proposalId 与 actionId**：`proposalId` 是所有 Proposal 的统一 ID；只有部分行动类 Proposal 使用 `actionId` 作为业务别名，二者数值完全相同，`actionId` 是 `proposalId` 的子集，不创建第二个 ID。
- **回调数据** 由 Callback Executor 定义业务格式。创建、推举和投票分别传入自己的数据，首次推举也使用本次推举提供的数据。[Core 回调约定](https://github.com/LOVE20BSC/core/blob/main/docs/specs/01-common-rules.md#executor-与同步回调) · [Action 执行器共同规则](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)

## 架构与仓库关系

- **核心治理层**：`core` 提供 `Stake`、`Submit`、`Vote`、`Mint`、`MemberNFT`、`Phase` 和基础子币发射能力（包括发射次数账本、次数融合/消耗和子币创建）等通用能力。核心治理激励不依赖具体提案扩展的业务结果。
- **提案扩展层**。`action` 维护 LP、GroupAction 和 GroupService 三类内置 Executor，以及共享的 `GroupManager` 和 `GroupMemberRelation`。其他应用通过 Core 的 Proposal Executor 接口接入。
- **发射分配层**：公平发射后的复杂分配机制本阶段不创建 `launch` 代码库；未来需求明确后再作为独立扩展建立，不影响 `core` 的发射基础能力。
- **群聊边界**。代表成员身份发言和管理时检查 NFT 当前持有人。四个 Manager 分别创建代币社区主群（`tm`）、社区治理群（`tg`）、行动主群（`am`）与行动治理群（`ag`），共同构成去中心化自治群聊。两个行动 Manager 在激活 action 时从该提案的 `proposalExecutor` 解析并记录 executor。`am` 接受近期投票者或当前参与者，`ag` 只接受近期投票者。[自治群聊规格](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/04-autonomous-chat-managers.md)
- **配套仓库**。`compatibility` 复核外部 DEX 依赖，`anvil` 编排本地集成，`interface-dev` 维护前端源码并向发布仓同步。各仓的职责与依赖见[仓库清单](docs/repositories.md)。
