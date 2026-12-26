# 三层 ABI 对账收口

本文件记录迁移实施前的 ABI 核对与开工判定。现行接口及迁出前各层声明见[接口索引](../../interfaces-snapshots.md)，旧协议版本见[旧代码基线](../../migration-records/README.md#旧代码基线)。各层的符号来源与去向见 [Core](core.md)、[Action](action.md) 和 [Group Chat](group-chat.md) 对账。

## 机器统计

分层接口表按各文件的自有声明计数。完整 ABI 校验另行展开继承成员。旧侧统计排除 `LOVE20TKM/group-chat/src/interfaces/external/` 和 `LOVE20TKM/core/src/uniswap-v2-core/interfaces/`。

下表可在以下版本核对。Core 取 `src/interfaces/` 顶层 `.sol` 文件，Action 和 Group Chat 取 Matt-Gov 当时的接口树。 [Core `5b77c9c`](https://github.com/LOVE20BSC/core/tree/5b77c9c7b7fa2926b7f528ec01d05bcb9a24f367/src/interfaces) · [Action `20a9d03`](https://github.com/LOVE20BSC/matt-gov/tree/20a9d03428c573d8a47727ffaf38504589c91ff5/interfaces/action) · [Group Chat `20a9d03`](https://github.com/LOVE20BSC/matt-gov/tree/20a9d03428c573d8a47727ffaf38504589c91ff5/interfaces/group-chat)

| 层 | 新文件/接口 | 新函数 | 新事件 | 新错误 |
| --- | ---: | ---: | ---: | ---: |
| Core | 10 / 26 | 153 | 23 | 77 |
| Action | 10 / 24 | 100 | 22 | 66 |
| Group Chat | 12 / 23 | 139 | 23 | 76 |
| **合计** | **32 / 73** | **392** | **68** | **219** |

Action 在 `20a9d03` 的 10 个文件中有 66 条错误声明，与表格一致。原说明句曾写为 65。拆分 `IGroupActionExecutorErrors` 与增补 `initialized()`、销毁入口前，Action 一行记录为 5 / 9、137 / 24 / 72。`IGroupActionIndexes` 由 51 个索引函数收敛为 4 条查询后函数数由 146 降至 97，`IGroupActionExecutor` 再按实现模块拆出 `IGroupActionJoin`、`IGroupActionVerify`、`IGroupActionManager` 三个接口文件，保持同一 ABI 集合。三层统计曾用 27 / 55 / 412 / 69 / 215 这组数字，可在[原始对账](https://github.com/LOVE20BSC/matt-gov/blob/20a9d03428c573d8a47727ffaf38504589c91ff5/.scratch/interface-diff/abi-reconciliation.md)追溯取样口径。

旧侧按仓库原始接口目录统计如下（去除 `group-chat` 的 external 镜像和 `core` 的 Uniswap V2 外部接口）：

| 旧仓库 | 函数 | 事件 | 错误 |
| --- | ---: | ---: | ---: |
| `LOVE20TKM/core` | 201 | 33 | 83 |
| `LOVE20TKM/extension` | 59 | 13 | 24 |
| `LOVE20TKM/extension-group` | 178 | 12 | 59 |
| `LOVE20TKM/extension-lp` | 6 | 0 | 3 |
| `LOVE20TKM/group` | 69 | 20 | 37 |
| `LOVE20TKM/group-chat` | 142 | 22 | 68 |
| **合计** | **655** | **100** | **274** |

旧侧完整总数与 [`README.md`](README.md#规模对比) 一致。三层新接口的统计按当前文件归属计算；旧接口按仓库列出，具体去向由分层差异表逐项说明。

## 对账状态

| 层 | 函数 | 事件 | 错误 | 结构体/枚举 | 状态 |
| --- | --- | --- | --- | --- | --- |
| Core | 每个旧声明均有保留、改名、改参、删除或新增去向；分层统计仅计自有声明，完整 ABI 另展开标准继承成员 | 字段级差异已列 | 三个 Submit selector 已保留，其余已列 | `Action*` → `Proposal*`、Stake 账本重构 | **已完成** |
| Action | 单例作用域、`memberId` 化和参与索引改标准分页已列 | Executor 事件已列 | 旧 GroupJoin/Manager/Verify 错误已列 | GroupConfig、VerifierApplication 已列 | 已完成 |
| Group Chat | 地址主体删除、管理器合并和索引保留已列 | 审计地址与 memberId 差异已列 | 三个 scope/ban 适配接口已补回 | ChatInfo、Message、RoundSpan 已列 | 已完成 |

## Submit selector 裁决

`LOVE20TKM/core/src/interfaces/ILOVE20Submit.sol` 的以下旧错误已保留到新接口，触发条件与旧实现一致：

| 旧错误 | 当前情况 | 实现影响 |
| --- | --- | --- |
| `CannotSubmitAction()` | `canSubmit`/`submit` 的门槛或资格不足 | 固定旧 selector |
| `AlreadySubmitted()` | 同一 Proposal 同轮重复推举 | 固定旧 selector |
| `OnlyOneSubmitPerRound()` | 同一成员同轮再次推举 | 固定旧 selector |

本轮裁决：保留 3 个旧 selector，作为 BSC 的专用错误；已同步接口、规格和差异文档。

## 开工判定

- [x] 旧提交已固定，旧仓库未修改。
- [x] 新接口使用统一的 BSC Solidity 版本 `0.8.37` 全量编译通过；标准依赖继承成员按完整 ABI 口径另行展开。
- [x] 三层函数、事件、错误均有差异文档和删除理由。
- [x] Submit 三个错误 selector 完成裁决并同步 ABI、规格和差异文档。

三层 ABI 对账内容已完成；上述统计和继承例外已按当前接口目录重算，待审查者确认后重新冻结。
