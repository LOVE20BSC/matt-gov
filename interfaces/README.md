# Solidity 接口与迁移快照

现行自有 ABI 由各代码仓的 `src/interfaces/` 维护。编译产物提供包含继承成员的完整 ABI。 [Core](https://github.com/LOVE20BSC/core/tree/main/src/interfaces) · [Action](https://github.com/LOVE20BSC/action/tree/main/src/interfaces) · [Group Chat](https://github.com/LOVE20BSC/group-chat/tree/main/src/interfaces)

## 迁出前的接口快照

各层最后一版迁移声明保存在本仓库的 Git 历史中。分阶段统计请使用对账文档标出的取样版本。 [接口对账](../.scratch/interface-diff/README.md) · [LOVE20TKM 来源版本](../docs/repositories.md#旧代码基线)

| 模块 | 移除当时的镜像 | 最后一版声明快照 |
| --- | --- | --- |
| Core | 2026-10-02，`0af4bcb`，10 个文件 | [`6cabdfa:interfaces/core`](https://github.com/LOVE20BSC/matt-gov/tree/6cabdfa19184aeb55a78421df531900f247079cf/interfaces/core) |
| Action | 2026-10-14，`3ea4268`，11 个文件 | [`b87d0db:interfaces/action`](https://github.com/LOVE20BSC/matt-gov/tree/b87d0db9f9e75ad309493bdaca33b94642205b76/interfaces/action) |
| Group Chat | 2026-10-19，`ceed0e0`，12 个文件 | [`d41425a:interfaces/group-chat`](https://github.com/LOVE20BSC/matt-gov/tree/d41425acd9a944b827f51e25d135a9b2c0adbd46/interfaces/group-chat) |

在本仓库可以用固定提交查阅原声明，例如 `git show 6cabdfa19184aeb55a78421df531900f247079cf:interfaces/core/ISubmit.sol`。迁移声明、自有接口和编译产物的计数口径见[三层 ABI 对账](../.scratch/interface-diff/abi-reconciliation.md)。
