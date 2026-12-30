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

1. 从 `interface-dev` 的页面和调用代码确认所需数据或动作、目标网络和合约地址。涉及链上数值时，先按协议规则算出期望值，再分别核对合约和页面。[核验示例](https://github.com/LOVE20BSC/interface-dev/blob/main/docs/product/three-line/partner.md)
2. 对照[前端部署清单与 ABI](https://github.com/LOVE20BSC/interface-dev/blob/main/README.md#构建与发布)、目标部署及[所属仓](docs/repositories.md)的规格和接口，按缺口处理。

   | 缺口 | 操作 |
   | --- | --- |
   | 现有调用能组合出结果 | 复用前端逻辑，验证页面 |
   | 已部署，前端尚未接入 | 从匹配的部署导出同步生成物，再接页面 |
   | 源码已有，目标部署尚未包含 | 用含该变更的独立部署联调，目标环境按发布流程更新 |
   | 需要新增函数或改语义 | 在所属仓同步改规格、接口、实现和测试，核对消费方与锁定依赖，再联调 |

3. 需要本地联调时，按 [Anvil 场景说明](https://github.com/LOVE20BSC/anvil/blob/main/README.md#链群行动与合伙分账)准备独立链，在前端仓[同步同一次部署的导出](https://github.com/LOVE20BSC/interface-dev/blob/main/README.md#在独立端口准备六种身份)。
4. 正式验收使用已提交源码的导出，按[客户端验收说明](https://github.com/LOVE20BSC/interface-dev/blob/main/README.md#独立验收链)运行测试，按[跨仓验收](docs/acceptance.md#跨仓验收)核对结果。
