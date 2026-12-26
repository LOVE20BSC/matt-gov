# LOVE20BSC 仓库清单

| 仓库 | 职责 | 主要输入或依赖 |
| --- | --- | --- |
| [matt-gov](../README.md) | 跨仓协作 Home repo，维护共享规则和架构决策 | 各仓接口、规格与检查结果 |
| [libs](https://github.com/LOVE20BSC/libs) | 集合、历史索引和分页等 Solidity 原语 | 通用数据结构 |
| [core](https://github.com/LOVE20BSC/core) | 成员身份、阶段、质押、提案、表决、激励、发射和空投 | 直接锁定 libs、OpenZeppelin，运行时接入兼容 DEX |
| [action](https://github.com/LOVE20BSC/action) | LP、链群行动、链群服务执行器，链群管理与成员关系 | 直接锁定 core |
| [group-chat](https://github.com/LOVE20BSC/group-chat) | 群聊、发言规则和共治群聊管理器 | 直接锁定 action，经它使用 core |
| [periphery](https://github.com/LOVE20BSC/periphery) | 依赖协议、可替换的便利入口。LOVE20Hub 提供质押、组 LP 和报价 | 直接锁定 core，调用 DEX |
| [tools](https://github.com/LOVE20BSC/tools) | 独立工具合约 BatchTransfer | 可独立于协议部署和运行 |
| [dex](https://github.com/LOVE20BSC/dex) | 部署独立的 Uniswap V2，关闭协议抽成 | 固定版本的上游源码 |
| [compatibility](https://github.com/LOVE20BSC/compatibility) | 验证外部 WETH 和 DEX 的接口与实际行为 | 目标网络、参考实现与测试证据 |
| [anvil](https://github.com/LOVE20BSC/anvil) | 本地链集成、部署、初始数据、地址和 ABI 导出 | core、action、group-chat、libs、dex、periphery、tools 的选定版本 |
| [interface-dev](https://github.com/LOVE20BSC/interface-dev) | 前端源码、产品规格、集成测试与发布入口 | 部署导出、网络配置、错误注册表 |
| `interface-test`、`interface` | 测试版和正式版发布目标 | 从 interface-dev 按验收流程发布 |
| [docs](https://github.com/LOVE20BSC/docs) | 社区可见的协议规则和正式术语 | 已确认的业务规格与实现 |
| [love20bsc.github.io](https://github.com/LOVE20BSC/love20bsc.github.io) | 站点根网址跳转和机器可读索引 | docs 发布的协议站点 |

## 如何确定改动范围

- 业务变更找持有状态或负责结算的模块。新增便利入口按整个合约的依赖划分到 `periphery` 或 `tools`。[Hub 分仓决策](adr/2026-11-13-periphery-hub-single-token-staking.md)
- 从直接调用者追到实际消费方。例如 Core 回调变化先查 Action，再查引用该执行器的 Group Chat，同时核对受影响的集成测试、部署和前端。[依赖管理](dev-standards.md#32-依赖管理)
- 采用外部 DEX 地址前核对目标网络的[兼容性证据](https://github.com/LOVE20BSC/compatibility/tree/main/results)。
