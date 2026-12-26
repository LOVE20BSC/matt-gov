# Core 迁移变更清单

> 2026-12-21 解锁条件更新。`unstake` 不再要求该身份本轮未使用治理权；本轮已推举提案或投票的身份也可以申请解锁。下文「解锁要求本轮未使用质押权」的记载不再适用于当前实现，当前规则以 Core 规格《解锁与提取》为准。

> 2026-12-16 空投配置更新。历史记录中的 `GENESIS_AIRDROP_CLAIM_DELAY_ROUNDS` 已由 `GENESIS_AIRDROP_CLAIMABLE_FROM_ROUND` 取代。子币回调的第二个字段也改为绝对起始轮。可通过 `claimableFromRound(tokenAddress)` 查询。

> 架构状态更新于 2026-12-10。本文中的 `target`、`targetMode` 与 ActionTarget 描述保留迁移当时的命名和流程。当前 Proposal 使用 `executor` 与 `executorMode`，边界见 [ADR-007](../../docs/adr/007-direct-proposal-executor.md) 与[当前 Core 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/README.md)。

> 本文记录迁移当时的新旧对照。2026-10-30 命名标准落地后，「新」列的标识符与 selector 已变化，当前 ABI 以各仓 `src/interfaces/` 为准。同批事件字段：`RewardPrepared.eligibleProposalVotes` → `eligibleProposalVoteAmount`、`VoteCast.votes` → `voteAmount`；`Vote.votedProposalIdsByMemberId` 保留原名并返回 `(proposalIds, voteAmounts, totalCount)`（selector 不变，返回项由 2 变 3）。

本文档列出 BSC Core 相对于 LOVE20TKM 旧协议的所有变更。保留项直接引用旧代码位置，避免重复描述。

## 首币 distributor 改为本仓 AirdropDistributor（2026-11-12）

首币的 `distributor` 由「外部部署的旧 Burn `Airdrop`」改为本仓库的 `core/src/distributor/AirdropDistributor.sol`。本文第 7 节「首个代币部署」与文末勾选清单里的「发送首批代币到 Airdrop」「首币固定使用 Airdrop」「首个代币通过 Airdrop 合约分发」是**迁移当时**的记录，保留原貌不回写；当前口径以本节与 [AirdropDistributor 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md) 为准。决策全文见 [ADR](../../docs/adr/2026-11-12-genesis-distributor-becomes-airdrop-distributor.md)。

**范围为 ABI 与部署形态，不改首币的创建路径**：首币仍由 `Launch` 构造函数创建、仍固定 `NoCallback`（构造函数不调回调），首批供应仍直接铸给 `distributor`。

| 项 | 迁移当时 | 现在 |
| --- | --- | --- |
| 首币 `distributor` 来源 | 旧 `LOVE20TKM/burn` 的 `Airdrop.sol`，活动结束后单独部署 | 本仓库 `core/src/distributor/AirdropDistributor.sol` |
| 首币配置写入 | 外部合约部署时传入 | `AirdropDistributor` 构造函数内完成，无需 `Launch` 回调 |
| 份额分母 | `totalShare` 构造参数，只校验 `0 < totalShare <= 1e18` | `TOTAL_SHARE` 编译期常量 `1e18`，不可配置 |
| 份额总和 | 只校验 `Σ <= 1e18`（上限） | 链下生成器归一化到 `Σ == 1e18`（恒等） |
| 部署顺序 | `Phase → Launch → …` | `Phase → AirdropDistributor → Launch → …`（后续各合约 nonce 偏移 +1） |
| 领取分页查询 | 无 | `airdropInfos(offset, limit, reverse)` |

新增 `core/src/distributor/AirdropDistributor.sol` 与 `core/src/interfaces/distributor/IAirdropDistributor.sol`；`ILaunchDistributor.sol` 迁入 `src/interfaces/distributor/`。错误按 local-first 在本模块 `IAirdropDistributorErrors` 声明，配置使用绝对起始轮并拒绝早于当前轮的值，事件在 `IAirdropDistributorEvents` 声明，归入事件规范新增的 `core.distributor` 族。

### 份额归一化到精确 1e18

「配满 100%」由三段独立事实串成，缺一段都不成立：

1. 链下生成器 `normalizeShares()`：`normalized[i] = floor(shares[i] × 1e18 ÷ rawTotal)`，把 `1e18 − Σnormalized` 的尾差补给本批份额最大的地址（并列取索引最小者）。`floor` 只丢尘埃，尾差不超过 `地址数 − 1` wei，补给后 `Σ == 1e18` 精确相等。
2. 链下 `_build()` 断言 `Σnormalized == 1e18` 且每个 `normalized[i] > 0`；归一化在**叶子构建之前**完成，叶子哈希、快照 JSON 份额与 Merkle Root 三者基于同一份数组。
3. 链上 `TOTAL_SHARE` 是编译期 `constant`，不进构造函数、不是部署参数，发射者与部署脚本都无法传入错误分母。

只做到 `Σ <= 1e18` 不够：`1e18 − Σ` 的差额会永久留在合约里，任何地址都领不到，而链上没有任何手段发现。旧 Burn 生成器正是上限校验，故同批修改其链下工具（只改快照脚本与文档，不改其生产合约）。归一化改变快照生成规则：历史快照若不满足 `Σ == 1e18`，`ValidateAirdropSnapshot` 会拒绝。

### 零份额的链上链下双层拒绝

归一化用 `floor`，极小份额可能被截断为 `0`。若树中存在零份额叶子且链上不做显式拒绝，该地址会走到「证明通过 → `amount == 0` → 置领取标记 → 转出 0 代币」，即**领取成功却什么也没拿到，并永久失去该批资格**。两层同时拒绝：

- **链下**：`_build()` 对 `normalized[i] == 0` 直接 revert，不产出含零份额叶子的快照。
- **链上**：`claim` 第 5 步显式 `if (share == 0) revert InvalidProof();`，位置在 `ShareExceedsRemaining` 与 merkle 校验之前。链上不依赖链下保证——树可能是发射者自行构造的。不新增 `ZeroShare` 之类的 selector，与 merkle 失败共用 `InvalidProof()`。

`claim` 的校验顺序固定为 存在性 → 状态 → 参数 → 账本 → 资格 → 外部，共 6 层判定、12 步执行；无 `only*` modifier，`claimer` 取自 `msg.sender`，只能给自己领。第 8 步算出的 `amount` 不做零值检查：`TOTAL_SHARE = 1e18`、`share >= 1`（由第 5 步保证）、`LAUNCH_AMOUNT >= 1e18` 且 `claim` 维持 `balanceOf(this) >= remainingShare`，故 `amount >= 1`。`LAUNCH_AMOUNT >= TOTAL_SHARE` 因此成为承重约束，由部署脚本在广播前校验。

### launch 仓库仍不创建

独立 `launch` 仓库本阶段仍不创建，[仓库清单](../../docs/repositories.md) 的分阶段结论不变。`AirdropDistributor` 归 `core`：它与 `Launch` 的发射流程共用同一次回调与同一条非零 distributor 校验，`Launch` 是它唯一的配置来源，为单个合约新建代码库会引入跨仓依赖与双份 CI。

### 同步范围

`core` 的 `src/distributor/`、`src/interfaces/distributor/`、`src/Launch.sol` 的 import、`script/deploy/`（地址预测偏移整体 +1、新增 `GENESIS_AIRDROP_MERKLE_ROOT` 与 `GENESIS_AIRDROP_CLAIM_DELAY_ROUNDS`、删除 `DISTRIBUTOR_ADDRESS`、`LAUNCH_AMOUNT >= TOTAL_SHARE` 的广播前校验）、`script/network/*/core.params`、`21_check.sh`、`31_verify.sh`、部署 `README.md`、事件基线 `script/events/`；`matt-gov` 的 `docs/specs/core/08-launch.md`、新规格 `docs/specs/core/10-airdrop-distributor.md`、`docs/specs/core/01-common-rules.md`（构造函数可发业务事件的第二处例外）、`docs/event-standards.md`（`core.distributor` 族与对象模型）、`docs/repositories.md`、`docs/review-guide.md`、`docs/acceptance.md`、本文件；旧 `LOVE20TKM/burn` 只改链下快照工具与 `docs/airdrop-design.md`，不改其生产合约。

首币地址由部署脚本按 `computeCreateAddress(launchAddress, 1)` 预测，并在 `Launch` 部署后核对。本文第 7 节的「发送首批代币到 Airdrop」等表述与本文档开头「迁移当时的新旧对照」声明一致，属于历史记录。

## 依赖构造函数注入（DEP-01，2026-11-07）

六个 core 合约（`Launch`、`MemberNFT`、`Stake`、`Submit`、`Vote`、`Mint`）的 `init` 入口改为构造函数；`initialized` 状态与 `AlreadyInitialized()` 删除。`Mint` 新增 `phaseAddress` 首参，不再从 `Vote.PHASE_ADDRESS()` 派生。`LOVE20Token` 构造函数删除 `minter`/`parentTokenAddress` 的 `code.length` 校验，`DependencyNotContract(address)` 随之从接口、错误注册表和测试中删除。

部署顺序固定为 `Phase → Launch → MemberNFT → Stake → Submit → Vote → Mint`：首币仍由 `Launch` 构造函数创建（`Launch` 自身唯一的 CREATE；对第三方 `factory` 的 `getPair`/`createPair` 调用属允许例外），`MemberNFT` 的首币地址取自已部署的 `Launch.FIRST_TOKEN_ADDRESS()`；`MemberNFT`、`Vote`、`Mint` 三处前向引用由部署脚本按部署者 nonce 预测（+2 / +5 / +6），并在对应合约部署后立即核对，同时核对 `Stake.VOTE_ADDRESS()` 交叉指针。

构造函数硬约定：只保存传入地址与配置，不调用同代码仓库、同批部署合约的任何 getter 或函数；`Launch` 对已部署第三方 `factory.getPair`/`createPair` 是唯一例外。依赖代码与静态参数改由 `DeployCore` 广播前/部署后校验及 `21_check.sh` 复核。`ActionTarget` 的 `init` 与 `action`/`group-chat` 不在本批。

