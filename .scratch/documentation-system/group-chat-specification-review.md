# Group Chat 规格整理记录

## 状态

2026-12-18，设计者已确认 Group Chat 规格 00–05。`f3a2666` 已提交三张图及 06 测试清单的删除。首页、00、03 和 04 精简后合计缩短约 18%，三张图不变。最终复核时明确了可配置的是发言资格来源和禁言来源。四份文档已在本地提交 `737719f`。

此前已确认整体流程、管理员身份转移、“去中心化自治群聊”命名、公开文档仓 `docs/GLOSSARY.md` 和 `docs/extensions/group-chat/index.md` 的术语修订。规格从源码、接口、测试和确认行为独立重写后再对照旧规格。仓库提交 `43a030d` 包含初稿及 06 测试清单。

## 2026-12-18 增量复核

- 基线 `30dfdb5`。行动主群仅在没有近期投票时调用提案执行器的 `isJoined`。加入轮由执行器处理。群聊规格只写调用条件、返回值与失败行为。`GroupJoinScopeSource` 通过 `isGroupMember` 查询同一链群跨行动的当前参与情况。
- 资格来源已更名为 `GroupMemberScopeSource`。自治群聊名称采用类型码和小写十六进制后缀，归属以 Manager 映射为准。非空批量刷新完成后按最终权重重判一次，空列表不重判。
- 14 套件 198 项合约测试、20 项模拟部署脚本测试、Anvil 地址生成器用例、事件清单和 9 份 Markdown 的 71 条链接本地检查通过。未改合约、依赖或公开页面。

## 2026-12-17 历史记录

- Group Chat `c02491e` 固定 Action `8ab683b` 和嵌套 Core `bcce92f`。独立 Core 仓已至 `96ce37c`，核对了 Launch 的代币到分发器查询。未更改依赖或生产代码。
- 群聊消息按 `phase` 归档。`Vote.currentRound()` 属于治理轮查询。两个行动 Manager 激活时按提案绑定执行器，只有行动主群在没有近期投票时才查询 `isJoined`。自管群聊的组合资格来源仍用固定执行器的 `isGroupMember`。
- 当时的逐票重判逻辑已由 `30dfdb5` 替代。06 的名称后缀要求、发言和权重边界已在模块规格说明，测试入口在规格索引。
- Group Chat 全量 14 套件 202 项、事件检查、Action 的 `isJoined` 定向测试 1 项和 Core 的 Launch 分发器相关测试 8 项通过。9 份 Markdown 的 69 条本地和跨仓链接通过。三张图已在本机用 Mermaid 预览，未验证 GitHub 远端渲染。

## 正式交付

入口为 `group-chat/docs/specs/README.md`，共六篇正文。

| 文件 | 审阅范围 |
| --- | --- |
| `00-chat-model.md` | 群聊身份和模块边界 |
| `01-group-chat.md` | 激活配置、消息、插件失败、查询和分页 |
| `02-group-permissions.md` | 所有者、管理员和人工名单 |
| `03-post-sources-and-plugins.md` | 来源、插件及当前链群参与资格 |
| `04-autonomous-chat-managers.md` | 四类自治群聊、对象绑定、资格、禁言权重和创建 |
| `05-gov-voted-ban-source.md` | 投票、刷新、严格倍率与比例门槛 |

旧 00–08 全部被新结构替代。逐字段 ABI、错误优先级清单、Gas 算例和测试用例表不再作为独立规格。仍有意义的权限边界、消息限制、查询行为、固定依赖、创建命名和禁言规则均已覆盖。初稿对照后补清配置实际变更事件、Manager 创建事件的区分及名称分隔规则，没有直接搬入旧段落。

## 初稿基线与并行变更

Group Chat 主代码基线为 `c4447cda2e1c830d4288069c445b5d200cc83eb0`。整理期间发现工作区 `lib/action` 及 `foundry.lock` 已更新，保留这些变更，未执行依赖升级或回退。最终核对 Action `ebda0c62d172cc71ed8569f81b72cc4c9d690823` 与嵌套 Core `bcce92f957d8bf0bde4bf2c5801dee25644d332f`。相关 `joinInfo`、当前链群成员、加入轮、提案绑定及治理权接口与本稿规则一致。测试覆盖不能替代完整兼容性审计。

同步调整公开说明和术语表、当前跨仓导航、ADR 的现行链接，以及事件检查清单的来源注释。事件清单值及检查行为不变。未改生产合约或前端代码。

## 初稿校验

- `forge test --offline` 14 套件 197 项通过，日志 `/private/tmp/love20-group-chat-spec-rewrite-20261217.log`。
- `python3 script/events/check-events.py` 通过，19 个协议事件、17 项兼容清单。Foundry 签名缓存写入受限警告不影响检查结果。
- 17 份相关 Markdown 的 121 条本地及跨仓链接和章节目标检查通过，Group Chat、公开文档、Matt-Gov 的 `git diff --check` 通过。现行文档未发现指向本次删除规格路径的链接，历史固定版本资料保留。
- 公开站点构建环境仍缺 Ruby gem `addressable`，本轮未完成 Jekyll 重建。链接在本地按 Markdown 目标及章节另行检查，未验证远端 GitHub 发布结果。

## 后续

Core、Action、Group Chat 已完成逐篇审阅和本地提交。无需重复送审。部署与版本发布仍后置。
