# ADR-005: 移除群聊内 NFT 委托

已接受 (2026-10-31)

群聊委托需要维护双方所有者快照、接受开关和委托列表，逐次解析有效性。名单管理与管理员权限重叠，发言豁免却不同。移除 `GroupChatDelegate`，按调用者持有的 MemberNFT 及其群内角色鉴权。[权限与名单](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/02-group-permissions.md) · [发言条件](https://github.com/LOVE20BSC/group-chat/blob/main/docs/specs/01-group-chat.md#发言条件)

这省去跨合约委托查询，代价是群聊配置权随 NFT 转移，无法单独委派。上层托管会改变整个身份的控制权、调用者和退款路径。
