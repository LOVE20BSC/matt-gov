# 合并 TokenFactory 到 Launch

已确认

Launch 是 TokenFactory 唯一的调用者。由 Launch 直接创建并登记 LOVE20Token，同笔交易创建或复用交易对，省去一个部署地址、一次初始化和一组重复供应配置。[Launch 规格](https://github.com/LOVE20BSC/core/blob/main/docs/specs/08-launch.md#首币与-token-关系)

代价是 Launch 携带代币创建代码。当时启用优化器且 `optimizer_runs = 200`，合并后实测运行时代码 11,325 字节，低于 24,576 字节的部署上限。
