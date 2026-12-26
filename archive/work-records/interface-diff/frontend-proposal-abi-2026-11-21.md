# 2026-11-21 前端 Proposal ABI 迁移核查

> 2026-12-10 归档。此页保存 2026-11-21 核查中对应 `core@a3dbcc1` 的原始记录，包括 ABI 导出、测试、错误词表和本地链状态。 [前端原始状态页](https://github.com/LOVE20BSC/interface-dev/blob/478b518cf304a2399a02dc5df6827a213aaed45b/docs/STATUS.md#L76) · [当时的 Core ISubmit.sol](https://github.com/LOVE20BSC/core/blob/a3dbcc1e56da87a35d0c2f359ae5df331ca0e527/src/interfaces/ISubmit.sol)
>
> 当前 Proposal 的执行器字段为 `executor` 与 `executorMode`，创建数据字段为 `creationData`。 [ADR-007](../../../docs/adr/007-direct-proposal-executor.md) · [当前 Core ISubmit.sol](https://github.com/LOVE20BSC/core/blob/main/src/interfaces/ISubmit.sol)

| # | M0 项 | 状态 | 证据（可复核） |
| --- | --- | --- | --- |
| — | 2026-11-21 晚 工作区未提交改动审计（owner 问「这些是啥」） | ✅ | 按 owner 要求逐条审计并行迁移留下的未提交改动，结论：**全部可用、无需回滚**。① 新 core 接口适配（`domain/gov-core.ts`+test、`use-submit-context`、`submit-form`、`use-submit-write`、`use-vote-write`、`submit-page`）与 core `a3dbcc1` 的真实签名逐字一致：`ProposalBody = {title, details, target, targetMode, creationData}`（`targetMode` **仍存在**，只把 `targetData` 换成 `creationData`）、`submitNewProposal(token, memberId, body, bytes submitData)`（前端传 `0x`）、`vote(..., bytes[] voteData)`（前端传 `[]`）。② ABI/manifest 已用 `pnpm sync:anvil` 与最新 export 比对，除 manifest `exportedAt` 外字节一致。③ 3 个 e2e spec（community-switch / liquidity / swap）只是 `launchToken` 末参 `bytes[]`→`bytes`（`'[]'`→`'0x'`），属 ABI 变更直接后果。④ 合约线脚本已按 `creationData` 改写，8566 上 191/191 PASS。⑤ 错误词表 `registry 249 ↔ 中文 253`，无缺失；**4 条旧协议遗留词条**（`RoundVerifierLocked` / `SlippageExceeded` / `VerifierNotOpen` / `VerifierNotRanked`）已无对应错误，可清理但无害。⑥ **风险提示**：这批改动仍**未提交**，而本地三条链已是新合约——只 checkout HEAD 会 ABI 与链不匹配、e2e 必挂，建议尽快合并成一个迁移提交（待 owner 点头）。`AGENTS.md` / `GLOSSARY.md` / `docs/product/drafts/` 是 owner 自己的在改文档，未动。 |
