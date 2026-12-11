# LOVE20BSC Matt Governance

本仓库是 LOVE20BSC 迁移过程资料的唯一维护位置，并维护组织级协作与跨仓决策资料。

旧组织到 BSC 组织的迁移地图、旧代码固定基线、仓库迁移矩阵、接口对账、迁移差异、工作票据和按提交绑定的跨仓审查记录都集中在本仓。业务代码仓只维护当前实现所需的开发、使用、测试与部署文档，不复制迁移过程记录。

开始查找文档时先看[文档地图](docs/document-map.md)，它说明公开说明、开发规格、决策记录、评审证据和各代码仓资料的职责与入口。

## 范围

- 旧组织到新组织的仓库迁移、合并、删除和归档决策
- 跨仓迁移流程、旧代码基线、接口对账、迁移差异与过程记录
- 跨仓库协议设计、依赖关系、发布顺序和验收标准
- Wayfinder 决策地图、票据和已确认结论
- 组织级协作规范、CONTEXT 和 ADR

## 不放在这里

- Solidity、TypeScript 或前端业务代码
- 各代码库自己的详细业务文档和测试
- 只影响单个代码库的普通问题

## 当前地图

- [LOVE20BSC 文档地图](docs/document-map.md)
- [LOVE20BSC 协议与组织迁移地图](.scratch/bsc-protocol-migration/map.md)
- [LOVE20BSC 仓库清单](docs/repositories.md)
- [LOVE20BSC 跨仓库验收标准](docs/acceptance.md)
- [规格文档撰写指南](docs/spec-writing-guide.md)
- [规格文档审查指南](docs/review-guide.md)
- [合约开发规范](docs/dev-standards.md)
- [代码迁移规范](docs/migration-standards.md)

## 迁移资料入口

旧组织到 BSC 的开发迁移档案集中在 Matt-Gov。旧链发行、销毁活动和首币份额的公众沿革由 Docs 维护。 [首币公平发射](https://github.com/LOVE20BSC/docs/blob/main/core/fair-launch.md)

- [迁移地图与决策票据](.scratch/bsc-protocol-migration/map.md)记录迁移范围、仓库去向、已裁决方案与未决事项。
- [旧代码固定基线与仓库矩阵](docs/repositories.md#旧代码基线)记录迁移来源版本和新仓库边界。
- [接口迁移对账](.scratch/interface-diff/README.md)和各模块的 [CHANGES 差异清单](docs/specs/README.md)记录旧新 ABI 与协议行为的历史差异。
- 迁出前的 Core、Action 与 Group Chat 接口声明可按原提交查阅。Anvil、Compatibility、Tools、前端和 Core 量测的原位置与档案入口已列入对照表。 [固定接口快照](interfaces/README.md) · [专项迁移记录](.scratch/interface-diff/README.md#专项迁移记录)
- [迁移规范](docs/migration-standards.md)和[规格文档结构](docs/specification-structure.md)规定迁移流程、规格归属和迁入目标仓后的维护边界。
- `.scratch/<feature>/` 保存工作票据与过程记录，`review/` 保存绑定具体仓库提交的跨仓审查证据。

组织根目录 `LOVE20BSC` 只是工作区，不作为 Git 仓库维护。