## 加速激励改版：入口限量，取消输出溢出（2026-11-06）

加速激励的反资本约束从「输出侧截断」改为「质押入口限量」。旧口径在 `Mint` 内按 `voteReward × MAX_GOV_BOOST_REWARD_MULTIPLIER` 截断，超出部分记为 `burnReward` 并销毁；新口径在 `Stake` 存入加速本金时只校验单人上限，`Mint` 按理论份额全额铸出，不再截断、不再销毁、不再释放预留。

上限公式与量纲：

```text
C   = ⌊T × 已铸量 / 最大供应量⌋ × 2 × F
m_i = ⌊C × 成员有效票 / 总有效票⌋ × M

T = 流动性质押中的社区代币本金（以实际入池量记账，不读现货储备）
2 = Uniswap V2 双边等值换算因子（协议常量 LIQUIDITY_TOKEN_EQUIVALENCE_FACTOR）
F = BOOST_STAKE_SUPPLY_FACTOR（部署参数，示例 2，建议 1–10，仅要求 > 0）
M = BOOST_STAKE_MULTIPLIER（部署参数，示例 5，建议 1–20，仅要求 > 0）
```

入口只校验 `member.boostShares + amount ≤ m_i`。`C` 只是单人上限的基数，社区层面没有聚合上限：`Σ m_i = C × M` 是各人额度之和，不是预分配总量，因此不存在先到先得，后来者不会因为前人占满额度而无法存入。`totalBoostShares` 保留为查询与事件口径（`BoostStaked` / `StakeWithdrawn` / `totalStake`），不再参与任何校验。

上限只约束新存入；当 `C` 因销毁或提款收缩、或票权占比因后来者投票被稀释时，已有仓位不被强制减仓（祖父条款），新存入按当时的 `m_i` 判定。不存在起始倍数、爬升轮数或按轮次变化的上限。

需要如实说明的边界：入口限量保证的是「单人最多按票占比锁定 `M` 倍加速本金」，**不保证**「任何人的加速回报不超过投票回报的 `M` 倍」，也不再保证社区加速本金合计不超过 `C`。由 `B ≤ C × M` 得回报比 `≤ C × M / B`，又由 `B ≥ b_i` 得回报比 `≤ 1 / 票占比`；两者取小。成员打满额度且为唯一加速者时回报比为 `1 / 票占比`（反例 `M=5`、票占比 10% → `10 > 5`）；全员打满时 `C × M / B = 1`，`M` 只是本金倍数，不是收益率倍数。推导见 `docs/specs/core/07-mint.md`。

`Mint` 侧删除：

- 状态变量 `MAX_GOV_BOOST_REWARD_MULTIPLIER`、`init` 的对应入参、同名 getter；
- `_govRewardCalculation` 的 `maxBoostReward` 截断与 `burnReward` 返回值；`boostReward = theoreticalBoost`；
- `_mintGovReward` 的 `_totalRewardBurned += burnReward` 与 `RewardBurned(BoostOverflow)` 发射；
- `IMint.BurnReason` 的 `BoostOverflow`（`BoostPoolCancelled` / `ProposalPoolCancelled` 序号仍为 0 / 1，`RewardBurned` topic0 不变）。

`Stake` 侧新增两个部署参数、一个本金台账 `_totalLiquidityTokenAmount` 与单人入口校验；`mergeStake` 仅当目标合并前非空且源带加速时，在融合后校验目标单人上限；目标为空仓时豁免（只是同一份加速更换持有身份，不新增加速），合并后该仓位处于祖父状态。聚合总量不变。`BoostTotalCapExceeded` 不进入 ABI：聚合校验与聚合上限一并取消，只保留 `BoostCapExceeded`。

ABI / selector 变化：

| 入口 | 旧 selector | 新 selector |
| --- | --- | --- |
| `Mint.init(...)` | `0x8187933a`（8 参数） | `0xaa9ed5e6`（7 参数） |
| `Stake.init(...)` | `0xa3f76c36`（9 参数） | `0xb8f7506d`（11 参数） |
| `Mint.MAX_GOV_BOOST_REWARD_MULTIPLIER()` | `0xb2398720` | 删除 |
| `Stake.BOOST_STAKE_SUPPLY_FACTOR()` | — | `0x20ebdf1b` |
| `Stake.BOOST_STAKE_MULTIPLIER()` | — | `0x51a6c52b` |
| `Stake.LIQUIDITY_TOKEN_EQUIVALENCE_FACTOR()` | — | `0x25af39e0` |
| `Stake.liquidityTokenAmount(address)` | — | `0x9c8636c7` |
| `Stake.boostStakeCap(address,uint256)` | — | `0x72f89ab1`（返回 `(memberCap, memberUsed)`，2 项；selector 只由入参决定，不变） |
| `Stake.BoostCapExceeded(address,uint256,uint256,uint256)` | — | `0x837ed964` |

`mintGovReward`、`mintGovRewards`、`govRewardByMemberId` 的 selector 不变（`0x53ad345e` / `0xc4a5477d` / 既有值），变化仅在返回项少一个 `burnReward`。事件：

| 事件 | 旧 topic0 | 新 topic0 |
| --- | --- | --- |
| `GovRewardMinted` | `0x696d07c676e6677254a96b9063b04f9d63a2df2b28040d3483c0e8d8e326dbd1`（7 字段） | `0x9cb7d6e9b2665c14c616a3f9bb8ccf82d37e2f9aa14bebaf1faa4de60500f94b`（6 字段） |
| `RewardBurned` | `0x06ad56b4b5a15c8a828b342b5172c3308a03c399b1cc2ab6ca820dfd397e9070` | 不变（仅触发条件收窄为两条池取消） |

新的 `GovRewardMinted` topic0 与 2026-11-03 追加 `totalRewardMinted` 之前的值相同——字段集退回原始的 6 项。

存储布局：`Mint` 释放末位 `MAX_GOV_BOOST_REWARD_MULTIPLIER` 的槽位，其余变量槽号不变；`Stake` 在 `FEE_SETTLEMENT_RATIO` 之后新增 `BOOST_STAKE_SUPPLY_FACTOR`、`BOOST_STAKE_MULTIPLIER` 两个槽位，并在映射区末位新增 `_totalLiquidityTokenAmount`，此前的槽号不变。pre-mainnet 不保留兼容占位。

部署：`CoreConfig.maxBoostMultiplier` 删除，改为 `boostStakeSupplyFactor` / `boostStakeMultiplier`；env 键 `BOOST_STAKE_SUPPLY_FACTOR` / `BOOST_STAKE_MULTIPLIER`；`DeployCore` 广播前只校验两者大于 0（不再限制 1–10 / 1–20），部署后读回两个 getter 与 `LIQUIDITY_TOKEN_EQUIVALENCE_FACTOR() == 2`；`21_check.sh` 与 `deploy_scripts_test.py` 同步。

同步范围：`core` 的 `src/`、`script/deploy/`、`script/network/anvil31337_dev/core.params`、`test/` 与 `script/events/`；`matt-gov` 的 `docs/specs/core/`（00/04/07/09）；`core/docs/whitepaper-core.md`。

## 事件累计锚点与 Mint 查询改名（2026-11-03）

本批收口事件审计的 P2 项：五个事件追加后置累计字段，Mint 的三个查询入口统一为 `total*` 前缀。

| 事件 | 追加字段 | 位置 | 语义 |
| --- | --- | --- | --- |
| `MemberMinted` | `totalBurnedForMint` | `cost` 之后 | 铸造后的累计销毁量；`mintCost == 0` 时不变 |
| `VoteCast` | `voteAmountTotal`、`totalVoteAmount` | `voteAmount` 之后 | 成员本轮后置累计票数、本轮后置总量 |
| `RewardBurned` | `totalRewardBurned` | `amount` 之后、`reason` 之前 | 销毁后的累计已取消额度；准备期两条取消池与治理溢出三个改变点都携带 |
| `GovRewardMinted` | `totalRewardMinted` | 末位 | 铸造后的社区累计已铸激励 |
| `ProposalRewardMinted` | `totalRewardMinted` | 末位 | 与 `GovRewardMinted.totalRewardMinted` 同一账本 |

`RewardPrepared` 的两个累计字段同步改名：`rewardReserved` → `totalRewardReserved`、`rewardBurned` → `totalRewardBurned`。字段类型与顺序不变，topic0 不变，ABI JSON 的字段名变化。

Mint 查询入口改名：

| 旧入口 | 旧 selector | 新入口 | 新 selector |
| --- | --- | --- | --- |
| `rewardReserved(address)` | `0xa3eb87e8` | `totalRewardReserved(address)` | `0xed28bc4c` |
| `rewardMinted(address)` | `0x6d597ba3` | `totalRewardMinted(address)` | `0x9b25fc03` |
| `rewardBurned(address)` | `0x3b2b378d` | `totalRewardBurned(address)` | `0x022dbd72` |

不保留旧别名。五个事件的 topic0 随之变化：

| 事件 | 旧 topic0 | 新 topic0 |
| --- | --- | --- |
| `MemberMinted` | `0xf1c2b0648bc81ec0cd7263aad57287ebfb89ce752e86eb7bd9f325ca9060c28f` | `0x1b4ca7a604be4af27a4e36320f1dc9bfff8d37fcff5ccba38f7ad4ac975b028a` |
| `VoteCast` | `0x03c0d9a45d0893f91f409b677bc413bf2ba2b48e215a50bc6c6b2217c1625445` | `0xb052cd89bddd5d0b3d5e8a97063ebbb671b3c8a587ed010267e5177ab013eaa7` |
| `RewardBurned` | `0x1da45f982c0ed0aa43b0ca1fba28c9cdf0e2f7dd8c78c546a3f56f6351095a14` | `0x06ad56b4b5a15c8a828b342b5172c3308a03c399b1cc2ab6ca820dfd397e9070` |
| `GovRewardMinted` | `0x9cb7d6e9b2665c14c616a3f9bb8ccf82d37e2f9aa14bebaf1faa4de60500f94b` | `0x696d07c676e6677254a96b9063b04f9d63a2df2b28040d3483c0e8d8e326dbd1` |
| `ProposalRewardMinted` | `0x2c180f77c68f80bf597dd07fb542bc90e8570e426d44f2a8d156662e8b8ffb93` | `0x8fe36826da14e2de9557670f5a3512862687cf761863fe6f2dc3c94296c9944b` |

