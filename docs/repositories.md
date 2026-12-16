# LOVE20BSC 仓库清单

组织级清单只记录仓库边界、主要依赖和当前状态；具体实现说明与测试命令放在对应仓库的 `README.md`。

## 旧代码基线

所有迁移规格引用的旧代码提交集中定义在这里。正文只写 `LOVE20TKM/<repo>/<path>`；审查时按下表补足提交哈希。除非本表更新，正文中的旧代码来源版本不变。

| 旧仓库 | 固定提交 |
| --- | --- |
| `LOVE20TKM/core` | `0e3efcc13a7b9e202033f62e4858795bf43b557e` |
| `LOVE20TKM/extension` | `92684fa3ad42a881bba883bc8458c80faf2bc4f2` |
| `LOVE20TKM/extension-group` | `37cf53e0544f4bb03b0625448175ae9638f82dc3` |
| `LOVE20TKM/extension-lp` | `e05c8770aa2ecbd63d0bc685b560bb41634d8875` |
| `LOVE20TKM/group` | `2eb6d6c8d48bf6dd382efa5887124a2c3c722fd9` |
| `LOVE20TKM/group-chat` | `ce21ea8f29b3750421876ae649fa7d919fe42cff` |
| `LOVE20TKM/burn` | `b26fd9c6d0a5554feca50274c642b1516d9e02a5` |
| `LOVE20TKM/batch-transfer` | `5bc194c4cd6cdcd1f437c4203d3c75e1a3a82c1a` |

## 当前仓库

| 仓库 | 定位 | 主要依赖 | 当前状态 |
| --- | --- | --- | --- |
| `matt-gov` | 组织治理、迁移决策和验收记录 | 无 | 活跃 |
| `core` | 核心治理、`MemberNFT`、`Phase` 和基础子币发射能力 | `libs`、OpenZeppelin Contracts、外部 Uniswap V2 兼容 DEX 的 `Factory`/`Pair`/`Router` 接口 | 活跃；核心合约、接口与测试均已提交 |
| `libs` | 跨仓库共享的 Solidity 原语（有序历史索引、集合、按轮历史与分页） | 无 | 活跃；由 `core` 固定为子模块，`action`、`group-chat` 经上游嵌套依赖使用 |
| `compatibility` | 外部 WETH 与 Uniswap V2 兼容 DEX 测试 | 外部 WETH、Factory、Pair、Router 和本地 Uniswap V2 参考实现 | 进行中；PancakeSwap 兼容性验证已完成（BSC 主网与测试网），已建立 Git 仓库 |
| `dex` | 独立部署的 Uniswap V2（`Factory`、`Pair`、`Router02`），上游源码零修改、永久关闭协议抽成 | 固定提交的上游 Uniswap `v2-core`/`v2-periphery`/`solidity-lib` 子模块 | 活跃 |
| `action` | LP、GroupAction 和 GroupService Executor，及共享的 GroupManager、GroupMemberRelation | `core`（`libs`、OpenZeppelin 经 `core` 传递） | 三类 Executor 直接绑定 Proposal |
| `group-chat` | 链上群聊、发言规则和四类自治群聊 | `action`（`core`、`libs`、OpenZeppelin 经 `action` 传递） | 由对应合约和规格维护 |
| `interface-dev` | BSC 前端的开发、集成与发布入口 | 各合约仓的 ABI 与网络地址簿 | 前端和应用文档在此维护 |
| `interface-test` | 前端测试环境发布仓 | `interface-dev` 的待验收版本 | 由 `interface-dev` 发布流程更新 |
| `interface` | 前端正式环境发布仓 | `interface-dev` 已经测试环境验收的版本 | 由 `interface-dev` 发布流程更新 |
| `periphery` | 协议外围调用与便利入口 | `core` | `LOVE20Hub` 提供双边流动性质押、组 LP 与报价 |
| `anvil` | 本地区块链集成测试编排（旧名 `love20-anvil`；当前工作区目录为 `anvil/`） | `core`、`action`、`group-chat`、`libs`、`dex`、`periphery`、`tools`（均为只读输入） | 活跃；本地部署同时部署 `BatchTransfer` 与 `LOVE20Hub` |
| `docs` | BSC 版协议对外公开文档 | 各业务仓库 | 活跃；公开仓库与文档站已启用 |
| `tools` | 不依赖协议部署合约、功能单一的独立工具合约 | 无 | 活跃；`BatchTransfer` 已迁移并通过测试 |

