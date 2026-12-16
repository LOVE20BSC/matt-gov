# Group Chat 规格整理记录

## 状态

设计者已确认公开文档仓 `docs/GLOSSARY.md` 和 `docs/extensions/group-chat/index.md` 的本轮变更。规格入口两张表已按反馈统一中文标题，合约索引使用“编号及名称”链接，01、04 正文标题同步。六篇模块正文继续等待审阅，本次反馈不视为全部规格确认。

2026-12-17，整体流程、管理员身份转移及“去中心化自治群聊”命名已确认。按设计者要求从源码、接口、测试和确认行为独立重写完整模块稿，再对照旧规格检查遗漏。正式稿未提交、未推送，等待模块审阅。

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

## 基线与并行变更

Group Chat 主代码基线为 `c4447cda2e1c830d4288069c445b5d200cc83eb0`。整理期间发现工作区 `lib/action` 及 `foundry.lock` 已更新，保留这些变更，未执行依赖升级或回退。最终核对 Action `ebda0c62d172cc71ed8569f81b72cc4c9d690823` 与嵌套 Core `bcce92f957d8bf0bde4bf2c5801dee25644d332f`。相关 `joinInfo`、当前链群成员、加入轮、提案绑定及治理权接口与本稿规则一致。测试覆盖不能替代完整兼容性审计。

同步调整公开说明和术语表、当前跨仓导航、ADR 的现行链接，以及事件检查清单的来源注释。事件清单值及检查行为不变。未改生产合约或前端代码。

## 校验

- `forge test --offline` 14 套件 197 项通过，日志 `/private/tmp/love20-group-chat-spec-rewrite-20261217.log`。
- `python3 script/events/check-events.py` 通过，19 个协议事件、17 项兼容清单。Foundry 签名缓存写入受限警告不影响检查结果。
- 17 份相关 Markdown 的 121 条本地及跨仓链接和章节目标检查通过，Group Chat、公开文档、Matt-Gov 的 `git diff --check` 通过。现行文档未发现指向本次删除规格路径的链接，历史固定版本资料保留。
- 公开站点构建环境仍缺 Ruby gem `addressable`，本轮未完成 Jekyll 重建。链接在本地按 Markdown 目标及章节另行检查，未验证远端 GitHub 发布结果。

## 后续

设计者可先审阅 00–03，再审阅 04–05。六篇均是本轮新稿待审，整体稿已确认。Core、Action 已审阅状态保持不变，不重复发起整套审阅。正式稿确认后再按用户授权提交，部署与版本发布仍后置。