同步范围：`core` 的 `src/interfaces/`、实现、事件基线 `script/events/events-baseline.txt` 与测试；`matt-gov` 的 `docs/specs/core/`、`docs/event-standards.md`、`docs/review-guide.md`；`action` 的两个集成测试改为 `totalRewardMinted`，并在同批把 `lib/core` bump 到本提交。

Core 门禁：`forge build --deny warnings`、`forge lint`、`check-events.py --check` 通过；**495 tests 全绿**（不含 `test/audit/`）。`VoteCast` 的两个累计锚点由 `VoteTest.testVoteCastCumulativeAnchorsMatchTheFold` 按 `event-standards` §8.8 断言 `cumulative == fold`。

## 发射次数阈值参数改名（2026-11-03）

`Launch` 的发射次数门槛参数由 `LAUNCH_RATIO` 改名为 `LAUNCH_COUNT_THRESHOLD_RATIO`：`LaunchInitParams.launchRatio` → `launchCountThresholdRatio`，公开 getter 与部署键同步改名；`Mint._updateLaunchCredit` 的读数改为 `launch.LAUNCH_COUNT_THRESHOLD_RATIO()`。旧名容易被理解为 `LAUNCH_AMOUNT` 的占比，新名明确它是对发射次数的门槛比例，公式不变：`threshold = ceil((MAX_SUPPLY - totalSupplyBeforeMint) × LAUNCH_COUNT_THRESHOLD_RATIO / 1e18)`。

这是破坏性 ABI/配置键变更：getter selector 与 `LaunchInitParams` 的 ABI JSON 字段名变化；旧 `core.params` 的 `LAUNCH_RATIO` 不再读取，新键缺失会让部署在模拟阶段失败。pre-mainnet 不保留旧 getter 别名。同步范围：`Launch`/`ILaunch`/`Mint`、`DeployCore`、`21_check.sh`、`core.params`、部署 README、核心测试与 deploy 回归、`compatibility` 审计测试、action 集成 fixture 与 `matt-gov` 规格；历史审计与 `.scratch` 不改。正式示例与 anvil dev profile 统一取 10%（`1e17`）。

Core 门禁：`forge build --deny warnings` 通过；**490 tests 全绿**（不含 `test/audit/`）；`deploy_scripts_test.py` 41 项通过。

## 手续费重分类事件与 LP 账本闭环（2026-11-02）

`Stake` 新增 `FeeReclassified(tokenAddress, round, feeLpAdded, withdrawableLpRemoved, totalFeeLp, totalWithdrawableLp, sqrtKOfLp, pairTotalSupply)`：`settleFees`、`withdraw` 的结算段与 `stakeLiquidity` 的重分类段在 √K 增长时发射；前两个字段是本次改标量，两个 `total*` 是后置总账，`sqrtKOfLp` 是重分类后的基线（同交易内后续流动性变动会再次刷新）。

`lastFeeLp` / `lastWithdrawableLp` 的每个改变点现在都携带后置总量：`LiquidityStaked` 增 `totalWithdrawableLp`，`StakeWithdrawn` 增 `totalWithdrawableLp`，`FeesSettled` 增 `totalFeeLp`；`LiquidityStaked` 同时移除调用方期望量 `tokenAmountDesired` / `parentTokenAmountDesired`，事件只保留实际入池量与状态（事件签名与 topic0 随之变化，索引器需迁移）。两个账本因此可仅由 Stake 事件逐笔折叠，不再需要按份额公式反推 `lpMinted` 或读取 Pair 日志；`lastSqrtKOfLp` 仍是派生缓存，同时由 `FeeReclassified.sqrtKOfLp` 报告。

同轮字段改名：`StakeWithdrawn.lpBurned` / `lpToMember` → `withdrawableLpBurned` / `withdrawableLpToMember`，`FeesSettled.feeLp` → `feeLpBurned`，让两条 `pair.burn` 路径分别带账本前缀；事件签名与 topic0 随之变化。

手续费口径明确为质押 LP 的全部 √K 增值（swap 手续费 + 外部捐赠），最终全部归协议并销毁；未质押 LP 不参与重分类。

