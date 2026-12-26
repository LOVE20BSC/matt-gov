# BatchTransfer 迁移差异档案

> 2026-12-10 归档。下文保留迁移完成时的测试记录、旧新 ABI 对照、编译基线和事件设计原文。 [Tools 原始 README](https://github.com/LOVE20BSC/tools/blob/aceb3d9c12e73d14b5bc663b3ac13f7536062be4/README.md) · [旧仓 BatchTransfer 接口快照](https://github.com/LOVE20TKM/batch-transfer/blob/5bc194c4cd6cdcd1f437c4203d3c75e1a3a82c1a/src/interface/IBatchTransfer.sol)
>
> 下文命令保留原记录时的 checkout 路径。旧提交提供 Solidity 源码，`out/BatchTransfer.sol/BatchTransfer.json` 为本地构建产物。当前调用方式与部署步骤见 [Tools README](https://github.com/LOVE20BSC/tools/blob/main/README.md)，自有 ABI 见 [IBatchTransfer.sol](https://github.com/LOVE20BSC/tools/blob/main/src/interfaces/IBatchTransfer.sol)。

## 迁移完成记录

- `BatchTransfer` 已完成旧代码基线、重命名、BSC 实现、单元测试四个提交，之后追加一个规范整改提交。30 个用例全通过（27 个合约用例 + 3 个部署脚本 `_validateConfig` 用例），运行时字节码 3,532 字节（EIP-170 上限 24,576）。部署脚本、地址参数文件与部署回归测试均已落地，CI 的五个门禁步骤全部启用。部署入口见 [当时的部署说明](https://github.com/LOVE20BSC/tools/blob/aceb3d9c12e73d14b5bc663b3ac13f7536062be4/script/deploy/README.md)。

## 与旧仓的差异

`BatchTransfer` 迁移自 `LOVE20TKM/batch-transfer@5bc194c`。**这不是纯搬运**：`migration-standards.md` 第二节把「旧代码基线」只当作 diff 起点，第三、四步（BSC 实现、单元测试）才是真正的改造；该文件第三节也写明「不应只因"旧代码如此"就照搬」。因此在迁移的同时按 `error-standards.md` 与 `event-standards.md` 整改了 ABI，并在评审后按使用方的反馈改了几处行为。

本节不登记 ABI 哈希：哈希每次改名都会变，钉在文档里只会变成过期数字（它已经过期过两次）。需要精确对账时现场比：

```sh
forge inspect BatchTransfer abi --json     # 本仓
git -C ../LOVE20TKM/batch-transfer show 5bc194c:out/BatchTransfer.sol/BatchTransfer.json   # 旧仓
```

### BatchTransfer 的变更

**函数：两个入口都新增了 `uint256 gasLimit`，并删除了常量 `NATIVE_TRANSFER_GAS_LIMIT()`。**

| 旧仓 | 本仓 | 原因 |
| --- | --- | --- |
| `batchTransferNative(address[],uint256[])` | `batchTransferNative(address[],uint256[],uint256)` | 每笔转发的 gas 预算从写死的常量改为调用方入参：常量对多签、带 hook 的收款合约过窄，它们需要远超 50,000 gas，而由调用方给值时付 gas 的一方也能自己权衡 |
| `batchTransferERC20(address,address[],uint256[])` | `batchTransferERC20(address,address[],uint256[],uint256)` | 同上，约束的是每笔 `transferFrom` |
| `NATIVE_TRANSFER_GAS_LIMIT()`（getter） | 删除 | 常量已不存在；`gasLimit == 0` 改由新错误 `ZeroGasLimit()` 拒绝 |

函数选择器因此全部改变，集成方必须按新签名调用。

**事件：2 个，全部改名**（topic0 随之改变）。

| 旧仓 | 本仓 |
| --- | --- |
| `NativeBatchTransfer(address,uint256,uint256)` | `NativeBatchTransferred(address,uint256,uint256)` |
| `ERC20BatchTransfer(address,address,uint256,uint256)` | `ERC20BatchTransferred(address,address,uint256,uint256)` |

依据：`dev-standards.md` §5.1 要求事件名用过去式。字段名 `token` 同时改为 `tokenAddress`（`event-standards.md` §6.4），只改字段名不改变类型序列，对 topic0 无额外影响。

**函数参数名：`token` → `tokenAddress`（2 个入口）。** 参数名不进 selector，但它是 ABI JSON 的 `name` 字段，属于集成方 API（`naming-standards.md` §十：`address` 类型的实体参数带 `Address` 后缀）。`batchTransferERC20` 与 `erc20Balances` 的入参同步改名——改的是参数名，不是函数名。

**错误：13 → 14 个。** 未变（选择器与旧仓相同）：`EmptyBatch()`、`ArrayLengthMismatch(uint256,uint256)`、`ZeroRecipient(uint256)`、`ZeroAmount(uint256)`、`NativeValueMismatch(uint256,uint256)`。新增 `ZeroGasLimit()`。其余 8 个改变：

| 旧仓 | 本仓 | 依据 |
| --- | --- | --- |
| `NativeTransferFailed(uint256,address,uint256,bytes)` | `NativeTransferFailed(uint256,address,uint256,bytes32,uint256)` | `error-standards.md` §4：只允许定长标量、地址、枚举、`bytes32`，禁止字符串与动态数组 |
| `ERC20BalanceQueryFailed(address,address,bytes)` | `ERC20BalanceQueryFailed(address,address,bytes32,uint256)` | 同上 |
| `ERC20AllowanceQueryFailed(address,address,address,bytes)` | `ERC20AllowanceQueryFailed(address,address,address,bytes32,uint256)` | 同上 |
| `ERC20TransferFailed(address,uint256,address,uint256,bytes)` | `ERC20TransferFailed(address,uint256,address,uint256,bytes32,uint256)` | 同上 |
| `ERC20InvalidReturn(address,uint256,address,uint256,bytes)` | `ERC20InvalidReturn(address,uint256,address,uint256,bytes32,uint256)` | 同上 |
| `InvalidToken(address)` | `TokenNotContract(address)` | `error-standards.md` §3：`Invalid*` 只用于值本身非法，不用于零值或不存在；依赖无代码用 `*NotContract` |
| `ERC20InsufficientBalance(address,address,uint256,uint256)`（参数 `balance, required`） | `ERC20InsufficientBalance(address,address,uint256,uint256)`（参数 `required, available`） | `error-standards.md` §4：额度类载荷顺序为 `required + available`；选择器不变，只有 ABI JSON 的参数名变 |
| `ERC20InsufficientAllowance(address,address,address,uint256,uint256)`（参数 `allowanceAmount, required`） | `ERC20InsufficientAllowance(address,address,address,uint256,uint256)`（参数 `required, available`） | 同上 |

这两个名字与 OpenZeppelin `IERC20Errors` 的标准错误**同名但选择器不同**（本合约 `0xac083e30` / `0x9cb4340e`，OZ 标准 `0xe450d38c` / `0xfb8f41b2`）：本合约是它们的产生者而不是透传者，本地声明合规；链下按 selector 识别即可，不要按错误名识别。

原 `bytes` 载荷改为 `bytes32` 哈希 + `uint256` 长度（`error-standards.md` 第七节给出的有界形态），排障时仍可按内容哈希核对，但 revert data 长度不再随外部返回数据膨胀。

### 逻辑语义未变的依据

ABI 变了，所以不能再用「ABI 一致」证明行为未变。现在的依据是**迁移时的 23 个用例逐条保留、断言强度未降、全部通过**，加上整改与评审后新增的用例（合计 27 个合约用例 + 3 个部署脚本用例），另有 24 项部署脚本回归。

按变更性质分三类：

- **纯格式**（不影响 ABI 语义）：`emit` 改具名参数形式；多参数 `error` 声明拆行；`IERC20Minimal` 从实现文件抽到 `src/interfaces/`。
- **签名变更**（改变 ABI，不改变行为）：错误载荷与控制流不变的重命名、事件改名、字段与参数改名。
- **行为变更**（本轮评审后新增，明确记录）：`gasLimit` 从常量变入参。这一项有对应测试，且已在上表列明。

**断言强度为什么没降**：原来断言 revert data 里的完整 `bytes`，现在断言同一段数据的 `keccak256` 与长度——内容仍被锁住（哈希碰撞在这些固定短输入上不是现实风险），且**新增**了原来没有的长度断言。事件侧 `expectEmit` 的 topic 与 data 比对保持不变。

## 编译基线

本仓的编译基线是 Solidity `0.8.37`、`evm_version = "osaka"`、`cbor_metadata = false`。旧仓 `batch-transfer@5bc194c` 是 Solidity `0.8.17`，`foundry.toml` 未设 `evm_version`。

三点与本仓不同，都不改变逻辑：

- **`evm_version`**：旧仓未设，Foundry 对 `0.8.17` 解析为 `london` 而非 `paris`（`paris` 要到 solc `0.8.18` 才支持，指定即报错）。`london` 不产出 `PUSH0`，`osaka` 产出，因此字节码不同。
- **编译器版本**：`0.8.17` 与 `0.8.37` 的代码生成本身就有差异。
- **metadata 尾**：旧仓 `foundry.toml` 也写了 `cbor_metadata = false`，但对 `0.8.17` 是**空操作**——`appendCBOR` 是 solc `0.8.18` 才加入的设置，Foundry 传不下去，所以旧仓 runtime 末尾仍有 12 字节的 `a164736f6c6343000811000a`（CBOR 编码的 `{"solc":"0.8.17"}`）。本仓的 `false` 真正剥离了这段。

**本节的数字只用于说明编译基线，不能用来判断行为是否一致。** 本仓的 ABI 与旧仓不同（见上一节），源码也不同，runtime 字节码本来就不该相等；行为是否未变的依据是迁移测试逐条保留并通过（见上一节）。需要具体数值时现场比：

```sh
forge build --sizes                              # 本仓各合约 runtime / initcode
forge inspect BatchTransfer deployedBytecode     # 本仓 runtime 字节码
git -C ../LOVE20TKM/batch-transfer show 5bc194c:out/BatchTransfer.sol/BatchTransfer.json
```

**目标链的指令集**：`evm_version = "osaka"` 让合约用上 `PUSH0`（Shanghai）与 `MCOPY`（Cancun）。BSC 主网（chain 56）已分别于 **2024-01-23** 与 **2024-06-20** 激活 Shanghai 与 Cancun，并于 **2026-04-28** 激活 Osaka；Chapel 测试网（97）更早（2023-12-19 / 2024-04-17 / 2026-03-24）。依据是 BSC 客户端自带的链配置 `bnb-chain/bsc/params/config.go` 中的 `BSCChainConfig` / `ChapelChainConfig`。实测：把链跑在 `paris` 上，本合约连部署都会失败（`EVM error NotActivated`），所以这个依赖是硬的；BSC 三个分叉均已就绪。

## 事件设计：为什么是汇总而非逐笔

`event-standards.md` 有一条「不得用一条汇总事件替代 N 条事实」。**这条规则不适用于本合约**，理由如下，记在这里以免以后被当成疏漏整改：

- 该规则的语境是「批量操作改变协议状态」，要求每条状态迁移都能从事件重建（`event-standards.md` §3.3、§3.4）。`BatchTransfer` **无状态**，不改变任何协议对象，只搬运资产。
- 资产变动本身已被完整记录：ERC20 一侧每笔都有代币合约的 `Transfer` 事件，原生币一侧每笔都是可从交易回执追到的内部调用。本合约再逐笔发一遍是**同一事实由多条日志重复表达**，违反 `event-standards.md` §3.1 的反向要求。
- 本合约的事件只补充 ERC20 `Transfer` 给不出的信息：**这批是谁发起的、总额多少、涉及几个收款方**。它是补充，不是替代。

代价也不小：本仓实测 200 笔原生币批次，汇总事件相对不发事件多 **1,708 gas**，逐笔事件多 **354,203 gas**——逐笔比汇总多 **352,495 gas**，约 **1,762 gas/笔**。（测量方式：同一份源码编译出三个变体，`batchTransferNative` 分别不发事件、发一条汇总、在循环里逐笔发，用 `gasleft()` 差值比较；三个变体的外部调用与转账完全相同。）
