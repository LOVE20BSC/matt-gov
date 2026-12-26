# 已完成的命名改动记录

`core` / `action` / `group-chat` 三仓均已落地（2026-10-30），下表留作迁移记录。

| 旧名 | 新名 | 规则 |
| --- | --- | --- |
| `postingAllowed(groupId)` | `isPostingAllowed(groupId)` | N04 |
| `voteBySenderId(groupId, targetSenderId, …)` | `voteByTargetSenderId(groupId, targetSenderId, …)` | N05 |
| `clearVoteBySenderId` / `refreshVoteBySenderId` | `clearVoteByTargetSenderId` / `refreshVoteByTargetSenderId`，入参不变 | N05 |
