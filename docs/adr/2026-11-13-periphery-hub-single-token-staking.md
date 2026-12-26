# 单币流动性质押与 Stake、Hub 的职责

已接受 (2026-11-13)。[次日决策](2026-11-14-periphery-hub-dual-sided-and-generic-lp.md)将单币方案扩展为双边输入，修订了交易对、费率和最低到账量设计。

## 为什么把 Hub 放在 periphery

单币质押要在一次交易里完成兑换、组 LP 和质押。独立部署 Zap 再让 Hub 调用会增加授权、资产交接和地址维护。把兑换放进 Stake 又会让路由改动牵动 Core 部署。由可替换的 LOVE20Hub 共用兑换、报价和退款逻辑，Stake 保留入池折算和记账。[仓库分工](../repositories.md)

通用组 LP 可直接调用 DEX，质押还依赖协议。按整个合约的依赖将 Hub 归入 `periphery`。按模块部署，避免新增模块时重复部署已有合约。[部署约定](../dev-standards.md#61-deploy-脚本)

## 为什么允许第三方增押

Hub 转调时，Stake 看到的是 Hub 地址。托管 NFT 会转移整个身份的控制权，白名单又需要维护受信地址。允许调用者用自有资产为已有成员增押，既有权益的处分权仍归 NFT 持有人。[Core 权限边界](https://github.com/LOVE20BSC/core/blob/main/docs/specs/01-common-rules.md#无许可增项)

融合已允许把带期限的仓位转入空仓，因此接受出资人为首次增押选择期限。已有承诺期必须沿用，避免他人用小额增押延长锁定。质押报价由此依赖成员仓位，直接调用 Stake 的集成方自行处理价格约束。[Stake 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/04-stake.md#流动性质押与治理权) · [等待期与报价](https://github.com/LOVE20BSC/periphery/blob/main/README.md#等待期与报价)

## 事件取舍

质押日志需区分出资调用者、身份持有人和原承诺期。扩充 `LiquidityStaked` 时遇到栈深限制，省略了可由份额乘承诺期推出的成员治理权。`BoostStaked` 缺少流动性份额，保留该字段。Hub 另记资产准备和退款结果。[Stake 事件](https://github.com/LOVE20BSC/core/blob/main/src/interfaces/IStake.sol) · [Hub 事件](https://github.com/LOVE20BSC/periphery/blob/main/README.md#事件)
