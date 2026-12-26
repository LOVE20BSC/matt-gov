# Hub 双边入参、通用组 LP 与 DEX 费率配置

已接受 (2026-11-14)。修订[单币质押方案](2026-11-13-periphery-hub-single-token-staking.md)的接口、交易对范围、费率和事件设计，沿用原分仓和代为增押原则。

## 双边输入与最低到账量

首笔注资需要双边资产，已有流动性时又可能只持有一种币。让双边期望量共用一套兑换、报价和退款逻辑，单边输入由一侧为零表达。质押限于社区币与父币的已有交易对，通用组 LP 支持其他兼容代币对及首次建池。代价是多了首次注资、退款与舍入边界。[报价](https://github.com/LOVE20BSC/periphery/blob/main/README.md#报价) · [空池与缺池](https://github.com/LOVE20BSC/periphery/blob/main/README.md#空池与缺池)

按执行时储备计算的 1% 兑换容差无法覆盖从报价到执行的价格变化。初版约束两侧入池量，后续改为由用户指定最终新增质押份额或实际 LP 的下限及截止时间，省去用户对中间步骤的换算。[最低到账与截止时间](https://github.com/LOVE20BSC/periphery/blob/main/README.md#滑点容忍度最少到账与截止时间)

质押和组 LP 分别按社区代币和交易对归类。两侧准备量与退款量无法还原铸造时的 LP 总供应量，所以组 LP 事件还记录实际铸出的 `liquidity`。双边输入都为零用 `ZeroDesiredAmounts`，单独表达该失败条件。[Hub 事件](https://github.com/LOVE20BSC/periphery/blob/main/README.md#事件)

## 为什么分别配置两项费率

固定 `997/1000` 无法覆盖不同 DEX。一次 Router 报价只能估算总费率，小储备还受整数舍入影响。Stake 与 Hub 均须预测协议费铸造，因此 Core 分别配置 LP 费率和协议费率，Hub 从 Stake 读取同一组绑定与费率。[费率来源和校验](https://github.com/LOVE20BSC/periphery/blob/main/README.md#依赖注入与-dex-费率)

忽略舍入时，可通过一次输入 `x` 和输出 `y` 反推净额比例 `F/D = y·rIn / (x·(rOut − y))`，协议抽成仍须核对实际铸造。决策时 Pancake 主网与测试网样本的铸造量分别为 `2919716218400518` 和 `1824706796726387`。[兼容性证据](https://github.com/LOVE20BSC/compatibility/tree/main/results)

## 数学推导与验证

令 `r`、`rOut` 为输入和输出侧储备，`a`、`b` 为对应的期望量。选择相对过剩的一侧作输入，使 `I = a·rOut − r·b ≥ 0`。兑换净额比例 `F/D = (1e18 − lp − proto) / 1e18` 约分后令 `S = F + D`。在两侧储备为正时，用兑换后资产与池子比例相等求解兑换量 `x`。

```text
y = x·F·rOut / (r·D + x·F)
(a − x)·(rOut − y) = (b + y)·(r + x)
x = (√(r²·S² + 4·F·D·r·I / (rOut + b)) − r·S) / (2·F)
```

直接以 `1e18` 为分母会放大根号内的中间量，可能超出整数范围。因此先约分，再限制系数和输入范围。[兑换输入范围](https://github.com/LOVE20BSC/periphery/blob/main/README.md#兑换输入范围) · [整数实现](https://github.com/LOVE20BSC/periphery/blob/main/src/LOVE20Hub.sol)

协议抽成以 `rootK` 的增长为基数。若系数 `k/a` 表示协议费率与 LP 费率之比，可直接用两项费率表示，避免先对 `k/(a+k)` 取整。

```text
feeLp = supply · (rootK − rootKLast) · k / (a·rootK + k·rootKLast)
      = supply · (rootK − rootKLast) · proto / (lp·rootK + proto·rootKLast)
```

各网络费率组合及零抽成条件见 [Periphery 的协议抽成说明](https://github.com/LOVE20BSC/periphery/blob/main/README.md#协议抽成公式)。
