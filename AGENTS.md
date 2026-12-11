# Matt Governance 工作规则

- 开始工作时先按[文档地图](docs/document-map.md)进入任务相关资料；本文件规定本仓边界，地图解释规格、决策、工作票据和审查证据的职责。
- 写术语时查 [LOVE20BSC 正式术语表](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md)（本地 `../docs/GLOSSARY.md`）。评审协议行为时核对目标代码仓的[当前开发规格](docs/specification-structure.md)和对应的公开说明；本仓 `docs/specs/` 只保存迁移差异与历史草稿。
- 本仓库只维护 LOVE20BSC 的组织级迁移、协作规范和跨仓库决策；允许存放可直接迁移到目标仓库的纯 Solidity 接口声明，不存放实现、测试或部署脚本。
- 自有 ABI 以各代码库的 `src/interfaces/` 为准（`core`、`action`、`group-chat` 已迁出本仓库，`interfaces/` 只保留说明）；标准能力只注明继承来源，目标仓库引用对应依赖接口。错误按 local-first 在各仓本地 `I<Name>Errors` 声明，规则见 `docs/error-standards.md`。规格正文解释行为并链接接口，不重复维护函数、事件和错误签名。
- 文档、地图、票据、ADR 和讨论结论默认使用中文；合约、函数、接口、仓库、路径、命令和专有名词保留原文。
- 密码、Token 和私钥只能通过弹窗或本地安全输入，不写入仓库或聊天。
- 组织根目录 `LOVE20BSC` 只是工作区；本仓库自身使用 Git 维护。
- 各业务仓库的实现细节和单仓库问题留在对应仓库；这里仅记录跨仓库决策。
- `LOVE20TKM` 在整个迁移期间只读：只能读取源码、提交历史和链上部署证据，不得编辑、格式化、更新依赖、提交、推送或删除其中任何代码库；所有迁移和 BSC 改造只能在 `LOVE20BSC` 新仓库完成。

## Agent 技能

### 问题跟踪

需要拆分或跟进任务时，在 `.scratch/<feature>/` 使用本地 Markdown 票据。见[问题跟踪规则](docs/agents/issue-tracker.md)。

### 分诊标签

标注票据状态时使用[分诊标签](docs/agents/triage-labels.md)中的固定值。

### 领域资料

核对术语、跨仓关系或设计决定时，按[领域文档指引](docs/agents/domain.md)定位正式定义、领域上下文或 ADR。
