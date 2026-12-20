# LOVE20BSC 跨仓库验收标准

本文件只记录组织级验收维度和证据要求；具体命令由各仓库 `README.md` 提供。

## 验收维度

- **可启动**：按各仓库 README 的前置条件和命令，能在干净工作区启动或运行。
- **可定位**：新人和 AI 能从 README、`AGENTS.md`、`CONTEXT.md`（如有）定位核心模块、入口和测试。
- **可集成**：`anvil` 能按部署脚本独立启动本地链，并完成核心仓库与业务仓库的最小集成路径。
- **可发布**：地址、ABI、网络配置和前端环境变量来源明确；`interface-test` 验收后才能同步到 `interface`。
- **部署可验证**：部署脚本逐项读取并核对每个构造函数注入后的依赖地址和参数；`MemberNFT`、`Vote`、`Mint` 三处预测地址必须在部署后与真实地址一致，验证失败不得接入前端或发布。core 合约构造函数不设调用者限制，也不保存部署者或授予特权：依赖已部署且能从 getter 派生时，构造函数可以读取一次并保存结果；不得调用尚未部署的依赖，预测地址在依赖部署后核对。参数与依赖代码一律以部署期核对结果为准，见[开发规范 §5.4](dev-standards.md#54-依赖注入构造期绑定)。
- **可自审**：负责 agent 在提交前完成第二遍自审，至少检查 diff、测试结果、跨仓库接口和文档同步；不要求外部 reviewer 才能通过。
- **无遗留**：代码、脚本、依赖和文档中不保留本次协议已删除或移出范围的旧组件，除非迁移票据明确标记为历史说明。
- **历史命名隔离**：迁移票据中的旧名称、旧 ABI 和旧实现事实必须明确标为历史讨论；实现只以目标仓库当前 `docs/specs/` 拆分规格和本仓库组织约束为规范依据，票据与地图只用于追溯决策来源。
- **可追溯**：每项通过或失败都有命令、提交、日志或截图等最小证据，并能关联到对应仓库和提交。

## 具体场景验收

下列场景必须通过明确的测试路径验证。每个场景的验收方式、判定标准和测试位置见对应小节。

### Phase 同步幂等
**覆盖要求**：覆盖任意地址首次调用、同一投票 Round 的跨地址重复调用、无推举时主动调用、下一 Round 再次调用，以及 Submit 首个推举触发的重复调用。

**判定标准**：每个投票 Round 最多追加一次观测并最多调整一次；重复调用返回无操作结果，不追加观测、不调整参数、不发事件，且不阻塞 Submit；下一 Round 重新允许同步。

### Proposal 激励闭环
**覆盖要求**：
- 每社区每轮首笔有效投票预留治理池和 Proposal 池。重复预留保持原始池值，零票轮次不预留
- 首票预留、单项查询和结算均无需读取 Vote 的 Proposal 列表
- 达标提案按全轮实投总票数计算份额，未达标提案可逐项释放预留。全轮未达标时最后一笔释放尾差
- 轮末未用加速池由 `burnUnusedBoostReward` 显式释放，治理和 Proposal 结算可独立执行。1,000 个 Proposal 时，显式释放在本地 160,000 gas 预算内完成
- 非 Proposal Executor 的提案奖励铸造拒绝
- 单个 Proposal 的铸造与销毁互斥，重复销毁幂等，结算查询保留实际铸造额或销毁额
- 行动类 `Proposal -> executor -> Mint -> recipient`：Proposal 直接保存 Executor 与模式，Mint 只授权该 Proposal Executor 发起铸造；内置 Executor 通常以自身为 recipient，也可指定另一个非零接收地址，路径上无中间转账
- 铸造失败整笔回滚

**测试方式**：
- 单元测试覆盖 `testFirstVoteReservationFixesBudgetsBeforeReverseSettlement`、`testPreviewAndMintNeverReadTheProposalList`、`testBurnRewardReleasesOnlyTheBelowThresholdShare` 和 `testLastBelowThresholdProposalReleasesTheAllIneligiblePool`。
- 单元测试 `MintTest.testUnusedBoostPoolRequiresExplicitBurn` 验证常规结算和显式销毁独立执行，重复销毁只释放一次。
- 压力测试 `ProposalDoSTest.testBurnUnusedBoostWith1000Proposals` 验证轮末销毁的本地执行预算。
- 集成测试：`action/test/integration/ExecutorCoreIntegration.t.sol` 覆盖 Core 回调、投票与提案奖励铸造路径
- 验收证据：测试日志 + 覆盖率报告（要求该场景分支覆盖率 100%）

**判定标准**：
- 所有列出的单元测试通过
- 集成测试场景执行无失败断言
- Foundry 覆盖率报告显示相关函数分支覆盖率达 100%

### LP 行动执行合约
**覆盖要求**：覆盖旧 `LOVE20TKM/extension-lp` V2 业务在 `action` 中的重写路径，包括 MemberNFT 参与、每笔加入时冻结时间扣减、部分撤回与全额撤回自动退出、完整退出、整笔 Proposal 激励铸造后的内部成员结算/溢出销毁和失败回滚；不验收或迁移 V1 LP 实现。LP 手续费结算属于 `core/Stake`，不由 LP 行动 Executor 承担。

**测试方式**：
- 单元测试：`action/test/LpExecutor.t.sol` 的时间扣减、部分撤回、完整退出、激励结算场景
- 集成测试：`action/test/integration/LpExecutorRealIntegration.t.sol` 覆盖 LP 生命周期、撤回和退出
- 验收证据：对比旧 V2 实现的行为一致性测试报告

**判定标准**：
- 所有 V2 业务场景在新实现中通过
- 时间扣减公式与旧版一致
- 激励结算精度无损失

### 行动公式零值边界
**覆盖要求**：覆盖 LP 时间扣减封顶、`totalEffectiveAmount` 为零，以及治理上限启用时 `totalGovPower` 为零；覆盖链群 `voteAmountTotal`/`totalFinalScore` 为零时不除零且行动激励为零，并验证底层 Proposal 激励仍可独立处理。`govRatioMultiplier == 0` 时不得因治理权为零错误地清零 LP 或服务激励。

**测试方式**：
- 单元测试：边界值参数化测试
- Fuzzing：`action/test/LpExecutorFuzz.t.sol::test_ZeroBoundaries`（零 `totalEffectiveAmount`、零 `totalGovPower`、零 `govRatioMultiplier`）；LP 时间扣减封顶由同文件 `testFuzzJoinDeductionCapsAtAmount` 覆盖
- Fuzzing：`action/test/GroupActionExecutor.t.sol::testZeroTotalScoreBlocksSettle`、`action/test/GroupActionFuzz.t.sol::testFuzzSettleSplitsMatchFinalScore`（链群零 `totalFinalScore` 不除零且行动激励为零）
- 验收证据：Fuzzing 运行报告显示无 panic

**判定标准**：
- 零值输入不触发除零错误
- 激励计算结果符合规格定义
- Proposal 激励与行动激励正确隔离

### 质押融合与激励铸造
**覆盖要求**：覆盖调用者只控制来源 MemberNFT 时，可以把指定社区的治理质押单向融合进他人持有的有效目标 MemberNFT；目标既有资产不能减少。覆盖从流动质押或加速质押入口提高等待期时按现有 LP Shares 原子重算成员和社区治理权；覆盖独立入口 `increasePromisedWaitingPhases`：等值请求返回零增量、`PromisedWaitingPhasesIncreased.govPowerAdded = 0` 且仍记录当轮历史，提高等待期按现有 LP Shares 重算；覆盖融合等待期 `MergeWaitingPeriodNotElapsed`。覆盖同一成员单轮铸造、调用者自行决定长度的 Round 数组批量铸造、逐轮三类结果和任一 Round 失败时整笔回滚；批量接口不设协议长度上限，超出交易承载能力由调用者承担。

**测试方式**：
- 单元测试：`core/test/Stake.t.sol` 的融合场景、等待期提升场景与 `testIncreasePromisedWaitingPhasesEmitsExactEvent`、`testIncreasePromisedWaitingPhasesToSameValueEmitsZeroDelta`
- `core/test/Mint.t.sol` 的单元测试包括 `testGovernanceQueryMatchesMintAndBoost()`、`testBatchMustPreserveMemberOwner()`、`testBatchFailureRollsBackRewardsAndLaunchCounts()` 和 `testEmptyBatchHasNoSideEffects()`
- 验收证据：测试日志显示融合前后状态变化、批量铸造的原子性

**判定标准**：
- 融合后目标资产只增不减
- 等待期提升后治理权立即重算；独立入口的等值请求是零增量写入（事件照发、当轮记录），不是无事件 no-op
- 批量铸造任一 Round 失败则全部回滚

### 单向增加开放与代质押
**覆盖要求**：覆盖「减少 / 处分收敛，单向增加开放」这条鉴权分界在两个方向上都成立。

*增项开放*：非持有人可为任意已存在的 `memberId` 调用 `stakeLiquidity` / `stakeBoost`，只调 `ownerOf` 校验存在、不比较 `msg.sender`；通过 `safeTransferFrom` 从调用者转入资产；目标份额与治理权只增不减。`LiquidityStaked` / `BoostStaked` 的 `caller`（`msg.sender`）与 `memberOwner`（写入时点 `ownerOf` 快照）在「本人直接质押 / 本人经中间合约质押 / 第三方代付」三种形态下取值可区分。不存在（含 `0`）的 `memberId` 回滚 `ERC721NonexistentToken`，不落 `NotMemberOwner`。

*持有人权限*：申请解锁、取回质押、放弃加速质押或流动性质押、从该身份转出质押、投票、推举和铸造治理激励，均须由该身份 NFT 的当前持有人发起。非持有人调用时回滚 `NotMemberOwner`。

*等待期约束*：`stakeLiquidity`、`stakeBoost` 和 `increasePromisedWaitingPhases` 是改变 `promisedWaitingPhases` 的三个入口。前两个增押入口允许任意地址为已存在的 `memberId` 增加质押；当已有质押且调用者不是 NFT 持有人时，入参必须精确沿用现有值，任何不等于现值的请求（包括上调和下调）先回滚 `PromisedWaitingPhasesRewritten`，任意调用者下调现有值再回滚 `PromisedWaitingPhasesDecreased`。空仓的 `stakeLiquidity` 可自由指定等待期（含 `MAX`），`stakeBoost` 因 `NoStakedLiquidity` 不接受空仓。独立入口 `increasePromisedWaitingPhases` 只允许 NFT 持有人调用，要求已有流动性质押；等值请求记录 `govPowerAdded = 0` 的事件。**只有 `LiquidityStaked` / `BoostStaked` 事件带 `prevPromisedWaitingPhases`**；`StakesMerged` 的目标前置值由恒等推导（空仓恒为 `0`、非空仓恒等于 `targetPromisedWaitingPhases`），不补字段。

折算后的剩余资产留在调用者钱包。`Stake.stakeLiquidity` 按实际入池量记账，外围 `LOVE20Hub` 在调用 Stake 之后校验 `liquiditySharesAdded >= minLiquidityShares`，组 LP 路径校验实际铸得的 LP 数量 `>= minLiquidity`。未满足调用者的最小到账约束时整笔回滚。

*放弃质押*：已申请解锁的仓位不得放弃。本轮已推举或投票不妨碍放弃，原推举、票数和投票时记录的加速权不变。放弃加速质押时销毁全部加速代币，保留治理权和融合等待期起点。加速份额归零后才可放弃流动性质押，将相应的可提取 LP 转为费用 LP，扣减流动性本金和治理权。两种操作都不向持有人返还资产。

仓位全部融合转出、完成提款或放弃流动性质押后，清除成员在该社区的当前仓位和融合等待期起点，保留历轮记录。

**测试方式**：
- 单元测试：`core/test/Stake.t.sol` 的代质押、等待期沿用、不存在 `memberId`、折算剩余留在调用者、仓位清理五组场景
- 单元测试：`core/test/StakeAbandon.t.sol` 核对放弃条件、资产去向、治理权与投票记录、费用结算和按社区或成员身份查询的放弃记录
- 单元测试：`core/test/Stake.t.sol` 的事件载荷判别力用例，断言 `caller` 与 `memberOwner` 分叉、`prevPromisedWaitingPhases` 与 `promisedWaitingPhases` 取值可区分
- 验收证据：测试日志显示第三方调用成功且目标份额只增、非持有人改等待期被拒的精确错误、`caller ≠ memberOwner` 的具体地址对

**判定标准**：
- 增项入口对任意已存在的 `memberId` 开放，且只增加目标状态
- 非持有人不能处分质押。持有人放弃后，资产、份额和治理权的变动符合[质押规格](https://love20bsc.github.io/core/specs/04-stake.html#放弃质押)
- 已有仓位的等待期不会被非持有人改写，空仓位可自由指定
- 折算剩余留在调用者手里，滑点容忍度（最多可接受的价格变化）由调用方指定的最小量承担，核心不再自行回滚
- 事件同时提供 `caller`、`memberOwner`、`prevPromisedWaitingPhases`，链下不需 trace 即可还原调用链与代付关系

### MemberNFT 发射次数边界
**覆盖要求**：覆盖本次铸造前剩余供应量的阈值向上取整、只有正数实际治理激励进入 `launchCredit`、剩余供应量为零时不计算阈值、一次治理激励跨过多个完整阈值、整数除法余数继续累计、每个社区达到 `maxLaunchCount` 后停止新增次数和额度、调用者只控制来源 MemberNFT 时向他人持有的目标 MemberNFT 部分融合整数次数但不转移 `launchCredit`、源次数扣减/目标次数增加的原子性，以及次数消耗后不能再次发射。

**测试方式**：
- 单元测试：`core/test/Mint.t.sol` 的 `testLaunchCreditMustUseActualPreMintSupply()`、`testLaunchThresholdMustRoundUp()`、`testLaunchCapRetainsUnconvertedCredit()`
- 单元测试：`core/test/Launch.t.sol` 的账本上限、次数融合、消耗场景
- 验收证据：边界值测试日志

**判定标准**：
- 阈值向上取整正确
- 余数跨次铸造正确累计
- 达到上限后不再增加次数
- 次数融合不携带 `launchCredit`

### 子币发射分发边界
**覆盖要求**：覆盖首个代币由 `Launch` 构造函数（`LaunchInitParams` 构造参数）一次性创建、使用 WETH 且不带分发数据、不消耗发射次数、首币创建后无重复创建入口、普通发射社区与 `parentTokenAddress` 一致、非零 `distributor`、普通发射的 `NoCallback`/`Callback` 两种分发模式、普通发射的 `distributorData` 可空且原样透传、`NoCallback` 下 `distributorData` 被忽略、Callback 回调失败回滚、首币 distributor 为本仓 `AirdropDistributor` 且固定 `NoCallback`、首币含名称和符号的 `GenesisTokenCreated` 事件，以及代币列表与子币列表分页查询、符号唯一性与符号字符集（ASCII 与 CJK 基本区汉字、非法 UTF-8 拒绝）。

**测试方式**：
- 单元测试：`core/test/Launch.t.sol` 的首个代币启动、普通发射场景
- 单元测试：`core/test/Launch.t.sol` 的构造期首币创建和事件场景
- 验收证据：首个代币部署与 `AirdropDistributor` 配置日志（来源链、来源区块、Merkle Root 与首币地址）

**判定标准**：
- `core` 只部署 Launch 一条代币创建路径；`ILaunch` 不暴露独立创建入口，LOVE20Token 仅由 Launch 内部部署
- 首个代币由 Launch 构造函数创建，部署后不存在重复创建入口
- NoCallback 不回调，Callback 成功调用且失败回滚
- 首币发 `GenesisTokenCreated`（无 launcher）；成员发射发 `TokenLaunched`，并在扣减后发 `LaunchCountConsumed`
- 首币创建与依赖绑定在构造期一次完成；`launchToken`、`mergeLaunchCount`、`addLaunchCount` 不重复校验部署状态
- `tokens`、`childTokens` 和 `tokensByDistributor` 按创建顺序分页返回且包含首币，`childTokens(ROOT_PARENT_TOKEN_ADDRESS)` 只返回首币，`tokensByDistributor` 按首批供应接收地址隔离，`offset` 越界返回空数组与真实总数
- 施加 `Test` 前缀后的最终符号重复时回滚 `TokenSymbolAlreadyExists(keccak256(bytes(finalSymbol)))`，`tokenAddressBySymbol` 命中已登记符号
- 子币符号按 UTF-8 字节长度（等于 `TOKEN_SYMBOL_LENGTH`）与字符集校验：首字符为 ASCII `A-Z` 或 CJK 基本区汉字（`U+4E00`–`U+9FFF`），其余为 ASCII `A-Z`、`0-9` 或汉字；长度不符回滚 `InvalidTokenSymbolLength(length, TOKEN_SYMBOL_LENGTH)`，字符集不符回滚 `InvalidTokenSymbolCharacters()`
- `parentToken` 对首币返回 `ROOT_PARENT_TOKEN_ADDRESS`、对子币返回其父币、对未登记地址返回零地址；`isLOVE20Token` 与它一致

### 首币空投分发
**覆盖要求**：覆盖 `AirdropDistributor` 的构造配置（`TOTAL_SHARE = 1e18`、`MAX_SNAPSHOT_URI_BYTES = 256`、首币在构造期完成配置并写入非空 `genesisSnapshotUri`）、回调数据恰为 64 字节、回调鉴权、配置拒绝（零根、起始轮早于当前轮、同一 token 二次配置）、`currentPhase() == 0` 时起始轮至少为 1、配置当前轮当轮可领取与未来起始轮按时开放、`claim` 的六层失败契约与优先级、零份额的链上链下双层拒绝、按剩余份额的比例分配与最后一人清空余额、`claimableAmount` 预检与 `claim` 返回一致、`AirdropConfigured` / `AirdropClaimed` 的字段与 indexed 布局，以及 `airdropInfos` 的分页语义与「不设独立计数入口」。URI 能力另覆盖：`updateSnapshotUri` 的校验顺序与错误集合（存在性 → 鉴权 → 参数）、创世币 `launcherMemberId = 0` 永久不可更新、发射者更新成功与非发射者拒绝、NFT 转手后权限随 `ownerOf` 实时跟随、长度 256/257 边界与空 URI、`AirdropSnapshotUriUpdated` 三字段（含旧值），以及 URI 设置前后 `claim` 的金额与状态完全一致。核对 `snapshotUri` 是 `AirdropInfo` 第 8 字段。`claimableFromRound(tokenAddress)` 应与 `airdropInfo(tokenAddress).claimableFromRound` 一致，未配置时返回 0，配置后跨轮保持不变。

**测试方式**：
- 单元测试：`core/test/AirdropDistributor.t.sol` 的配置、空投铸造、比例分配与 URI 更新场景
- 单元测试：`core/test/AirdropDistributorEdgeCases.t.sol` 的形状、鉴权、轮次、失败优先级与 URI 边界（256/257、空串、未配置 token、NFT 转手）
- 单元测试：`core/test/AirdropDistributorEvents.t.sol` 的三个事件字段与折叠（含 `AirdropSnapshotUriUpdated` 的新值/旧值）
- 验收证据：Merkle 快照（来源链、来源区块、Merkle Root、首币地址）与 `Σleaves == 1e18` 的独立复算记录；前端本地优先、root 匹配时不请求远端，以及本地失效时回退 URI 并经链上校验当前钱包证明的记录

**判定标准**：
- 首币在 `AirdropDistributor` 构造期即完成配置，`Launch` 构造函数不调用回调；首币与子币的 Root、起始轮次、`totalClaimedShare` 相互独立
- 非 `LAUNCH_ADDRESS` 调用 `onTokenLaunched` 回滚 `NotLaunchContract`。分发数据长度错误在解码前回滚 `InvalidDistributorDataLength`
- `claim` 的校验顺序固定为 存在性 → 状态 → 参数 → 账本 → 资格 → 外部，先命中先回滚；`share == 0` 由链上**显式**回滚 `InvalidProof()`，位置在 `ShareExceedsRemaining` 与证明校验之前，不依赖链下生成器，也不出现「空投铸造成功但拿到 0 代币并失去资格」的静默结果
- `claim` 不设调用者限制（`claimer` 即 `msg.sender`，只能给自己空投铸造）；第 8 步算出的 `amount` 不做零值检查，第 9 步写状态先于第 10 步转账。转账失败透传代币回滚数据或返回 `SafeERC20FailedOperation`，`claim` 的错误全集为 5 个自有 selector + 该透传错误
- `amount = floor(balanceOf(this) × share ÷ remainingShare)`；全部份额空投铸造完后当时的合约余额与剩余份额均为零，实际到账按每次领取时余额计算并向下取整
- `AirdropClaimed` 五个字段逐个正确，事件 `remainingShare` 是扣除本次后的值，对应 `AirdropInfo.totalRemainingShare`；`airdropInfos` 含首币、`offset` 越界返回空数组与真实 `totalCount`，且第 8 字段 `snapshotUri` 与 `airdropInfo(tokenAddress)` 的字段一致
- URI 是**发现提示、不是授权**：链上不校验 URI 指向的文件内容与 Root 匹配，也不因 URI 改变调整空投铸造逻辑；设置 URI 前后 `claim` 的金额、状态与事件完全一致。创世 URI 在新部署构造期写入并发出旧值为空的事件，此后不可更新；前端优先使用本地快照，root 一致则不请求 URI，本地失效才回退 HTTP(S) URI；两种来源都比较文件 root 与链上值，再用 `claimableAmount` 校验当前钱包的 share/proof；不匹配则提交前拦截、不展示可空投铸造数量；整文件的证明与份额总和由生成、同步和发布预检验证，前端不重建整棵树；`snapshotUri` 受 256 字节链上上限约束，两个 string 事件字段同界
- `updateSnapshotUri` 的鉴权写在 `onlySnapshotUriUpdater` modifier 且是函数体第一道判定；modifier 第一行是 `TokenNotConfigured` 存在性检查、第二行起才是鉴权，未配置 token 不得落到 `ownerOf(0)` 的 OZ `ERC721NonexistentToken`；`launcherMemberId == 0`（创世币）直接回 `NotSnapshotUriUpdater(caller, 0)`，权限随 MemberNFT 转手实时读 `ownerOf`、不缓存地址
- 快照生成器保证 `Σleaves == 1e18` 精确相等；链上没有 Root 更新、暂停或取回入口

### 发射次数按社区代币维度记账
**覆盖要求**：覆盖首币产生整数次数时只写入首币自身的维度、每次产生次数发一条 `LaunchCountAdded`、每个已登记代币的累计次数各自受 `MAX_LAUNCH_COUNT` 约束，以及 `FIRST_TOKEN_ADDRESS` getter。

**测试方式**：
- 单元测试：`core/test/Launch.t.sol` 的计数与分页场景
- 集成测试：`core/test/integration/MintRealIntegration.t.sol` 的治理铸造后计数落账
- 验收证据：事件日志显示首币维度一条 `LaunchCountAdded`

**判定标准**：
- 每次成功 `addLaunchCount` 只增加对应已登记代币的维度，并发一条 `LaunchCountAdded`
- 每个代币的 `remainingLaunchCount` 成员余额总和不超过其 `issuedLaunchCount`，且 `issuedLaunchCount` 不超过 `MAX_LAUNCH_COUNT`

### MemberNFT 转移归属
**覆盖要求**：覆盖转移前后质押、解锁倒计时、治理激励和行动内部未铸造激励均由当前持有人继续操作；旧持有人不能代铸，历史投票、按 Round 参与历史、已结算激励和事件不回写。

**测试方式**：
- 单元测试：`core/test/MemberNFT.t.sol` 的转移场景
- 集成测试：转移后激励铸造、解锁操作由新持有人执行
- 验收证据：事件日志显示历史不回写

**判定标准**：
- 转移后新持有人可操作未铸造权益
- 旧持有人操作被拒绝
- 历史投票和事件不变

### MemberNFT 铸造和统计
**覆盖要求**：覆盖 `LOVE20 Member NFT`/`Member` 元数据、从 `1` 开始且不复用的 ID、名称 `32 bytes` 上限、UTF-8 与不可见字符校验、ASCII 大小写不敏感唯一性、短名称费用和原子销毁，以及标准 ERC721Enumerable 查询和自转账不会破坏可选的持有人统计。

**测试方式**：
- 单元测试：`core/test/MemberNFT.t.sol` 的名称校验、铸造费用、唯一性场景
- Fuzzing：UTF-8 边界、自转账场景
- 验收证据：Gas 报告显示铸造费用计算正确

**判定标准**：
- 名称校验规则与 `LOVE20Group` 一致（长度调整为32）
- ASCII 大小写不敏感
- 自转账不破坏持有人统计

### GroupAction 参与索引与 Group Chat 主体
**覆盖要求**：覆盖 `isGroupMember` 的归属计数与五条 `joined*` 索引（`joinedGroupIds`、`joinedGroupIdsByMemberId`、`joinedTokenAddressesByGroupIdByMemberId`、`joinedMemberIds`、`joinedMemberIdsByGroupId`）的标准分页语义（`offset` 越界返回空数组与真实总数、`limit` 超剩余按剩余返回、`reverse` 逆序、`limit = 0` 只取总数）与 `totalCount` 一致性，以及 `isGroupMember` 与 `joinedTokenAddressesByGroupIdByMemberId` 的同源一致性；覆盖按轮历史两读（`groupIdsByRound`、`memberIdsByGroupId`）返回目标轮快照且加入阶段结束后稳定；覆盖同一成员跨社区、跨行动参与，Provider-only 参与（`ownAmount = 0`、`providerAmount > 0`）也形成当前归属，退出一个行动但仍有其他关系时归属不变，最后一个关系退出后 `isGroupMember` 才返回假。覆盖四个 typed Manager、普通 owner 管理型 Chat、规则槽位、插件、消息与分页行为；覆盖成员、管理员、发言、提及、黑名单目标和黑名单投票者均按 `memberId` 运行，并确认不存在默认 MemberNFT 映射、默认身份发言入口、地址黑名单/投票/查询或其他地址主体接口，也不存在链群内 NFT 委托。Group Chat 的链群资格以成员名单或 `isGroupMember` 为任一满足；最后一个 GroupAction 归属正常退出后，才失去归属分支。GroupService 没有独立加入、退出或成员登记，其角色只形成奖励领取权，不形成群聊参与权。owner 快照及消息/事件调用地址只用于 NFT 转移有效性和审计，不得成为业务主体。

治理封禁验收覆盖社区群的成员治理权、行动主群和治理群对绑定行动的实投票数、四类自治群聊使用的当前全社区治理权分母、撤票和任何人刷新。`GovVotedBanSource` 在构造时固定 `MIN_SUPPORT_TO_OPPOSE_MULTIPLIER` 与 `BAN_THRESHOLD_RATIO`。分母为正时，支持权重必须严格大于反对权重乘以配置倍率，并达到分母乘以配置比率。`anvil31337_dev` 使用 `10` 倍和 `3e15`（`0.3%`，精度为 `1e18`）。各部署按目标网络参数和链上 getter 核对，测试覆盖严格倍率与最低支持占比的边界。 [治理禁言规格](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/05-gov-voted-ban-source.md) · [Anvil 开发配置](https://github.com/LOVE20BSC/anvil/blob/main/params/anvil31337_dev/group-chat.params)

**测试方式**：
- 单元测试：`action/test/GroupActionExecutor.t.sol` 的参与索引分页与归属计数场景
- 单元测试：`group-chat/test/` 的成员、管理员、黑名单与发言场景
- 集成测试：跨行动参与、最后一个 GroupAction 关系退出后的索引和资格状态
- 验收证据：索引查询日志、Group Chat 资格判断日志

**判定标准**：
- 五条 `joined*` 分页查询的 `offset` / `limit` / `reverse` / `totalCount` 语义符合标准分页契约
- 归属计数在最后一个关系退出后才归零
- Group Chat 无地址主体接口
- Executor 归属判断使用 `isGroupMember`
- GroupService 角色不创建 Group Chat 参与关系

四个 Manager 都通过 `IManagerBase.VOTE_ADDRESS()` 暴露实际 Vote 地址；两个 GroupAction Manager 都通过 `IGroupActionChatManager.SUBMIT_ADDRESS()` 暴露 Submit，其值必须等于 `IVote(VOTE_ADDRESS()).SUBMIT_ADDRESS()`。`TypedManagers.t.sol` 直接断言四个 Vote getter 和两个 Submit getter；部署脚本与独立 `21_check.sh` 从实际部署地址验证全部绑定，`DeployGroupChat.t.sol::testT193_managerExposesActualVoteAndSubmitBindings` 覆盖两个 GroupAction Manager。

### Proposal Executor 模式、重复创建与绑定
**覆盖要求**：覆盖 `NoCallback` 与 `Callback` 对 EOA/合约地址的接受规则、创建/推举/投票回调、`creationData` 原样转发、同一 `tokenAddress + actionId` 的重复创建，以及三个内置 Executor 的实际依赖 getter。`Callback` 模式即使 `creationData` 为 `0x` 也触发；`NoCallback` 不回调。行动创建数据由具体 Executor 自行解析，不存在特殊地址前缀。

**测试方式**：
- Core：`core/test/Submit.t.sol`、`core/test/Vote.t.sol` 的回调、地址和失败回滚场景
- Action：`action/test/LpExecutor.t.sol::testCreateRejectsDuplicateBeforeConfigValidation`、`action/test/GroupActionManager.t.sol::testOnProposalCreatedRejectsDuplicateBeforeConfigValidation`、`action/test/GroupServiceConstructor.t.sol::testOnProposalCreatedRejectsDuplicateBeforeConfigValidation`
- 集成：`action/test/integration/ExecutorCoreIntegration.t.sol::testCallbackFailuresRollBackCoreAndVoteState`
- 验收证据：实际回调参数、事件、依赖 getter 与失败回滚日志

**判定标准**：
- `NoCallback` 接受非零无代码地址且不调用，`Callback` 对无代码地址拒绝
- 创建、推举、投票只回调 Proposal 直接保存的 Executor，不存在中间 Target 路由
- 创建数据原样交给 Executor 解析，不存在 20 字节地址前缀
- 同一 token/action 的重复创建在 Submit 鉴权后、配置校验前回 `AlreadyCreated(tokenAddress, actionId)`
- 三个 Executor 的 `MINT_ADDRESS`、`SUBMIT_ADDRESS`、`VOTE_ADDRESS`、`STAKE_ADDRESS`、`MEMBER_NFT_ADDRESS`、`PHASE_ADDRESS` 与实际依赖一致

### 成员奖励批量边界
**覆盖要求**：覆盖三个内置 Executor 的 `mintMemberRewards(tokenAddress, rounds[], actionIds[], memberId)`。`rounds` 与 `actionIds` 必须等长并按下标配对；鉴权先于形状检查，形状检查先于数量检查；最多 4 项，超限回 `TooManyMemberRewardActions(actual, 4)`；任一元素失败整批回滚，成功返回等长金额数组。

**测试方式**：
- `action/test/MemberRewardBatchLimit.t.sol::testLpRejectsAnOversizedMemberRewardBatch`
- `action/test/MemberRewardBatchLimit.t.sol::testGroupActionRejectsAnOversizedMemberRewardBatch`
- `action/test/MemberRewardBatchLimit.t.sol::testGroupServiceRejectsAnOversizedMemberRewardBatch`
- `action/test/MemberRewardBatchLimit.t.sol::testMemberRewardBatchChecksOwnerBeforeSize`
- `action/test/MemberRewardBatchLimit.t.sol::testMemberRewardBatchChecksArrayShapeBeforeSize`
- `action/test/MemberRewardBatchLimit.t.sol::testMaximumMemberRewardBatchFitsThePublicGasBudget`
- `action/test/LpExecutor.t.sol::testMintMemberRewardsRollsBackAllOnElementFailure`

**判定标准**：
- 非持有人即使提交超限或错形数组也先回 `NotMemberOwner`
- 等长检查先于 4 项上限
- 4 项成功并按输入顺序返回，5 项回滚
- 后续元素失败会回滚此前已结算元素的转账、销毁与状态位

### GroupAction 成员激励无销毁面
**覆盖要求**：GroupAction 成员激励的 `memberReward(...).burnAmount` 与 `MemberRewardMinted.burnAmount` 恒为 `0`，且不存在成员激励销毁状态槽。验证者失职押金的扣罚销毁是独立的 `GroupActionVerify` 结算，不计入成员行动激励销毁。

**测试方式**：
- `action/test/GroupActionExecutor.t.sol::testFullRoundSettleMatchesFinalScore`
- `action/test/GroupActionEvents.t.sol::testMemberRewardMintedEvent`，事件夹具明确断言 `burnAmount = 0`

**判定标准**：
- 成功成员结算不调用行动代币 `burn`
- 成员查询和事件都报告零销毁
- 验证者押金扣罚不会增加 GroupAction 成员激励的销毁账本

### Proposal Executor 回调
**覆盖要求**：创建回调收到 `creationData`。首次和后续推举回调各自收到本次的 `submitData`、记账轮次和推举者。投票回调收到对应提案的 `voteData`、投票者和票数增量。`submitNewProposal` 在同一笔内先调用 `onProposalCreated`，再调用 `onProposalSubmitted`。`Callback` 模式即使数据为 `0x` 也触发。回调失败时对应外层交易整体回滚。

**测试方式**：
- 单元测试：`core/test/Submit.t.sol`、`core/test/Vote.t.sol` 的回调场景
- Mock 合约：模拟回调失败场景
- 验收证据：回调调用次数、参数正确性、失败回滚日志

**判定标准**：
- 创建回调只调用一次
- `submitNewProposal` 同笔内先创建回调、后推举回调
- 回调失败外层交易回滚
- 参数透传无丢失

### 公共验证者与 Round 历史
**覆盖要求**：覆盖自有来源与 Provider 额度来源的加入、追加、部分撤回和全部退出逐笔更新当前 Round；成员可在同一行动混合多个来源，未使用的 Provider 额度留存合约内可退还；Provider 额度授予即存入合约，成员 `join` 只消耗可用额度。Provider 只能撤回自己提供的那部分：`withdrawProviderQuota` 按链群撤回未使用额度（可部分撤回，不改成员参与量），`removeProviderQuota` 收回整笔授权（含已投入部分，总参与量归零时自动退出），且只有该 Provider 当前持有人可调用。**成员退出按资金归属处理：自有资产返还成员，Provider 来源恢复为该 Provider 对该成员的可用额度、不转出合约**，成员可再次用同一额度加入。覆盖同轮多次变更、显式零值退出、最后成员退出移除 Group、无交互 Round 继承最近历史，以及加入阶段结束后不能回写。单个撤回操作：自有 `withdraw` 发 `GroupActionWithdrawn`，`withdrawProviderQuota` 只发 `ProviderQuotaRemoved`（不改参与量），`removeProviderQuota` 对已投入部分发 `GroupActionWithdrawn`、对整笔授权发 `ProviderQuotaRemoved`；成员退出时对自有金额发 `GroupActionWithdrawn`、对每个有余额的 Provider 发 `ProviderQuotaRestored`，再发 `GroupActionExited`；代币量只由 `GroupActionJoined`/`GroupActionWithdrawn` 承载，`GroupActionExited` 不带金额。验证阶段无需前置状态准备交易即可读取目标 Round 历史，验证集合只由目标 Round 历史决定，加入轮结束后停用、恢复或新增链群都不改变该轮验证集合；验证提交按成员历史顺序使用连续游标，每个成员每轮只产生一次新的冷写入。每项行动每轮至多一位当选验证者：得票严格最高者当选，平票保留当前领先者（先达到该票数者），无有效票的轮次没有当选者；投票结束即冻结结果，不需要额外锁定交易。说明更新从下一轮生效，退出时保留当轮票数与领先记录。验证者票数及投票人按轮次与 `verifierId` 记录。同一投票人只占一行，金额累加并与该身份当轮票数对账。取回押金需已退列、当轮未领先且本次质押覆盖的最近三次正式当选均有结果。结清时扣罚并退款给该身份当前持有人。退出当轮结清后可重新入列。已获票者沿用说明和票数，零票者可换新说明。新的质押范围排除旧当选责任。每个成员的 `finalScore = participationAmount × originScore`，再用全行动总 `finalScore` 分配激励，不因所属 Group 不同而改变相同参与量/得分的权重；目标轮未完成验证时行动分配查询返回 `0`。当选者未完成全部验证批次时，本轮行动激励保持为 `0`，底层 Proposal 激励仍可按规则铸造或销毁，且不允许未经授权的其他验证者接管（当选键无超时、无接管，下一轮重新选举）。

**测试方式**：
- 单元测试：`action/test/GroupActionExecutor.t.sol` 的 Round 历史、验证场景
- 单元测试：`action/test/GroupActionJoin.t.sol` 核对不同资金来源的首次加入、追加、部分撤回和资助额度变更，`action/test/GroupActionInvariant.t.sol` 核对连续操作后的余额
- 集成测试：多轮变更、当选者连续批次验证场景
- 验收证据：Round 历史查询日志、验证激励分配日志

**判定标准**：
- Round 历史按加入阶段操作正确记录
- 自有参与量、每位代币提供者的已用额度和每笔授权总额分别为零或达到最低参与量。未用额度可以低于最低参与量。加入和追加时按自有参与量与各笔已用额度之和检查单人上限
- 停用链群的入选轮验证不被阻断
- 未完成验证时行动分配查询为 `0`
- 当选者未完成全部验证时行动激励为 0
- 退出候选名单时保留质押。取回时结算失职扣罚，余款退给 `verifierId` 的当前持有人
- 得票名册中的投票额之和与该候选人的票数一致，当选者的票数与按轮选举查询的 `voteAmount` 一致
- 底层 Proposal 激励独立处理

### Phase 与验证者边界
**覆盖要求**：覆盖 Phase 边界与同步观测分账、最近 10 条观测优先及二分回溯、初始化 `ADJUST_THRESHOLD` 动态校准、首个成功推举自动同步、治理 Round 与 Phase 的一对一映射及历史不可回写；覆盖无当选者、验证者票为零、平票保留当前领先者、候选说明修改从下一轮生效、退出后保留当轮票数和当选记录、当选者连续批次提交与非当选者被拒（`VerifierNotElected`）、`electedRoundsByVerifierId` 只列已结束投票的当选轮次。

**测试方式**：
- 单元测试：`core/test/Phase.t.sol` 的同步、校准场景
- 单元测试：`action/test/GroupActionVerifyFlow.t.sol` 的每轮唯一当选、平票保留领先者与当选历史场景
- 验收证据：Phase 段长快照日志、当选查询与当选历史日志

**判定标准**：
- 动态校准超过初始化的 `ADJUST_THRESHOLD` 才生效
- 每轮每项行动至多一位当选验证者，平票保留当前领先者
- 当选结果由当轮票数决定且不需要额外锁定交易
- Phase 历史不可回写

### 行动轮次统一性
**覆盖要求**：覆盖 `Phase 1..3` 对 LP 行动和 `Phase 1..4` 对 GroupAction、GroupService 的冷启动期，各 Executor 的 `currentVoteRound()`、`currentJoinRound()`、`currentMintRound()` 与适用的 `currentVerifyRound()` 在尚未开始阶段时回滚 `RoundNotStarted` 且不返回 `0`。覆盖 LP 使用 3 阶段模型（投票-加入-铸币），GroupAction 使用 4 阶段模型（投票-加入-验证-铸币）。GroupService 提供基座 Round 查询，但不提供参与量查询，也不登记成员或持有参与资产。角色结果复用链群行动同轮验证。全局 Phase 为 p 时，投票 Round 为 p，LP/GroupAction 加入 Round 为 p-1，LP 铸币 Round 为 p-2，GroupAction/GroupService 验证 Round 为 p-2、铸币 Round 为 p-3。GroupService 的 `currentJoinRound()` 不创建服务成员，也不改变链群行动的参与资产。

**测试方式**：
- 单元测试：`action/test/LpExecutor.t.sol`、`action/test/GroupActionExecutor.t.sol`、`action/test/GroupServiceConstructor.t.sol::testRoundGetters` 和 `action/test/GroupServiceEdgeCases.t.sol` 的 Phase 1-3/4 查询场景
- 集成测试：LP/GroupAction 在同一 Phase 的投票和加入 Round 一致性，以及服务行动读取被服务 GroupAction 同轮验证结果的结算场景
- `action/test/GroupActionVerifierStakeHistory.t.sol` 覆盖链群行动的质押快照，包括 Phase 1 的历史键 `0`、当轮余额更新与早期快照、未撤回押金全额、成功撤回含销毁部分的整笔扣除，以及退款转账失败回滚。
- 验收证据：Round 计算日志

**判定标准**：
- Phase 1-2 查询 LP 铸币 Round 回滚 RoundNotStarted
- Phase 1-3 查询 GroupAction 铸币 Round 回滚 RoundNotStarted
- 相同 Phase 下，三类行动的投票 Round 相同，LP 与 GroupAction 的加入 Round 相同；GroupService 的兼容 `currentJoinRound()` 不形成服务加入
- GroupAction 和 GroupService 的验证、铸币 Round 对齐
- GroupService 不执行独立验证，链群行动激励查询自行处理同轮验证条件
- 各 Executor 经 `IActionExecutor` 提供 `currentVoteRound()`、`currentJoinRound()`、`currentMintRound()`；GroupAction / GroupService 另提供 `currentVerifyRound()`

### LP 兼容性
**覆盖要求**：覆盖目标 Uniswap V2 兼容 DEX 的 Factory/Pair/Router 在 `Stake` 场景下的 LP Shares 铸造、`sqrt(k)` 手续费重分类、结算阈值、结算不重复扣减 `withdrawableLp`、兑换报价、储备/基线更新、按份额提取和失败回滚；不得仅以 ABI 可编译作为兼容性结论。

**测试方式**：
- 单元测试：[`CompatibilityProbe.t.sol`](https://github.com/LOVE20BSC/compatibility/blob/main/test/CompatibilityProbe.t.sol) 的 `test_10_stakeReplay` 与 `test_11_offRatioDeposit`
- 对比测试：与 Uniswap V2 参考实现的数值一致性
- 验收证据：兼容性测试报告、目标网络实测日志

**判定标准**：
- LP Shares 计算与 Uniswap V2 一致
- 手续费重分类公式正确
- 失败场景正确回滚

### GroupService 结算

**覆盖要求**。按[链群服务规格](https://love20bsc.github.io/action/specs/06-group-service-executor.html)分别核对贡献来源、治理权上限和实际结算的代币。

- **社区选择**。行动社区可以是提案社区自身，也可以是同一 Launch 登记的父币、子币、孙币或其他分支的社区。分别测试零地址和未登记的代币。
- **跨社区结算**。让链群主在两个社区的治理权占比不同。第 N 轮按行动社区的链群贡献计算预算，按该社区第 N+2 阶段结束时的治理权占比封顶。核对四类角色的激励和封顶销毁额均以提案社区的代币结算。链群停用后仍可结算已参与轮次。
- **行动记录**。核对验证完成时登记的行动激励总额和公共验证者权重。按 `verifierId` 核对候选人质押与验证结果，含零票候选人。若参与资产为 LP 等其他代币，用行动社区代币地址和链群行动编号查询 `joinTokenAddress`。
- **分账与取整**。覆盖 0 至 `MAX_PROVIDER_LAYERS` 层。逐层核对预算、各项行动的份额和缺少上游时归入链群主的贡献。合伙人按行动分别取整，链群主按层汇总贡献后取整。覆盖合伙人分账比例合计为 100% 时的余额和执行器中的取整尾差。
- **铸造与去重**。同一链群、同一行动的多层代币提供者激励合并铸造，发出一条 `ProviderPaid`。指定明细重复铸造或金额为零时，分别回滚 `ProviderRewardAlreadyMinted`、`ZeroProviderReward`。汇总铸造只处理剩余份额。
- **零值边界**。当轮未登记行动激励或服务激励为零时，成员铸造回滚 `MemberRewardPoolEmpty`，不消耗提案预留额度。预算为正但成员没有角色权重时回滚 `ZeroRewardWeight`。链群主只有封顶差额待销毁时仍可结算。
- **分页与批量**。代币提供者与合伙人先按链群、再按链群行动分页，已结算项保留。批量铸造时，`sourceActionIds[]` 与 `groupIds[]` 等长并按下标配对，最多 32 项。超限回滚 `TooManyRewards(actual, 32)`，任一项失败整批回滚。
- **规模与费用**。覆盖 10,000 人各参与 10 个行动，比较一层与全部层的铸造费用，检查首次批量写分后能否分小批继续验证。统计准备批次可缩至一项。若 A、C 已铸造，准备 A、B 的统计后只支付 B。其他服务提案可复用同一份链群行动统计。

**测试方式**：
- 单元测试：`action/test/GroupServiceSettlement.t.sol`（治理上限与零值边界）、`action/test/GroupServiceEvents.t.sol`（事件还原）、`action/test/GroupServiceProviderIncentives.t.sol`（代币提供者预算、批量与去重）、`action/test/GroupServiceProviderRewardPages.t.sol`（候选分页）和 `action/test/GroupServicePartners.t.sol`（合伙人分账与取整）
- 无加入面：`action/test/GroupServiceEdgeCases.t.sol::testServiceHasNoJoinOrExitRegistrationSurface`；无参与量查询：`action/test/GroupServiceEdgeCases.t.sol::testServiceHasNoParticipationQuery`；错误用例：`action/test/GroupServicePartners.t.sol::testSetPartnersRejectsUnknownSourceAction`
- 创建准入：`action/test/GroupServiceConstructor.t.sol::testOnProposalCreatedAcceptsAnyLaunchedToken` 与 `testOnProposalCreatedRejectsNonLOVE20Token`；跨社区部分封顶：`action/test/GroupServiceEdgeCases.t.sol::testSettlementServesACommunityWithoutADirectRelation`
- 边界用例：`publicVerifierRatio == 0` 与 `== 1e18` 都在创建回调回滚 `InvalidRatioForPublicVerifier(value)`，保留两条回滚断言日志
- 验收证据：结算金额分配日志、精度验证日志

**判定标准**：
- 行动社区代币须通过执行器绑定的 Launch 的 `isLOVE20Token` 校验。零地址回滚 `ZeroActionTokenAddress`，未登记的非零地址回滚 `ActionTokenNotLOVE20Token`
- 公共验证者比例严格大于 0 且小于 100%。代币提供者各层比例可为零，合计不超过 100%
- 四类角色无需另行加入链群服务。跨社区结算时不用提案社区的治理权替代行动社区的治理权
- 各项激励按规格规定的顺序向下取整。四类角色应得激励与封顶销毁额之和不超过服务提案的当轮激励
- 事件流与结算、销毁的资产变化一致

### 外部依赖兼容性
**覆盖要求**：`compatibility` 必须分别对本地 Uniswap V2/WETH9 参考实现和每个准备部署的目标网络 profile 的 WETH、Uniswap V2 兼容 DEX（如 PancakeSwap）的 Factory/Pair/Router 执行测试，覆盖接口返回值、Pair 创建和 LP 铸造/销毁、Swap 手续费与储备变化、Router 报价和实际输出、Token 顺序、失败回滚及协议计算所需的 `sqrt(k)` 数据；测试记录目标链、合约地址、区块高度和提交，任何未验证的外部地址不得进入对应 BSC 部署配置。

**测试方式**：
- 单元测试：`compatibility/test/*.t.sol` 按目标网络分组
- 集成测试：实际网络 fork 测试
- 验收证据：每个目标网络的兼容性报告

**判定标准**：
- 每个目标网络通过全部兼容性测试
- 测试报告包含合约地址、区块高度
- 未验证地址不在部署配置中

## 证据记录

每次 BSC 发布或候选发布，在本文件追加一条记录，至少包含：日期、目标网络、涉及仓库和提交、执行命令、结果、失败项及后续处理票据。
