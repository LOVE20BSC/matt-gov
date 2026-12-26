# 首币采用 Core 的 AirdropDistributor

已接受 (2026-11-12)，同日补充快照 URI 和配置查询。

首币与采用快照的子币共用 Core 的 AirdropDistributor。这样可与 Launch 一起验证地址绑定、回调和部署顺序，省去外部分发合约的版本对齐和两套事件、错误语义。首币在构造时配置，子币由 Launch 回调配置。[空投规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md)

## 份额和快照

旧生成器逐项向下取整，可能留下无人能铸造的余额。固定分母 `1e18` 可消除部署误配。链上逐笔验证铸造资格，发布方公开完整快照，供链下复核地址唯一性、证明、正份额与合计值。[快照检查](https://github.com/LOVE20BSC/core/blob/main/script/deploy/CheckSnapshot.s.sol)

当时的生成器先计算 `floor(rawShare × 1e18 ÷ rawTotal)`，将尾差补给最大份额地址，并列时选最小索引。总份额须恰为 `1e18`。铸造时按剩余份额分配当前余额。每笔取整留下的零头参与后续分配，最后一笔铸造分完剩余余额。因此，铸造顺序可能影响各地址的实际铸造数量。[铸造规则](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md#merkle-资格与铸造)

## 其他取舍

- 铸造先记账再转账，结合 LOVE20Token 无转账钩子和配置入口受限的前提，当时省去了额外重入锁。前提变化时须重评。[资金安全边界](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md#资金安全边界)
- 用 URI 帮助客户端定位文件，固定的 Root 和证明决定资格。快照地址变更与铸造资格相互独立。[URI 与授权](https://github.com/LOVE20BSC/core/blob/main/docs/specs/09-airdrop-distributor.md#uri-与授权)
- 单条与分页查询共用 `AirdropInfo`，一次读取配置、进度和余额。为便于对账，接受额外写入累计实发金额的成本。额外转入也会影响余额。[查询接口](https://github.com/LOVE20BSC/core/blob/main/src/interfaces/distributor/IAirdropDistributor.sol)