结算单位原按 Pair 的 LP 总供应 `pairTotalSupply` 计价，随后随现行 DEX 协议费预测改为按有效供应计价：`effectiveSupply = pairTotalSupply + pendingProtocolFeeLp`。当前单笔结算单位为 `floor(effectiveSupply × FEE_SETTLEMENT_RATIO / 1e18)`，配置上界由 `DeployCore` 与 `21_check.sh` 限制为 `2.5e15`。本仓当前实现见 [Stake 结算规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/04-stake.md#池增值与手续费)。

## 部署参数改名与手续费结算比例上界（2026-11-02）

部署配置的三个键改名，合约的 `init` 签名与 ABI 不变，变的是键名与部署脚本：

| 旧键 | 新键 | 对应参数 |
| --- | --- | --- |
| `INITIAL_SUPPLY` | `LAUNCH_AMOUNT` | `Launch.init.launchAmount`（首币首批供应） |
| `GOV_REWARD_RATIO` | `ROUND_REWARD_GOV_RATIO` | `Mint.init.roundRewardGovRatio` |
| `PROPOSAL_REWARD_RATIO` | `ROUND_REWARD_PROPOSAL_RATIO` | `Mint.init.roundRewardProposalRatio` |

`DeployCore.CoreConfig.initialSupply` 随之改名 `launchAmount`，广播前的校验文案由 `Initial supply out of range` 改为 `Launch amount out of range`。改名同步到 `21_check.sh` 的对账、`31_verify.sh` 的 `LOVE20Token` 构造参数编码、`core.params`、部署 README 示例与部署回归测试。

`MAX_FEE_SETTLEMENT_RATIO` 是 `DeployCore` 的编译期常量，取 `2.5e15`（0.25%）。广播前拒绝超过该上限的配置；`21_check.sh` 用同一上界复核链上取值，回归测试把两处字面量钉在一起。该上限独立于 DEX 费率；实际结算量与价格影响取决于有效供应、Pair 储备、DEX 费率及取整。`Stake` 构造函数只保存比例，上界由部署流程校验。

`Launch` 新增 `TEST_PREFIX_BYTES = 4` 并声明进 `ILaunch`：测试网 `Test` 前缀的余量校验（`tokenSymbolLength + TEST_PREFIX_BYTES <= MAX_TOKEN_SYMBOL_LENGTH`）不再在脚本里各写一个 `4`。`DeployCore` 部署后断言这两个常量与 `Launch` 一致，`21_check.sh` 改为从链上读 `TOKEN_SYMBOL_LENGTH`、`TEST_PREFIX_BYTES`、`MAX_TOKEN_SYMBOL_LENGTH` 三者再做比较。

Core 门禁：**473 tests 全绿**；`build --deny warnings`、`lint`、`deploy_scripts_test.py`（38 项）通过。

## 派生字段 totalLp（2026-10-31）

`TotalStake.totalLp` 删除：`totalStake()` 读取时由 `lastWithdrawableLp + lastFeeLp` 派生，`_updateSqrtKBaseline` 用同一表达式计算基线。返回值与旧的存储字段在各写入路径上一致；`TotalStake` 的存储布局少一个槽位，`lastWithdrawableLp` / `lastFeeLp` / `lastSqrtKOfLp` / `totalBoostShares` 的槽位随之前移。

## 治理激励参数顺序（2026-10-31）

`mintGovReward` 改为 `(tokenAddress, round, memberId, recipient)`、`mintGovRewards` 改为 `(tokenAddress, rounds[], memberId, recipient)`，与 `govRewardByMemberId` 等读取入口同序。`mintGovReward` 的 selector 不变（两个 `uint256` 同型，旧 ABI 会静默把 `memberId` 当 `round`，调用方必须重新生成 ABI）；`mintGovRewards` 由 `0x4a624a59` 变为 `0xc4a5477d`。

## 事件与接口改名（2026-10-27）

事件规范 v1.1 重命名了本文其他小节记录的迁移时点名称；正文保留当时名称，现行名称以 [规格](README.md) 与 `core/src/interfaces/` 为准：`StakeLiquidity` → `LiquidityStaked`、`StakeBoost` → `BoostStaked`、`Unstake` → `Unstaked`、`Withdraw` → `StakeWithdrawn`、`StakeMerged` → `StakesMerged`、`Mint` → `MemberMinted`、`Voted` → `VoteCast`、`GovernanceRewardMinted` → `GovRewardMinted`、`TokenMint` / `TokenBurn` → `TokenMinted` / `TokenBurned`。

## 校验分层（2026-10-25）

- `MemberNFT`、`Phase` 的构造参数零值/范围检查，以及 `Vote`、`Mint`、`Submit`、`Stake`、`Launch`、`MemberNFT.init` 的依赖代码、派生值和静态参数检查，移到部署脚本：参数范围由 `DeployCore` 广播前校验，依赖代码/派生值由 `DeployCore` 部署后校验；`21_check.sh` 独立复核；`DeployCore` 另校验 `Router.factory() == FACTORY_ADDRESS`，部署后核对完整绑定图与首币 `totalSupply`/distributor 余额；合约侧 `init` 只防重复初始化并保存入参。
- 删除上述已不再使用的构造/init 错误；`LOVE20Token` 构造函数因 Launch 权限开放创建，保留全部参数/依赖检查；`Launch._createToken` 的每次发射业务校验保留。
- 以下错误模型 v3 小节中的构造/init 错误名保留为当时记录，不再出现在当前 ABI。

## 错误模型 v3（2026-10-24）

Core 已全部改为 **local-first** 错误模型：每个合约/模块在自己的 `I<Name>Errors` 中声明具体错误，不使用中心 `Field` 枚举、`IProtocolErrors` 或跨仓错误接口。新增合约只新增错误文件，不改既有 `*Errors.sol`。

- `LOVE20Token`：`ZeroInitialSupply()`、`InvalidInitialSupply(value,maxSupply)`、`ZeroDistributorAddress()`、`DependencyNotContract(address)`（minter/parent 零地址或无代码）、`NotMinter(caller)`、`MaxSupplyExceeded(requested,remaining)`。
- `Phase`：`PhaseNotStarted()`、字段级零值错误、`InvalidAdjustThreshold(value)`；内部索引不变量改为 `assert`（Panic）。
- `MemberNFT`：`NameEmpty()`、`NameTooLong(length,max)`、`NameInvalidCharacters()`、`NameAlreadyExists(existingId)`、构造参数字段级零值错误、首币地址 `DependencyNotContract(address)`；费用扣款使用 `SafeERC20`；透传的 ERC20 标准错误由 LOVE20Token ABI 拥有，`SafeERC20FailedOperation` 通过库进入 MemberNFT ABI。
- `Stake`：`DependencyNotContract(address)`、金额/范围/状态/额度错误，载荷带 token/member/round/actual/limit；跨模块同名条件保留同一签名（如 `RoundNotStarted(requiredRound,currentRound)`）；不再使用 `InvalidAddress`/`InvalidTokenAddress`/`ValueOutOfRange(Field)`；标准错误按透传登记，来源 ABI 为 MemberNFT/LOVE20Token，`SafeERC20FailedOperation` 通过库进入 Stake ABI。
- `Launch`：`DependencyNotContract(address)`（mint/memberNFT/rootParent/pairFactory）、字段级零值参数错误、`InvalidTokenSymbolLength/Characters`、`TokenSymbolAlreadyExists(symbolHash)`、`ParentTokenNotRegistered`、`PairCreationFailed(parentTokenAddress)`、`TokenNotRegistered`、`DistributorNotContract`、`InsufficientLaunchCount`、`LaunchCountLimitExceeded(tokenAddress,requested,remaining)`、`NotMintContract`、`ZeroCount`。
- `Submit`：`DependencyNotContract(address)`、`ZeroSubmitMinRatio`、`InvalidSubmitMinRatio`、`TitleEmpty`、`ZeroTargetAddress`、`CallbackTargetNotContract`、`NoGovVotes(tokenAddress)`、`InsufficientSubmitPower`、`SubmitRoundFull`、`ProposalAlreadySubmitted`、`MemberAlreadySubmitted`。
- `Vote`：`NoVotingPower`、`ProposalIdsEmpty`、`ProposalVotesLengthMismatch`、`TargetDataLengthMismatch`、`ProposalNotSubmitted`、`ZeroVotes(proposalId)`、`VoteLimitExceeded`。
- `Mint`：`InvalidProposalRewardMinVoteRatio`、`InvalidRoundRewardRatios`、`InvalidMaxGovBoostRewardMultiplier`、`RoundNotEnded(round)`、`ProposalRewardAlreadyMinted`/`MemberRewardAlreadyMinted`、`ProposalRewardUnavailable`/`MemberRewardUnavailable`、`ZeroRecipientAddress`、`NotProposalTarget`；删除死声明 `NotEnoughReward`/`NotEnoughRewardToBurn`。

Core 门禁：**446 tests 全绿**；`build --deny warnings`、`lint`、`check_caller_auth.sh` 通过。规范见 [`dev-standards.md §5.2.2`](../../docs/dev-standards.md) 与 [`error-standards.md`](../../docs/error-standards.md)；错误目录由 `script/check_errors.py` 生成。本文档历史小节里的旧错误名（如 `InvalidAddress`、`ZeroAmount`、`InvalidPhase`）均已被上述 v3 名称取代。

## 迁移原则

1. **身份统一**：所有业务主体统一使用 MemberNFT 的 `memberId`
2. **去凭证化**：质押不再产生 SL/ST ERC20 代币，状态直接归 `memberId`
3. **时间灵活**：引入无语义的 Phase 时间线，替代固定 4 阶段映射
4. **独立协议**：BSC 是新协议代际，不兼容旧合约存储、地址和历史状态

---

## 组件迁移矩阵

| 组件 | 状态 | 旧位置 | 新位置 | 核心变化 |
|------|------|--------|--------|----------|
| MemberNFT | 复制迁移 | `LOVE20TKM/group/src/LOVE20Group.sol` | core/MemberNFT.sol | 接口保留并去 group 字样、名称 64→32 bytes、费用代币地址改 init 传入 |
| Phase | 全新 | - | core/Phase.sol | 替代固定阶段，动态校准 |
| Stake | 重构 | `LOVE20TKM/core/src/LOVE20Stake.sol` | core/Stake.sol | 去 SL/ST 凭证，按 memberId 归属 |
| Submit | 保留 | `LOVE20TKM/core/src/LOVE20Submit.sol` | core/Submit.sol | 主体改为 memberId |
| Vote | 保留 | `LOVE20TKM/core/src/LOVE20Vote.sol` | core/Vote.sol | 主体改为 memberId |
| Mint | 修改 | `LOVE20TKM/core/src/LOVE20Mint.sol` | core/Mint.sol | 治理激励公式调整 |
| LOVE20Token | 重构 | `LOVE20TKM/core/src/LOVE20Token.sol` | core/LOVE20Token.sol | ERC20、父币、maxSupply 和 minter 保留；移除 SL/ST 依赖 |
| Launch | 修改 | `LOVE20TKM/core/src/LOVE20Launch.sol` | core/Launch.sol | 合并代币创建职责，发射次数按 memberId 记录 |
| TokenFactory | 删除 | `LOVE20TKM/core/src/LOVE20TokenFactory.sol` | 无（职责并入 core/Launch.sol） | 代币创建入口并入 Launch，不再部署独立合约 |

---

## 1. MemberNFT（复制迁移）

旧 `LOVE20TKM/group/src/LOVE20Group.sol` 整体复制为 `core/MemberNFT.sol`，业务逻辑不改；行为规范见 [MemberNFT 规格](https://github.com/LOVE20BSC/matt-gov/blob/20bb95a82dec9a57910b45a44aec249bcc57105e/docs/specs/core/02-member-nft.md)。"协议唯一身份"仅指各业务合约以 `memberId` 为键使用它（见 Stake、Submit、Vote、Mint、Launch 各节），本合约不新增承载或转移规则。

差异五项：

- **合约名与接口标识符**：`LOVE20Group` → `MemberNFT`，ERC721 名称 `LOVE20 Member NFT`、符号 `Member`；对外接口仅去除 group 字样且不重复 member（如 `groupNameOf` → `nameOf`、`GroupNameEmpty` → `NameEmpty`），持有人枚举另行改为分页（见下）——旧 Group 是成员身份 NFT，不是“群”的 NFT
- **名称长度上限**：`64 bytes` → `32 bytes`（避免与钱包地址混淆）
- **铸造费用代币地址**：由旧构造函数传入改为 `init(firstTokenAddress)`，由 `Launch.init` 在创建首币时同步调用一次
- **持有人枚举改分页**：`holdersCount()` 与 `holdersAtIndex(uint256 index)` 合并为 `holders(uint256 offset, uint256 limit, bool reverse) returns (address[] memory holderList, uint256 totalCount)`；`offset` 大于或等于总数时返回空数组与真实总数、不回滚，配套删除错误 `HolderIndexOutOfBounds(uint256 length)`。分页语义与 `Phase.syncObservations` 一致。持有人集合的精确去重语义不变（地址去重、自转账既不加入也不移除、移除采用 swap-and-pop）
- **铸造路径内部整理**：费用扣款由旧 `SafeERC20.safeTransferFrom` 的 `SafeERC20FailedOperation(address)` 改为 `IERC20.transferFrom` 失败后回滚 `FeeTransferFailed()`，回滚面全部落在 `IMemberNFT.sol`、不再依赖 OZ 库内错误；`_checkName` 顺带返回规范化名称，`mint` 内 `_toLowerCase` 只算一次。对外 ABI 只多出 `FeeTransferFailed`

---

## 2. Phase（全新设计）

### 替代对象
- 旧版协议中硬编码的 4 阶段时间线（Vote、Join、Verify、Mint）

### 核心设计
- **无业务语义**：Phase 只维护连续时间片，不命名具体阶段
- **动态校准**：根据实际区块时间自动调整 `currentPhaseBlocks`，使每个 Phase 接近目标自然天数
- **固定映射**：Core 治理和 Action 层各 Executor 按各自规格把 Phase 映射为业务轮次

### 关键特性
- 第一个 Phase 编号为 `1`
- 支持空 Phase（无交互时不逐个写入）
- `sync()` 任何地址可调用；按调用前 `currentPhase()` 全局限频，每个治理投票 Round 最多一次有效同步
- 同轮重复 `sync()` 无操作返回，不追加观测、不调整参数、不发事件，不能阻塞 Submit
- Submit 每轮首个推举自动调用一次 `sync()`；已同步时该调用无操作返回
- 默认先回溯最近 10 条观测，未命中时二分查找；偏差阈值 `ADJUST_THRESHOLD` 在初始化时配置

### 为什么新增
- 不同行动类型需要不同阶段数（LP 3阶段，链群 4阶段）
- 避免硬编码阶段映射，提升协议灵活性

---

## 3. Stake（重构）

### ✅ 保留逻辑
- **LP 份额计算**：参考 `LOVE20TKM/core/src/LOVE20Stake.sol`
- **手续费结算公式**：参考同文件的 sqrt(k) 结算逻辑
- **治理票公式**：`govVotes = lpShares × promisedWaitingPhases`

### 🔄 关键变化

#### 去凭证化
- **旧**：质押产生 SL/ST ERC20 代币
- **新**：不再产生凭证，状态直接存储在 Stake 合约
- **按 memberId 归属**：`stake[tokenAddress][memberId]`

#### 统一解锁
- **旧**：SL/ST 独立解锁
- **新**：流动性质押和加速质押必须同时申请、同时等待、同时提取

#### 融合支持
- **新增**：质押可以融合到另一个 MemberNFT
- **单向转移**：调用者只需控制来源 MemberNFT
- **场景**：支持 MemberNFT 场外交易时携带质押资产

#### 接口差异（代码级）
- **`stakeLiquidity` 改参**：`to`（`address`）→ `memberId`（`uint256`），返回份额改名（`slAmountAdded` → `liquiditySharesAdded`）；入参**没有** `slippage`，core 只按 Pair 储备折算最优数量并记账，折算后放不下的部分不转账、留在调用者手里，价格保护由调用方指定最小量自担
- **`stakeLiquidity` / `stakeBoost` 放宽鉴权**：只调 `ownerOf(memberId)` 校验存在，不比较 `msg.sender`，任何人可为任意已存在的 `memberId` 增加质押；`unstake`、`withdraw`、`mergeStake` 源侧仍要求 `ownerOf(memberId) == msg.sender`。旧接口的三个入口都按 `to` 或 `msg.sender` 归属，没有这层区分
- **`stakeLiquidity` / `stakeBoost` 的等待期约束**：该 `memberId` 已有质押（`liquidityShares != 0 || boostShares != 0`）时非 owner 调用必须沿用现有 `promisedWaitingPhases`，空仓位允许自由指定。旧接口没有该约束（旧版只由 owner 调用）
- **入池折算的零储备分支由「两侧都为零」放宽为「任一侧为零」**：旧 `_calculateOptimalAmounts` 只在 `tokenReserve == 0 && parentTokenReserve == 0` 时跳过折算，单侧为零会走进折算分支——`tokenReserve == 0` 在该分支的第一次除法除零 panic，`parentTokenReserve == 0` 则折算得 0 并撞上最小量 `require` 回滚（旧最小量由调用方传入，通常大于零）；新实现任一侧储备为零即跳过折算、直接采用期望数量，没有除零面
- **新增错误**：`InvalidTokenAddress()`、`NotMemberOwner(uint256)`、`SourceAndTargetMemberIdsMustBeDifferent(uint256 sourceMemberId, uint256 targetMemberId)`、`StakeRightsUsedInCurrentRound(uint256 memberId)`、`FeeSettlementRatioOutOfRange()`、`TargetPromisedWaitingPhasesTooShort()`、`InvalidAddress()`、`ZeroAmount(string)`、`InvalidAmount()`、`InvalidPhase(uint256)`
- **错误改名与承接**：`NotEnoughWaitingBlocks` → `NotEnoughWaitingPhases`；删除 `InvalidToAddress()`、`RoundHasNotStartedYet()`，后者的「轮次尚未开始」语义由 `InvalidPhase(uint256)` 承接（与 `IPhaseErrors` 同名同参数）；`SourceAndTargetMustBeDifferent()` 在 `ILaunch`、`IStake` 重复且无载荷，统一为 `SourceAndTargetMemberIdsMustBeDifferent(sourceMemberId, targetMemberId)`；`SourceHasUsedStakeRightsInCurrentRound()` / `MemberHasUsedStakeRightsInCurrentRound()` 是同一条件按调用角色换名，统一为 `StakeRightsUsedInCurrentRound(memberId)`
- **新增事件**：`FeesSettled`、`StakeMerged`
- **事件改名与改字段**：`StakeToken` → `StakeBoost`；`StakeLiquidity`/`Unstake`/`Withdraw`/`StakeBoost` 的账户参数由 `address account` 改为 `uint256 memberId`
- **`LiquidityStaked` / `BoostStaked` 新增三个字段**：`caller`（直接调用者 `msg.sender`）、`memberOwner`（`ownerOf(memberId)` 在写入时点的快照）、`prevPromisedWaitingPhases`（写入前的等待期，首次质押为 `0`）。旧接口的两个事件只有 `to` / `account`，且只有 owner 能调用，因此归属与调用者恒等、无信息量；放开鉴权后三者必须显式写出，链下才能在不 `debug_traceTransaction` 的前提下判「本人直接质押 / 本人经 Hub / 第三方代付」。`Unstaked` / `StakeWithdrawn` / `StakesMerged` 不变
- **`LiquidityStaked` 删除 `govVotes`**（旧 `StakeLiquidity` 自首版即带该字段，含 `govVotesAdded` 与 `govVotes` 两个）。加回三个新字段后事件达到 16 个参数，在非 `via_ir` 的标准编译模式（solc 0.8.37 + `optimizer_runs = 200`）下必定 `Stack too deep`，无法保留；而它又恒等于同一 payload 内的 `liquidityShares × promisedWaitingPhases`（`Stake._govVotesOf` 的实现），属派生缓存，按事件规范 §6.9「同 payload 内的恒等冗余优先删除」不构成独立事实。因此 `LiquidityStaked` 最终为 15 个参数。**`BoostStaked` 的 `govVotes` 保留**：该 payload 内没有 `liquidityShares`（只有 `boostShares`，不产生票权），同名字段不可由本事件推导
- **新增函数**：`init`、`settleFees`、`mergeStake`、`canWithdraw`、`totalStakeData`、`pairAddress`、`totalBurnedToken`、`totalParentTokenBurned` 及 6 个依赖 getter
- **函数改名与改参**：`govVotesNum` → `totalValidGovVotes`；`accountStakeStatus` → `stakeData`；`cumulatedTokenAmountByAccount` → `validBoostShares`（同时新增社区口径 `totalValidBoostShares` 与 `totalValidBoostSharesAdded`/`Removed`）；`stakeTokenUpdatedRoundsCount`/`AtIndex` 与 `...ByAccountCount`/`AtIndex` 两对删除（「哪些 Round 发生过变更」由 `BoostStaked`/`Unstaked`/`StakesMerged` 的 `round` 折叠得到，链上不再枚举）；`stakeToken` → `stakeBoost`；`unstake`/`withdraw` 由 `(address)` 改为 `(address, uint256 memberId)`
- **删除函数**：`caculateGovVotes`、`cumulatedTokenAmount`、`initialStakeRound`
- **删除错误**：`InvalidMemberId()`；`memberId == 0` 与不存在的 `memberId` 同走 `MemberNFT.ownerOf` 的标准错误（`ERC721NonexistentToken`），鉴权先于参数校验，不再保留专门的零值错误
- **新增 DEX 依赖声明**：`IPair`、`IPairFactory`、`IRouter` 三个最小外部接口，落在 `core/src/interfaces/`，**不进入 `matt-gov/interfaces/`**（它们不是 LOVE20 自有 ABI，而是外部部署的调用面，仓库不引入 Uniswap 依赖）；增删 LP 直接经 Pair，Router 只用于父币手续费换币，Factory 的 `createPair` 由 `Launch` 在创建代币（首币与子币）时调用、`getPair` 由 `Stake` 在首次质押时读取——旧 `LOVE20TokenFactory.createToken` 也是创建代币时一并 `createPair`，BSC 把这个位置随 TokenFactory 一起并入了 `Launch`
- **手续费结算加限频与单笔上限**：旧 `LOVE20SLToken.withdrawFee` 一次把全部 `feeLp` 取回，没有规模约束；新实现把 `FEE_SETTLEMENT_RATIO` 的阈值单位同时用作单笔结算量（`settlementUnit = floor(withdrawableLp * FEE_SETTLEMENT_RATIO / 1e18)`；2026-11-02 已改为 `floor(pairTotalSupply * FEE_SETTLEMENT_RATIO / 1e18)`，见本文顶部），并限制每社区每 Phase 最多结算一次，未处理部分保留待结算。接口不新增参数；该参数因此同时是夹子敞口的尺度，部署取值须满足 `FEE_SETTLEMENT_RATIO <= 池费率`（`1e18` 表示 100%，配置 `3e15` 即 0.3%）
- **解锁要求本轮未使用质押权**：`unstake` 在本轮已推举或已投票时回滚 `StakeRightsUsedInCurrentRound(memberId)`。旧实现允许「投票后立即解锁」，本轮已计入的票撤不回，等于让同一份质押资产在本轮既投票又退出；该检查与 `mergeStake` 对源成员的检查同口径
- **`pairTotalSupply == 0` 的重分类由「清零」改为「原样返回」**：旧 `_calculateLpAndSqrtK` 在该分支返回 `(0, 0, 0)`，会把既有手续费与可提取基准一并抹掉；新实现原样返回上次基准，跳过本次重分类。`lastFeeLp + lastWithdrawableLp == 0`（尚未有质押）走同一分支，两者都不进入结算
### ❌ 删除能力
- 不再产生 SL（Staking Liquidity）代币
- 不再产生 ST（Staking Token）代币
- 删除 SL/ST 的独立解锁流程

### 📍 实现参考
```
旧代码：LOVE20TKM/core/src/LOVE20Stake.sol
保留公式：LP 份额和手续费结算逻辑
删除：SL/ST铸造逻辑（移除 ERC20 依赖）
```

---

## 4. Submit（保留，主体变更）

### ✅ 保留逻辑
- Proposal 创建和推举流程：参考 `LOVE20TKM/core/src/LOVE20Submit.sol`
- 推举门槛计算（SUBMIT_MIN_RATIO）
- 每轮首个推举触发 Phase 同步；若本轮已有同步则无操作返回，不影响推举

### 🔄 关键变化
- **主体身份**：`submitterAddress` → `submitterId (memberId)`
- **权限校验**：`msg.sender` → `MemberNFT.ownerOf(submitterId) == msg.sender`
- **创建入口改名**：`submitNewAction(tokenAddress, ActionBody)` → `submitNewProposal(tokenAddress, memberId, ProposalBody)`，沿用旧 `submitNewAction`/`submit` 的动词配对；**保留旧代码「创建后立即推举」的语义**——旧 `submitNewAction` 内部即 `_createAction` + `_submitByActionId` 一笔完成，新接口同样在同一笔内先创建再推举，两个入口共用「每人每轮一个」「每提案每轮一次」两条名额约束
- **校验顺序对齐 core 统一口径**：旧 `submitNewAction` 先查 `canSubmit` 再校验参数；新接口先鉴权，再按「参数 → 门槛 → 本轮名额」执行（`submit` 为「proposalId 存在性 → 门槛 → 去重与名额」）。非行为差异（任一不满足都回滚整笔），改的是错误优先级：鉴权错误最先，参数非法且不满足门槛时报精确参数错误而非 `CannotSubmitAction()`

### 🆕 接口新增（2026-09-15）
- **错误声明拆出子接口**：`ISubmitErrors` 独立声明（含新增 7 个错误，另有 1 个改名）
- **删除无用常量**：移除 `MAX_VERIFICATION_KEY_LENGTH()`（无消费者）
- **补全 getter**：新增 `initialized()`, `phaseAddress()`, `memberNFTAddress()`
- **两条方向单键查询**（旧 `submitInfo` / `submitInfoBySubmitter` 各改名，返回值都由 `ActionSubmitInfo` 收为单个标量，`0` 表示本轮未推举）：
  - `proposalIdBySubmitterId()` - 由成员在某轮推举的提案反查（旧 `submitInfoBySubmitter`）
  - `submitterIdByProposalId()` - 由提案反查其推举者（旧 `submitInfo`），与上一条互为逆
  - **原因**：`(tokenAddress, round)` 下的推举记录是 `(proposalId, submitterId)` 对，且「每人每轮一个」「每提案每轮一次」使两种键都是唯一键；两条单键是两个方向的定点通道，`submitInfos()` 的分页是集合的完整读取路径，三者读同一份记录。旧接口的两个方向本就互为镜像，按同样方式改名
- **单键存在性判定保留**：`isSubmitted()` 是旧接口同名同参的保留成员，回 `bool`；它与 `submitterIdByProposalId()` 同键但给出的是两个不同的值（存在性 vs 取值），不构成重复，如同 `IMemberNFT.isNameUsed` 与 `idOf`
- **删除 minStake 字段**：
  - 从 `ProposalBody` 删除 `minStake`（旧 `ActionBody` 的该字段）
  - 删除 `submitNewProposal` 中的 `minStake > 0` 校验（`ZeroAmount("minStake")` 不再用于此处）
  - `ProposalCreated` 事件不含 `minStake`
  - **原因**：BSC 架构删除统一 Join 模块，旧代码中 `minStake` 用于首次加入门槛的逻辑已移至 Action 层各 Executor 独立配置
- **结构体按旧分层重组**：
  - 新增 `ProposalInfo { ProposalHead head, ProposalBody body }`，对应旧 `ActionInfo { ActionHead head, ActionBody body }`
  - `ProposalBody` 改为「创建者提供的全部字段」：`title`、`details`、`target`、`targetMode`、`targetData`，`submitNewProposal` 的入参与 `ProposalInfo` 的组成共用这一个结构
  - `ActionSubmitInfo` 改名 `SubmitInfo`，字段 `submitter` 由地址改为 `submitterId`
  - **原因**：旧 `ActionBody` 就是创建者提供的全部字段，保留两套同字段的名字只会让 `submitNewProposal` 的入参与 `proposalInfosByProposalIds()` 的返回看起来属于不同结构
- **新增 `proposalTarget`**：`proposalTarget(address tokenAddress, uint256 proposalId)` 回 `(address target, TargetMode targetMode)`，未分配过的 ID 回滚 `ProposalNotFound(proposalId)`。供 Vote 每笔判断回调目标——整条 `ProposalInfo` 含无上限的 `title`/`details`/`targetData`，读取成本随正文大小线性增长（最小 mock 实测每笔 3 万～9 万 gas），而调用方只需要这两个字段。按迁移期的「按键取单值」原则新增的情况（先量后加）加入
- **枚举改用分页**：
  - 删除 6 个函数：`proposalsCount()`、`proposalsAtIndex()`、`proposalsByAuthorCount()`、`proposalsByAuthorAtIndex()`、`submissionsCount()`、`submissionAtIndex()`
  - 新增 3 个分页函数，统一 `(offset, limit, reverse)` 入参、按页返回并同时给出集合真实总数，语义同 `Phase.syncObservations`：
    - `proposalIds(address tokenAddress, uint256 offset, uint256 limit, bool reverse)` 返回 `(uint256[] proposalIdList, uint256 totalCount)`
    - `proposalIdsByAuthor(address tokenAddress, uint256 author, uint256 offset, uint256 limit, bool reverse)` 返回 `(uint256[] proposalIdList, uint256 totalCount)`
    - `submitInfos(address tokenAddress, uint256 round, uint256 offset, uint256 limit, bool reverse)` 返回 `(SubmitInfo[] submitInfoList, uint256 totalCount)`
  - **原因**：与 Phase 的 `syncObservations` 分页模式保持一致，单次调用获取数据 + 总数，Gas 效率更高
- **读取面三类**：分页 = `proposalIds`/`proposalIdsByAuthor`/`submitInfos`；按 id 批量取详情 = `proposalInfosByProposalIds(requestedProposalIds)`；单键 = `isSubmitted`、`proposalIdBySubmitterId`、`submitterIdByProposalId`
  - **分页返回值随成员是否定长**：`proposalIds`/`proposalIdsByAuthor` 只回 `proposalId`，因为 `ProposalBody` 的 `title`/`details`/`targetData` 都不设长度上限，分页回本体时某条大 `targetData` 就能把整页顶到调用方 gas 上限之上且跳不过去；`submitInfos` 回完整记录，因为 `SubmitInfo` 全为 `uint256`，任意一页的体量都与 `limit` 成正比
  - **不设单条详情入口**：读一条传单元素数组，避免出现只差一个字母、返回值却是两种东西的近名对
  - **命名记号**：数组返回值在名字里体现载荷——`Ids` 只回轻量标识、`Infos` 回记录本体，裸集合名不用于返回数组的函数；筛选条件进名字（默认全量不标记、`By<Key>` 按键、`By<Key>Ids` 显式 ID 数组）；是否分页不进名字，由入参 `(offset, limit, reverse)` 决定，不为同一集合另设无窗口的全量重载
  - 旧 `actionsAtIndex`/`actionSubmitsAtIndex` 直接在枚举里回结构体，改为「分页回标识 + 按 id 批量取详情」
  - **命名依据**：分页记号沿用 core 已实现集合读取的复数集合名（`syncObservations`、`holders`、`tokens`、`childTokens`）与 group-chat 里轻量标识带 `Ids` 的先例（`votedSenderIds`、`memberIds`）；「按显式 ID 数组取记录」沿用 group-chat 的 `chatInfos`/`roundInfos`（复数 + `Infos`，2026-10-30 命名批次后为 `chatInfosByGroupIds`/`roundInfosByRounds`）。仓库现有 28 个分页函数全部以参数 `(offset, limit, reverse)` 表意，名字里不带任何分页记号，本接口沿用同一口径

#### 新增与改名错误（相对旧代码，用于精准 revert）
| 错误名 | 触发条件 | Selector |
|--------|----------|----------|
| `EmptyString(string field)` | 标题为空 | `0x62a65aec` |
| `ZeroAmount(string field)` | `submitMinPerThousand == 0` | `0x3b3e6350` |
| `InvalidAmount()` | `submitMinPerThousand > 1000` | `0x2c5211c6` |
| `InvalidAddress()` | `init` 参数或 `target` 为零 | `0xe6c4247b` |
| `InvalidTargetMode()` | targetMode 枚举越界或 Callback 且 target 无代码 | `0x2589e3a0` |
| `NotMemberOwner(uint256 memberId)` | 调用者不持有该 memberId | `0x33393244` |
| `ProposalNotFound(uint256 proposalId)` | proposalId 不存在（旧 `ActionIdNotExist()` 改名并加参） | `0x428d06a9` |

### 📍 实现参考
```
旧代码：LOVE20TKM/core/src/LOVE20Submit.sol
保留：推举门槛、去重逻辑、核心 selector
修改：所有 address 参数改为 uint256 memberId
新增：精准错误、缺失 getter、ISubmitErrors 子接口、ProposalInfo 包装与按 id 批量取详情 proposalInfosByProposalIds(requestedProposalIds)
删除：MAX_VERIFICATION_KEY_LENGTH()、minStake 字段及其校验、6 个枚举函数
改名：actionInfo → proposalInfosByProposalIds（去掉单条入口，改为按 id 批量）、submitInfoBySubmitter → proposalIdBySubmitterId、submitInfo → submitterIdByProposalId（两个方向各改名，返回值都收为单个标量）
合并：actionsCount/AtIndex → proposalIds、authorActionIdsCount/AtIndex → proposalIdsByAuthor、actionSubmitsCount/AtIndex → submitInfos（分页回记录）
```

---

## 5. Vote（保留，主体变更）

### ✅ 保留逻辑
- 投票流程和票数记录：参考 `LOVE20TKM/core/src/LOVE20Vote.sol`
- 投票增量机制（同一 Round 可多次投票，累计不得超过票上限）
- 票上限来自 `Stake.validGovVotes`，与旧 `maxVotesNum` 同源；该入口按 `round` 取时点值，Vote 传当前 Round，历史值同样可查

### 🔄 关键变化
- **主体身份**：`voterAddress` → `voterId (memberId)`
- **权限校验**：`msg.sender` → `MemberNFT.ownerOf(voterId) == msg.sender`（新增 `NotMemberOwner(uint256)`）
- **初始化**：旧 `constructor(originBlocks, phaseBlocks)` 与 `initialize(stakeAddress_, submitAddress_)` → `init(phaseAddress, stakeAddress, submitAddress, memberNFTAddress)`，四个依赖地址都做非零校验（`InvalidAddress()`）
- **时间源**：旧继承 `Phase` 基类的 `currentRound()` → 读 `IPhase(phaseAddress).currentPhase()`，并新增 `isRoundEnded(round)`（`round == 0` 返回 `false`）
- **加速快照（新增能力）**：旧 Vote 不保存质押快照，BSC 新增 `stakedAmountOfVotersByMemberId` 与 `stakedAmountOfVoters`，供 Mint 的 `memberBoost` 与 `totalBoost` 读取。首投记入 `Stake.validBoostShares(tokenAddress, round, memberId)` 全量，之后再次投票只补记高于已记值的正增量，未增加不更新；质押增加但没有后续投票不更新快照
- **Target 回调（新增能力）**：每笔投票在状态写完后回调 `IProposalTarget.onProposalVoted`，转发 `round`、`voterId`、本次增量票数与 Target Data；`NoCallback` 或 `target` 为零时跳过，回调失败整笔回滚。目标与模式从 `ISubmit.proposalTarget` 读取，不读整条 `ProposalInfo`
- **批量入参加 Target Data**：`vote` 增加 `memberId` 与 `targetData`；`targetData` 可传空外层数组，表示每笔回调都使用空 Target Data，传入时必须与 `proposalIds` 等长
- **枚举改分页**：6 个 `*Count`/`AtIndex` → 3 个分页入口，与 Submit、Stake、Phase 同一口径

### 🆕 接口差异（代码级）
| 旧 | 新 | Selector（新） |
|--------|----------|----------|
| `vote(address,uint256[],uint256[])` | `vote(address,uint256,uint256[],uint256[],bytes[][])`（加 `memberId` 与 `targetData`） | `0x297de04d` |
| `initialize(address,address)` | `init(address,address,address,address,address)` | `0x359ef75b` |
| 事件 `Vote(address,uint256,address,uint256)` | 事件 `Voted(address,uint256,uint256,uint256,uint256)`（`tokenAddress`、`voterId`、`proposalId` 三个 indexed，`round` 不 indexed） | `0xffe38c1f` |
| `votesNumByActionId(address,uint256,uint256)` | `votesNumByProposalId(address,uint256,uint256)` | `0xcf655d22` |
| `votesNumByAccount(address,uint256,address)` | `votesNumByMemberId(address,uint256,uint256)` | `0x78d364ec` |
| `votesNumByAccountByActionId(address,uint256,address,uint256)` | `votesNumByMemberIdByProposalId(address,uint256,uint256,uint256)` | `0x7dc52f06` |
| `isActionIdVoted(address,uint256,uint256)` | `isProposalIdVoted(address,uint256,uint256)` | `0x390490e8` |
| `canVote(address,address)` | `canVote(address,uint256)` | `0x19eb8d48` |
| `maxVotesNum(address,address)` | `maxVotesNum(address,uint256)` | `0xa5a9bfae` |
| `votedActionIdsCount` / `AtIndex` | `votedProposalIds(address,uint256,uint256,uint256,bool)` 分页 | `0xadbd0ed9` |
| `accountVotedActionIdsCount` / `AtIndex` | `votedProposalIdsByMemberId(address,uint256,uint256,uint256,uint256,bool)` 分页 | `0xe6660fee` |
| `accountsByActionIdCount` / `AtIndex` | `voterIdsByProposalId(address,uint256,uint256,uint256,uint256,bool)` 分页 | `0x70959bb8` |
| `votesNumsByAccount(address,uint256,address)` | `votesNumsByMemberId(address,uint256,uint256,uint256,uint256,bool)` 分页，按页回 id 与票数 | `0x8e5dd371` |
| `votesNumsByAccountByActionIds(address,uint256,address,uint256[])` | `votesNumsByMemberIdByProposalIds(address,uint256,uint256,uint256[])` | `0x9b774733` |
| — | `stakedAmountOfVotersByMemberId(address,uint256,uint256)` | `0x8f88d86f` |
| — | `stakedAmountOfVoters(address,uint256)` | `0xb641b6d7` |
| — | `isRoundEnded(uint256)` | `0x7b831c30` |
| — | `initialized()`、`phaseAddress()`、`stakeAddress()`、`submitAddress()`、`memberNFTAddress()` | — |

**保留未改名**：`votesNum(address,uint256)` selector `0x00afdbae`，与旧同名同参。

#### 错误（相对旧代码）
| 错误名 | 触发条件 | Selector |
|--------|----------|----------|
| `AlreadyInitialized()` | 已初始化 | `0x0dc149f0` |
| `ProposalNotSubmitted()` | 该 Proposal 本轮未推举（旧 `ActionNotSubmitted()` 改名） | `0xeaab125f` |
| `CannotVote()` | 票上限为零 | `0xc527094f` |
| `NotEnoughVotesLeft()` | 本轮累计票数超过票上限 | `0xcc1f40e6` |
| `VotesMustBeGreaterThanZero()` | 本次票数为零 | `0xc94f8246` |
| `NotMemberOwner(uint256 memberId)` | 调用者不持有该 memberId（新增） | `0x33393244` |
| `InvalidAddress()` | `init` 的五个依赖地址为零（新增） | `0xe6c4247b` |
| `InvalidTargetDataLength()` | `proposalIds` 为空或与 `votes` 不等长；`targetData` 传入时与 `proposalIds` 不等长（新增） | `0xca104307` |

### 📍 实现参考
```
旧代码：LOVE20TKM/core/src/LOVE20Vote.sol
保留：投票记录结构、增量机制、票上限来源
修改：所有 address 参数改为 uint256 memberId；事件 Vote → Voted
新增：加速快照（stakedAmountOfVoters*）、逐 Proposal 的 Target 回调与 targetData、五个依赖 getter、isRoundEnded
删除：6 个枚举函数（改分页）；memberId == 0 不再由 InvalidMemberId() 承接，沿用 MemberNFT.ownerOf 的错误
```

---

## 6. Mint（修改）

### ✅ 保留逻辑
- 轮次激励池准备：参考 `LOVE20TKM/core/src/LOVE20Mint.sol`
- 治理激励各半分配、加速倍数上限及超限额度取消；BSC 的票数基准和舍入差异见下文。

### 🔄 关键变化

#### 治理激励术语调整
- **旧**：verifyReward（验证激励，50%）+ boostReward（加速激励，50%）
- **新**：voteReward（投票激励，50%）+ boostReward（加速激励，50%）

**机制与舍入差异**：
- 保留各半拆分；旧实现两半均为 `floor(govReward / 2)`，奇数余量留在预留账本；新实现投票池仍向下取整，加速池为 `govReward - floor(govReward / 2)`，奇数余量归加速池。
- 第一部分按投票行为分配（旧称"验证激励"，新称"投票激励"）
- 第二部分按加速质押分配（仍称"加速激励"）
- 2 倍上限机制保持不变

**变更理由**：
- BSC 版无独立验证阶段，投票即治理参与，"投票激励"更准确
- 加速激励名称保持一致

#### 加速质押参与激励分配
- **旧**：加速质押参与治理激励的加速部分分配（50%），并受 2 倍上限
- **新**：继续参与同一 50% 加速激励，并继续受 2 倍上限；BSC 仅把份额归属从地址改为 `memberId`
- **依赖调整**：`stakeAddress` 已从 `init` 参数与接口移除；加速数据来源改为 Vote 的 `stakedAmountOfVoters` / `stakedAmountOfVotersByMemberId` 快照，无需持有 Stake 合约引用。

#### 初始化接口变更
- **参数**：9 参数 → 8 参数，移除 `stakeAddress`
- **Selector**：`0xe5ca3ca3` → `0x8187933a`
- **校验**：新增 `maxGovBoostRewardMultiplier` 上界校验（`0 < x ≤ 1000`），防止溢出；其他参数校验保持不变
- **依赖派生**：`phaseAddress` 由 `init` 从 `voteAddress` 派生并缓存（新增 getter），轮次结束判定直读 Phase、语义同 `Vote.isRoundEnded`；`init` 签名与 selector 不变
- **函数数量**：28 → 27（移除 `stakeAddress()` getter）→ 28（新增 `phaseAddress()` getter）
- **原因**：原 TKM 版本保留 `stakeAddress` 但未使用；BSC 版本加速数据源改为 Vote 快照，该依赖无消费者，已完全删除。


#### 批量铸造
- **新增**：`mintGovRewards(tokenAddress, rounds[], memberId, recipient)`
- **原子性**：批量多轮铸造，任一 Round 失败则整笔回滚
- **长度**：由调用者决定，不设数量上限；超出交易承载能力的失败和 gas 成本由调用者承担，空数组无副作用。

#### 成员查询命名
- **旧版来源**：`govRewardByAccount(address tokenAddress, uint256 round, address account)`。
- **现行接口**：`govRewardByMemberId(address tokenAddress, uint256 round, uint256 memberId)`，selector 为 `0x8c25b309`；取代迁移中间版本的 `govRewardByAccount(address,uint256,uint256)`（`0x5eccfa65`），不保留兼容入口。参数顺序不变。
- **查询语义**：未准备时实时读取 `rewardAvailable()` 计算轮次池并扫描 Vote 冻结结果计算金额；准备后读取准备时冻结的缓存值。未投票返回零金额；已铸造仍返回原金额并标记 `minted = true`；不存在的成员由 `MemberNFT.ownerOf` 回滚。

#### 准备、结算与发射额度
- **取消时点前移**：旧实现首次治理结算时检查并取消空加速池/行动池；新实现准备时按 `totalBoost == 0` / `eligibleProposalVotes == 0` 取消对应池，每轮仅准备一次。零票轮仍发射 `RewardPrepared`，累计账本不变。
- **准备入口**：准备逻辑由治理/Proposal 铸造入口内部触发，不再通过 `IMint.prepareRewardIfNeeded` 暴露公开调用入口。
- **独立状态位**：旧实现用已铸造金额大于零判重；新实现分别按 Proposal、成员保存独立已结算状态，只有销毁额度而无实际铸币的治理结算也不能重做。
- **Proposal 分配**：旧行动激励按验证得分发给账户；新实现按达标 Proposal 的票数占比分配整池，整笔铸给其 Target。门槛从旧式向下取整改为精确比例判定，并要求正票数；达标票数仅在准备时扫描并缓存，零奖励不能领取。
- **发射额度**：正数实际治理激励按成员累积为 `launchCredit`；以铸造前剩余供应量向上取整阈值，换成整数次数并保留余量。社区累计次数达到上限后停止新增次数和额度。

#### `isProposalIdWithReward` 行为变化
- **旧**：纯计算，未准备时也可判定（读取实时票数与门槛）
- **新**：无论已准备或未准备均读取实时 Vote 数据判定；准备后若 `eligibleProposalVotes == 0` 可快速返回 `false`（全轮无达标 Proposal 的缓存优化）
- **理由**：查询准备无关化，与金额查询函数保持一致的实时计算语义

#### 错误回滚顺序调整
- **Proposal 铸造**：新实现「已铸造 → 零值判定」，旧实现「零值 → 已铸造」
- **治理铸造**：新旧一致（先「已铸造」后「零值」）
- **理由**：统一两类铸造的检查顺序，先状态位、后计算；实质差异只在 selector，业务逻辑不变

### 📍 实现参考
```
旧代码：LOVE20TKM/core/src/LOVE20Mint.sol
保留：轮次准备、治理激励各半分配、加速倍数上限与溢出取消
修改：成员身份与查询命名、投票及加速快照基准、奇数余量、Proposal 分配、取消时点、独立状态位
新增：批量治理铸造、发射额度与次数换算
```

---

## 7. Launch（修改）

### ✅ 保留的旧行为

旧 `LOVE20TKM/core/src/LOVE20Launch.sol` 中保留的旧行为：

- `isLOVE20Token` 的登记判定
- `tokenSymbol` 的字节长度口径（UTF-8 字节数等于配置长度；字符集在本版扩展出汉字，见「符号字符集扩展」）
- `tokenSymbol + "@" + parentTokenSymbol` 名称拼法，以及父币符号前 4 字节为 `Test` 时施加的测试网前缀（校验之后施加，实际符号可超出配置长度）
- `launchToken` 的“检查—创建—登记”外部调用骨架

### 🆕 新增设计（旧实现中不存在）

- **发射次数阈值换算与额度结转**：旧 `LOVE20Mint` 只在每次治理激励铸造时对账户计数 `+1`，旧 `LOVE20Launch` 用整数除法反推剩余次数，既没有阈值、也没有额度累计与余数结转。阈值向上取整、余数保留、跨多次阈值属新设计，见 [Mint 的发射额度](https://github.com/LOVE20BSC/matt-gov/blob/36609686281935b5188d44e8bcd5e55852c4d7ec/docs/specs/core/07-mint.md#发射额度的生成)
- **社区次数上限**：每个社区最多产生 `MAX_LAUNCH_COUNT` 次发射
- **次数融合**：`mergeLaunchCount(tokenAddress, sourceMemberId, targetMemberId, count)`
- **分发模式与回调**：`distributor`、`DistributorMode` 与不透明的 `bytes[] distributorData`

### 🔄 关键变化

#### 按 memberId 记录
- **旧**：`remainingLaunchCount[tokenAddress][address]`
- **新**：`remainingLaunchCount[tokenAddress][memberId]`

#### 发射资格
- **旧**：`remainingLaunchCount` 叠加 `Submit.canSubmit` 与 Mint 的铸造计数整除，发射需要推举资格
- **新**：只看 `remainingLaunchCount` 账本与 NFT 当前所有权；`submitAddress` 依赖与 `canSubmit` 门槛删除

#### 次数融合
- **新增**：`mergeLaunchCount(tokenAddress, sourceMemberId, targetMemberId, count)`
- **部分转移**：支持转移指定数量的发射次数
- **单向转移**：调用者只需控制来源 MemberNFT

#### 社区次数上限
- **新增**：每个社区最多产生 `MAX_LAUNCH_COUNT` 次发射
- **达到上限后**：治理激励仍可铸造，但不再增加发射次数

#### 首个代币部署
- `Launch` 构造函数（`LaunchInitParams`）在同一笔部署交易中写入依赖（含 Pair Factory）、发射和供应量参数，直接创建首个代币、**创建首币 Pair**、设置 `minter`、发送首批代币到 Airdrop；登记首币是构造期的最后一步
- `MemberNFT` 的首币绑定移到其自身构造函数：部署脚本从已部署的 `Launch.FIRST_TOKEN_ADDRESS()` 读取真实地址传入
- `Launch` 的分发参数与 Proposal 的 `target + targetMode` 对齐：首币固定使用 Airdrop 和 `NoCallback`；普通发射可使用 `NoCallback` 或 `Callback`
- 构造函数任一步失败则整笔回滚（合约未部署）；成功后不可替换依赖，也不存在第二个首个代币
- Airdrop 来源和 Burn 追溯证据按部署记录保存

#### 符号字符集扩展
- **旧**：`tokenSymbol` 只允许 ASCII，首字符 `A-Z`，其余 `A-Z`、`0-9`
- **新**：在旧字符集上扩展 CJK 统一表意文字基本区 `U+4E00`–`U+9FFF`（三字节 UTF-8 编码）；首字符为 ASCII `A-Z` 或汉字，其余为 ASCII `A-Z`、`0-9` 或汉字；字节长度口径不变

#### 不迁移的业务
公平发射募资与认购领取整块不迁移：`contribute`、`withdraw`、`claim`、`claimInfo`、`LaunchInfo` 的其余 10 个字段、`CLAIM_DELAY_BLOCKS` 全部删除。按发射者或募资状态划分的枚举（`childTokensByLauncher*`、`launching*`、`launched*`、`participatedTokens*`）也删除；代币列表与某社区子币列表保留为分页查询（`tokens`、`childTokens`），符号到地址账本保留为 `tokenAddressBySymbol`（子币符号全局唯一，`TokenSymbolAlreadyExists`），代币地址到父币地址保留为 `parentToken`。后续按 frontend/indexer 需求新增了按 `distributor` 聚合的链上分页查询 `tokensByDistributor`（含首币）；它按首批供应接收地址聚合，与上述「按发射者」枚举不是同一维度，也不恢复被删除的募资状态枚举，决策见 [ADR](../../docs/adr/2026-11-12-distributor-token-list-onchain.md)。

### 📍 实现参考
```
旧代码：LOVE20TKM/core/src/LOVE20Launch.sol
保留：isLOVE20Token、符号的字节长度口径、名称拼法与 Test 前缀、launchToken 骨架
新增：阈值换算与额度结转（见 07-mint）、社区上限、次数融合、分发模式
修改：地址 → memberId，删除 submitAddress 与 canSubmit 门槛；符号字符集扩展出汉字
```

---

## 8. LOVE20Token & Launch（代币创建职责合并）

### ✅ 保留
- ERC20 标准实现
- 代币树结构（parentTokenAddress）
- maxSupply 限制
- minter 权限控制
- Launch 内部代币创建流程

### 🔄 BSC 调整
- Launch 内部创建逻辑接收非零 `distributor`，首批供应量直接铸给该地址
- 删除 SL/ST 实例创建及其 Stake 依赖；Pair 生命周期随 TokenFactory 一起并入 `Launch`，由其在创建每个代币时建池，`Stake` 只在首次质押时读取
- `FEE_SETTLEMENT_RATIO`（旧名 `MAX_WITHDRAWABLE_TO_FEE_RATIO`）与 Pair Factory 地址一并移入 `Stake`：前者原在 `ILOVE20TokenFactory` 和 `ILOVE20SLToken` 各有一份，现只由 `IStake.FEE_SETTLEMENT_RATIO()` 提供；迁移时刻度由「可提取 LP : 手续费 LP」改为按 LP 供应计算的单笔结算比例，当前使用 Pair 有效供应口径（见本文顶部），`1e18` 表示 100%；后者即旧 `ILOVE20TokenFactory.uniswapV2Factory()`，现为 `IStake.pairFactoryAddress()`
- 首个代币依赖 Airdrop 合约分发（来源：LOVE20TKM/burn）
- 删除 `burnForParentToken`、`parentPool()`、`BurnForParentToken` 事件和 `InsufficientBalance` 错误：BSC 版不再由代币合约承担父币赎回，社区手续费中父币的换币与销毁由 `Stake` 结算（见 [Stake](https://github.com/LOVE20BSC/matt-gov/blob/94f66fcc3b67ace116cee8a547e5560adbdf5073/docs/specs/core/04-stake.md)）；`parentTokenAddress` 保留，`Stake` 用它判定代币是否已登记。同时移除随之不再需要的 `ReentrancyGuard` 继承

### 📍 实现参考
```
旧代码：
  LOVE20TKM/core/src/LOVE20Token.sol
  LOVE20TKM/core/src/LOVE20TokenFactory.sol（创建职责已并入 Launch）
保留：完整 ERC20 逻辑、代币树结构
```

---

## 9. Proposal Target（修改）

### 🔄 关键变化

#### 零地址 Target 禁止
- **旧**：允许零地址（激励自动销毁）
- **新**：Target 必须是非零 EOA 或合约
- **理由**：避免遗忘填写导致激励永久丢失

#### Target 模式扩展
- **新增**：`NoCallback` 和 `Callback` 两种模式
- **设计意图**：支持未来业务扩展框架（如 ActionTarget）

### 📍 实现参考
```
旧代码：LOVE20TKM/core（隐式处理）
新增：显式 targetMode 枚举
```

---

## 删除组件

| 组件 | 原位置 | 删除原因 |
|------|--------|----------|
| GroupDefaults | LOVE20TKM/group | BSC 不迁移默认配置 |
| SL/ST Token | LOVE20TKM/core/src/LOVE20Stake.sol | 去凭证化，状态直接归 memberId |
| 地址主体接口 | 所有合约 | 统一使用 memberId |

---

## 实现检查清单

实现时必须确认：

- [ ] 所有业务主体使用 `memberId`，不使用 `address` 作为长期键
- [ ] Stake 不产生 SL/ST ERC20 代币
- [ ] Phase 不包含业务阶段名称（Vote/Join/Verify/Mint）
- [ ] 治理激励拆分为 50% 投票激励 + 50% 加速激励
- [ ] 加速激励有 2 倍上限，溢出部分销毁
- [ ] 发射次数按 `tokenAddress + memberId` 记录
- [ ] 发射次数支持部分融合转移
- [ ] MemberNFT 名称最大长度 32 bytes
- [ ] Proposal Target 不允许零地址
- [ ] 首个代币通过 Airdrop 合约分发

---

## 验收边界

核心验收场景见 `core/09-testing.md` 和组织级 `docs/acceptance.md`。关键变更的专项验收：

1. **MemberNFT 转移**：质押、投票、发射次数的历史不回写，当前未铸造权益由新持有人继续操作
2. **统一解锁**：流动性质押和加速质押必须同时申请、同时等待、同时提取
3. **质押融合**：向非调用者持有的目标 NFT 融合，只增加不减少目标状态
4. **发射次数融合**：部分融合、向非调用者持有的目标 NFT 转移
5. **治理激励拆分**：三段返回值（voteReward, boostReward, burnReward）
6. **批量多轮铸造**：原子性，任一 Round 失败则整笔回滚
7. **Phase 动态校准**：由初始化的 `ADJUST_THRESHOLD` 控制，超过阈值时计算新 currentPhaseBlocks
