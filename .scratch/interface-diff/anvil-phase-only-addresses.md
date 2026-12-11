# Anvil 早期部署与接口迁移记录

> 2026-12-10 归档。保留早期的 Phase 地址对账、质押 ABI 切换及内置 Airdrop 移除记录。当前编排及导出入口由 Anvil 维护。 [Anvil 原始记录](https://github.com/LOVE20BSC/anvil/blob/f9b5cda06f641a6e570437525824679f2426f76b/README.md#L175-L180) · [当前 Anvil README](https://github.com/LOVE20BSC/anvil/blob/main/README.md)

## Phase-only 地址对账

**Historical note for the earlier Phase-only transition.** In that transition, the old vendored
Airdrop occupied deployer nonce 7 and core's new order put `Phase` there, so `PHASE_ADDRESS` was the
one pre-existing address that moved. Everything from `Launch` onwards, including the genesis token
created by `Launch` at its nonce 1, kept its address. Airdrop moved from nonce 7 to 8 and Phase from
8 to 7. This note describes that earlier migration, not the current executor-direct address set.
For the current transition, read the generated address-book changes compared with its stated base.

## 2026-11-14 质押 ABI 切换

> [Anvil README §8 原文](https://github.com/LOVE20BSC/anvil/blob/f9b5cda06f641a6e570437525824679f2426f76b/README.md#L425-L430)

The default build compiles the **live** sibling checkouts, so a sibling that is mid-change breaks
everything: on 2026-11-14 core's `IStake.stakeLiquidity` gained a `deadline` parameter while the
anvil scripts (and the live `periphery` checkout) still called the five-argument form, so every
port's `make bootstrap` stopped compiling until core was consistent again. Pinned siblings remove
that coupling without changing the default: compile a **read-only `git worktree` snapshot** of seven
sibling commits instead of the live trees.

## 内置 Airdrop 移除

> [Anvil README §8 依赖边界原文](https://github.com/LOVE20BSC/anvil/blob/f9b5cda06f641a6e570437525824679f2426f76b/README.md#L418-L419) · [§9 开头原文](https://github.com/LOVE20BSC/anvil/blob/f9b5cda06f641a6e570437525824679f2426f76b/README.md#L516-L520)

* No copies of sibling sources — the old vendored `Airdrop` was deleted; the airdrop now comes from
  core (see §9).

The airdrop is now protocol code: `core/src/distributor/AirdropDistributor.sol` at `core@141c931`.
`DeployCore` deploys it itself (it is not passed in as a `distributor` address any more) and
`DeployLocal` reads `airdropDistributor` back from the core deploy body. There is **no vendored
airdrop** in this repo: `src/vendor/Airdrop.sol` / `IAirdrop.sol` were deleted, along with the
constructor provenance parameters they needed.