`docs` 为社区成员发布 Core、Action、Group Chat 的规则和正式术语。[文档仓库](https://github.com/LOVE20BSC/docs) · [公开文档站](https://love20bsc.github.io/docs/)

开发规格与 ABI 分别从对应仓库的 `docs/specs/` 和 `src/interfaces/` 进入。各仓维护部署脚本与发布配置，`anvil` 提供聚合的本地集成入口。[文档地图](document-map.md)

`launch` 本阶段暂不创建。`core` 负责基础子币发射流程，包括发射次数账本、次数融合、次数消耗和子币创建；公平发射后的复杂分配机制未来需求明确后再另建独立代码库。

`compatibility` 只保存外部依赖兼容性测试、参考实现夹具、目标网络地址清单和测试证据，不提供生产合约，也不作为 `core` 的运行时依赖。它验证接口和实际状态/数值行为，尤其是 WETH、Uniswap V2 兼容 DEX（如 PancakeSwap）的 Factory/Pair/Router 与 Uniswap V2 参考实现的差异；测试通过后才允许把对应外部地址用于 BSC 部署。

### 提案与发射回调的跨仓影响

- `core` 定义创建、推举、投票和发射的回调接口。Proposal 直接保存 Executor 地址与模式，Callback Executor 实现提案回调。`action` 的三个内置 Executor 直接实现该接口，但其他应用可以独立实现自己的业务接口。[Core 回调约定](https://github.com/LOVE20BSC/core/blob/main/docs/specs/01-common-rules.md#executor-与同步回调) · [Action 执行器共同规则](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)
- `periphery` 锁定 `core`，`group-chat` 锁定 `action`。接口变化后核对 `anvil` 的部署编排与 ABI 导出，以及 `interface-dev` 的接口同步和调用验收。[前端开发和发布说明](https://github.com/LOVE20BSC/interface-dev/blob/main/README.md)

### 外围仓库的划分规则

新增合约归属哪个仓库，按它**是否依赖协议已部署的合约**判断，这条规则决定仓库边界而不是按合约功能命名：

| 类别 | 判据 | 依赖 | 例子 |
| --- | --- | --- | --- |
| `periphery` | 依赖协议已部署的合约，可随时替换，提供聚合查看或便捷交互 | `core` | viewer、hub（`LOVE20Hub`） |
| `tools` | **不**依赖协议已部署的合约，功能单一 | 无 | `BatchTransfer` |
| 业务库 | 功能复杂、多合约协作，一库一仓 | `core`、`action` | `group-chat` |

判据的关键后果：`tools` 的合约**不随协议升级而返工**，所以先建、先稳定；`periphery` 的合约读取协议状态，必须等它依赖的接口定稿后再建。「可随时重新部署」不构成归入外围的理由——读写协议状态的合约即便能重新部署，旧地址仍然在写协议状态，这类合约按普通协议组件处理，不按外围处理。

`tools` 与 `periphery` 的边界是一条编译期事实：`periphery` 的合约 `import @core/`，`tools` 的合约不 import 任何协议合约。`UniswapV2Zap` 取消后其 swap / 折算能力并入 `periphery` 的 `LOVE20Hub`（组 LP、质押、报价，各按 ERC20 / 原生币拆分支），`tools` 只剩 `BatchTransfer`。`tools/src/interfaces/` 里的 `IUniswapV2Factory` / `IUniswapV2Pair` / `IUniswapV2Router02` / `IWrappedNative` 随 Zap 一并迁入 `periphery`，不在两仓维护副本。

**`LOVE20Hub` 的一条登记例外**（[ADR 2026-11-14](adr/2026-11-14-periphery-hub-dual-sided-and-generic-lp.md)）：Hub 内部有两条路径，范围不同——**流动性质押**限定「已注册社区币 ↔ 它的 parent」（读 `Launch` / `ILOVE20Token` / `Stake`），**一键组 LP** 不限代币对（不读任何协议合约，pair 由 DEX factory 派生）。后者的实现本身不依赖 `core`，却与前者同居一个合约，故整个 Hub 仍 `import @core/`、整体归 `periphery`。不把组 LP 拆出去，是因为拆分会把 `UniswapV2Zap` 复活成第二个合约 + 第二套部署（[ADR 2026-11-13](adr/2026-11-13-periphery-hub-single-token-staking.md) 已否决）。判据不变：**判据针对「合约是否依赖协议合约」，Hub 整体依赖，故整体归 `periphery`**；例外只说明「同一合约内可以有一条不依赖协议合约的路径」，不构成新的仓库类别。

**一键部署入口按「该仓库的已部署合约集合是否冻结」判定**，判据与理由见 [ADR 2026-11-13](adr/2026-11-13-periphery-hub-single-token-staking.md)，落地规则见 [开发规范 §6.1](dev-standards.md#61-deploy-脚本)：集合冻结的仓库允许全仓统一 `one_click_deploy.sh`；未冻结或按设计会持续新增独立合约的仓库只按模块给 `one_click_deploy_<x>.sh`，不设全仓入口。`periphery`、`tools` 属后者：每个模块自带 `one_click_deploy_<x>.sh` 与自己的参数文件、地址文件、`NN_*_<x>.sh` 步骤脚本，编号在仓内按模块分段（`11`/`21`/`31`、`12`/`22`/`32`）。`core`、`action`、`group-chat`、`dex` 是否允许全仓入口，由各自「合约集合是否冻结」的验收结论判定，不按仓库名单预先钉死。

本地链编排实际在 `anvil/` 仓库（旧名 `love20-anvil`，工作区并无同名目录）：它把 `core`、`action`、`group-chat`、`libs`、`dex`、`periphery`、`tools` 作为只读输入编译部署。`DeployLocal.s.sol` 在协议栈末尾部署 `BatchTransfer` 与 `LOVE20Hub`，并把两个地址写入地址簿。

旧 `LOVE20TKM/extension`、`LOVE20TKM/extension-group` 的业务迁入 `action`；旧 `LOVE20TKM/extension-lp` 仅迁移 V2 LP 业务，重写为 `action` 内的 LP 行动执行合约，V1 LP 实现及旧 LP 工厂不迁移。`burn`、未部署的 `chat` 和外部 `v2-periphery` 不在本组织清单中。首币的 `distributor` 为本仓库的 `core/src/distributor/AirdropDistributor.sol`。首币空投的份额数据来源于旧 `LOVE20TKM/burn` 记录在链上的销毁活动结果（来源链 ID、来源区块、来源地址与份额快照）；部署记录必须公开记录实际使用的来源链、来源区块、Merkle Root 与首币地址，使任何人可独立复算。

旧 `LOVE20TKM/group` 仓库中已部署且仍需要的 `LOVE20Group` 只迁移合约级实现，并入 `core` 后重命名为 `MemberNFT`；旧 `LOVE20Group` 是成员身份 NFT，不是“群”的 NFT，改名即为消除该误解——链群以 `groupId` 为业务标识，不存在第二套 GroupNFT 身份。`GroupDefaults` 属于地址到默认 NFT 的便利映射，BSC 版不迁移、不部署；不新增独立的 `group` 代码库。旧 `GroupDelegate` 不进入 `core`，也不进入 BSC 版：群聊授权只认 NFT 当前持有人，代理需求留给上层托管合约，见 [ADR-005](adr/005-remove-group-chat-delegation.md)。
