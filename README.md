# LOVE20BSC Matt-Gov

Matt-Gov 是 LOVE20BSC 的跨仓协作 Home repo。单仓任务直接在目标仓开发。可能涉及多个仓时，打开 `LOVE20BSC/` 工作区，说明起点、预期行为和验收条件。

## 按任务查阅

| 任务 | 入口 |
| --- | --- |
| 判断改哪个仓、谁会受影响 | [仓库职责与依赖](docs/repositories.md) |
| 查术语、轮次、参与资格或结算 | [跨仓领域查询](CONTEXT.md) |
| 前端缺少合约能力 | [从页面追到合约](#前端页面缺少函数时) |
| 改 Solidity、依赖或部署脚本 | [合约开发](docs/dev-standards.md) · [命名](docs/naming-standards.md) · [事件](docs/event-standards.md) · [错误与回滚](docs/error-standards.md) |
| 写规格、做评审或验收 | [规则归属与撰写](docs/specification-structure.md) · [评审与验收](docs/acceptance.md) |
| 查架构取舍 | [按主题找 ADR](docs/agents/domain.md#架构决策) |
| 拆票或分诊 | [本地问题跟踪](docs/agents/issue-tracker.md) · [分诊标签](docs/agents/triage-labels.md) |

## 前端页面缺少函数时

1. 从 `interface-dev` 的页面和调用代码确认所需数据或动作、目标网络和合约地址。涉及链上数值时，按[三线校验](https://github.com/LOVE20BSC/interface-dev/blob/main/docs/product/three-line-verification.md)写出用例和期望值。
2. 对照[前端 ABI 来源](https://github.com/LOVE20BSC/interface-dev/blob/main/src/config/abis/manifest.json)、目标部署及[所属仓](docs/repositories.md)的规格和接口，按缺口处理。

   | 缺口 | 操作 |
   | --- | --- |
   | 现有调用能组合出结果 | 复用前端逻辑，验证页面 |
   | 已部署，前端尚未接入 | 从匹配的部署导出同步生成物，再接页面 |
   | 源码已有，目标部署尚未包含 | 用含该变更的独立部署联调，目标环境按发布流程更新 |
   | 需要新增函数或改语义 | 在所属仓同步改规格、接口、实现和测试，核对消费方与锁定依赖，再联调 |

3. 需要本地部署时，在 `anvil` 选空闲端口运行 `make bootstrap PORT=8566`。8545 留给人工链，8555 由前端 E2E 管理。[本地链说明](https://github.com/LOVE20BSC/anvil/blob/main/README.md)
4. 在 `interface-dev` 用同一次部署的导出同步并测试。下例适用于含未提交源码的联调。

```sh
ANVIL_EXPORT_DIR=../anvil/.anvil/8566/export pnpm sync:anvil
ANVIL_EXPORT_DIR=../anvil/.anvil/8566/export pnpm abis:check --allow-working-tree
E2E_ANVIL_RPC=http://127.0.0.1:8566 pnpm e2e
```

正式验收用已提交源码的导出，指定同一 `ANVIL_EXPORT_DIR` 运行 `pnpm abis:check`。导出目录缺失会跳过比对，须确认输出中已完成比对。[其他网络的同步方式](https://github.com/LOVE20BSC/interface-dev/blob/main/README.md#配置与合约同步) · [跨仓验收](docs/acceptance.md#跨仓验收)
