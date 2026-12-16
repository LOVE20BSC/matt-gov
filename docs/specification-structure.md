# LOVE20BSC 规格文档结构

本文件规定文档归属和迁移方式；具体写法见 [撰写指南](spec-writing-guide.md)，审查方法见 [审查指南](review-guide.md)，通用开发规则见 [合约开发规范](dev-standards.md)，代码迁移步骤见 [代码迁移规范](migration-standards.md)。

## 单一来源

| 文档 | 职责 |
| --- | --- |
| 当前模块规格 | 本模块的行为、公式和验收；ABI 引用对应代码库 `src/interfaces/` 下的纯 Solidity 接口文件 |
| [CONTEXT](../CONTEXT.md) | 跨仓库术语与领域关系 |
| [仓库清单](repositories.md) | 仓库边界和依赖 |
| [组织验收](acceptance.md) | 跨仓库场景、发布门槛和证据 |
| `CHANGES-*`、`.scratch/`、`review/` | 在 Matt-Gov 集中维护迁移差异、过程票据、跨仓对账与绑定代码提交的历史审查证据，不是当前实现规范 |
| `docs/adr/` | 架构决策与取舍记录，不构成实现规则 |

当前规格与组织约束必须一致。发现冲突应标注并确认，不能由实现者自行选择；理解 BSC 行为不应依赖阅读旧仓库代码。

## 存放与迁移

| 仓库 | 当前规格 | 迁移档案 |
| --- | --- | --- |
| core | [core/docs/specs/](https://github.com/LOVE20BSC/core/tree/main/docs/specs) | [CHANGES-core](specs/CHANGES-core.md) |
| action | [action/docs/specs/](https://github.com/LOVE20BSC/action/tree/main/docs/specs) | [CHANGES-action](specs/CHANGES-action.md) |
| group-chat | [group-chat/docs/specs/](https://github.com/LOVE20BSC/group-chat/tree/main/docs/specs) | [CHANGES-group-chat](specs/CHANGES-group-chat.md) |
| compatibility | [compatibility/SPEC.md](https://github.com/LOVE20BSC/compatibility/blob/main/SPEC.md) | [Core ABI 适配批次](../.scratch/interface-diff/compatibility-batch-transfer.md) |

前三组保留拆分文件、编号和目录内 `README.md`。`compatibility` 采用单份测试规格 `SPEC.md`。现行接口声明随实现迁入各代码库的 `src/interfaces/`。迁出前的声明由 Matt-Gov 的 Git 历史提供。 [固定接口快照](../interfaces/README.md)

当前规格已迁入对应仓库，并由对应仓库维护。Matt-Gov 不保留重复规格正文，只维护迁移地图、票据、旧代码基线、接口对账、`CHANGES-*` 与跨仓审查证据。目标仓库 README 应指向各自仓库内的规格入口，规格行为随源码与测试复核。

## 范围

- `core`：治理、MemberNFT、Phase、基础子币发射；首个代币由 `Launch` 构造函数创建，见 [Launch 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/08-launch.md)。
- `action`：行动模型、执行器共同规则、LP 行动、链群激活、成员首次归属、链群行动与链群服务。规格目录提供合约索引，[开发指南](https://github.com/LOVE20BSC/action/blob/main/docs/developing-an-action.md)从最小执行器逐步介绍扩展能力。现有执行器的业务规则不自动约束其他执行器。
- `group-chat`：群聊业务。
- `compatibility`：外部 WETH、Uniswap V2 兼容 DEX 接口与行为验证；无生产合约，不是业务运行时依赖。
- `launch` 仓库本阶段不创建；外围、部署、集成、前端、批量转账和用户文档仓库使用自身 README、部署或测试说明。

## 变更与验收

代码行为与对应规格在同一提交中更新。跨仓库接口变更同时更新所有受影响规格，在 `repositories.md` 记录影响，并在 PR 中列出各仓库提交；相关集成测试通过后方可验收。

迁移档案可以保留旧名称与历史行为，但不得与目标仓库当前规格、源码和测试并列作为实现依据。
