# LOVE20BSC 全文档审查指南

本指南用于审查 `matt-gov` 当前所有组织约束、协议规格、迁移记录和验收文档。目标不是润色文字，而是确认：实现者只读目标规格即可实现，部署者可以按文档启动，测试者可以据此判定通过或失败，且不同文档不会给出两套规则。

## 一、审查原则

1. **先确定权威，再看内容**：`CONTEXT.md` 和 `docs/specification-structure.md` 定义边界；`docs/specs/<repo>/` 的拆分文件定义协议；`CHANGES-*` 和 `.scratch/` 只解释来源与决策。
2. **代码优先于旧文档**：旧仓库代码用于验证“保留逻辑”是否真实存在；它不能覆盖 BSC 当前规格。
3. **规格必须自包含**：实现者不应为了理解 BSC 规则而阅读旧仓库；旧代码引用只能作为行为证据。
4. **每个结论可验收**：禁止只写“合理”“适当”“按需”“通常”；必须能转成输入、状态变化、输出或 revert 条件。
5. **先审不变量，再审接口**：先确认资产、权限、时间、供应和历史是否守恒，再检查函数是否能表达这些规则。
6. **不为历史兼容增加复杂度**：BSC 是独立代际；旧地址、存储和历史状态不属于本轮实现要求。

## 二、审查范围与权威层级

### 必审文件

**组织约束**

- `CONTEXT.md`
- `docs/repositories.md`
- `docs/specification-structure.md`
- `docs/acceptance.md`
- `docs/naming-standards.md`

**协议规格**

- [core 当前规格](https://github.com/LOVE20BSC/core/tree/main/docs/specs)及其编号文件
- [action 当前规格](https://github.com/LOVE20BSC/action/tree/main/docs/specs)及其编号文件
- [group-chat 当前规格](https://github.com/LOVE20BSC/group-chat/tree/main/docs/specs)及其编号文件
- [Compatibility 当前规格](https://github.com/LOVE20BSC/compatibility/blob/main/SPEC.md)

**迁移与变更说明**

- `docs/specs/CHANGES-core.md`
- `docs/specs/CHANGES-action.md`
- `docs/specs/CHANGES-group-chat.md`

### 追溯文件

- `.scratch/bsc-protocol-migration/map.md`
- `.scratch/bsc-protocol-migration/issues/*.md`

追溯文件用于解释决策，不得成为实现规则的唯一来源。若追溯票据与当前拆分规格冲突，以当前拆分规格为准，并记录冲突。

架构决策记录位于 `docs/adr/`，用于记录跨仓库取舍和已取代的历史结论。

## 三、审查前准备

在报告开头记录：

- 审查提交：`git -C matt-gov rev-parse HEAD`
- 审查日期和审查人
- 文件清单及行数：`rg --files matt-gov/docs matt-gov/.scratch | sort`
- 是否存在未提交修改：`git -C matt-gov status --short`
- 当前目录结构是否符合 `docs/specification-structure.md`

快速发现断链和旧入口：

```sh
rg -n 'core\.md|action\.md|group-chat\.md|launchFirstToken|initializeGenesis|TODO|TBD|待定|未明确' matt-gov --glob '*.md'
```

审查过程中不要修改旧 `LOVE20TKM` 仓库。需要验证旧逻辑时，只记录仓库、提交、文件路径、函数名和行号。

## 四、四轮审查流程

### 第一轮：结构和入口（文档级）

- [ ] 每个必审文件都在清单中
- [ ] README 链接都指向当前存在的拆分文件
- [ ] 被删除或迁移的文件没有继续作为规范入口
- [ ] 每个协议代码库都有明确的 `README.md`、模块文件和 testing 文件
- [ ] 目录结构、文件名、编号和导航表一致
- [ ] 迁移规则、当前存放位置和迁移后位置一致
- [ ] 没有同一规则的第二份可编辑副本

输出一张“文档地图”：每个文件的职责、上游来源、下游引用和权威级别。

### 第二轮：逐文件内容审查

每个文件按以下顺序检查，并在报告中引用具体行号。

#### 1. 范围

- [ ] 明确本文件负责什么
- [ ] 明确不负责什么
- [ ] 未把其他代码库的职责偷偷写入本文件

#### 2. 术语

- [ ] 与 `CONTEXT.md` 完全一致
- [ ] `memberId`、`tokenAddress`、`proposalId`、`actionId`、`groupId`、`round`、`phase` 没有混用
- [ ] `Phase` 与业务 `Round` 明确区分
- [ ] 首次出现的缩写和外部协议名称已定义

#### 3. 状态模型

- [ ] 每个状态字段有类型、键、初始值和生命周期
- [ ] 状态转换写明前置状态、触发者、动作和后置状态
- [ ] 当前状态与历史快照的边界明确
- [ ] NFT 转移、解锁、退出、销毁和失败回滚后的状态明确

#### 4. 接口

- [ ] 每个公开能力能定位到目标仓库 `src/interfaces/` 的纯 Solidity 接口；Markdown 只解释行为并链接接口，不复制完整 ABI（见[规格撰写指南](spec-writing-guide.md#文档分工)与[开发规范](dev-standards.md#41-接口文件与声明)）
- [ ] 参数含义、返回值语义、可见性、权限、事件和错误均有说明；精确签名与名称只以接口和 ABI 基线为准
- [ ] 错误按[错误与回滚标准](error-standards.md)审查：本模块自己的 `I<Name>Errors`、一条件一错误、主体键+值载荷、无裸 `require`/`revert`、外部边界分类；合约内必填依赖（含 `init`）只保留 `*NotContract(address)`，`Zero<Field>` 仅用于非合约参数；部署期静态校验按 [§5.7](dev-standards.md#57-校验分层) 归部署脚本；`python3 matt-gov/script/check_errors.py --check` 为 0 violations（需 Foundry `cast` 在 PATH）
- [ ] 在工作区运行 `python3 matt-gov/script/check_doc_payloads.py`，确认 Matt-Gov 标准及 Core、Action、Group Chat 开发规格引用的错误名称和载荷与 `src` 声明一致。修改错误形参名时同步更新规格，ABI 的 `inputs[].name` 也会变更。
- [ ] 每个声明的错误至少被一处测试引用（selector 或载荷断言）；`python3 matt-gov/script/check_error_tests.py` 输出 `untested errors: 0`
- [ ] 只读查询说明空值、越界、未开始和不存在对象的行为
- [ ] 集合读取符合[集合读取函数的设计原则](dev-standards.md#43-集合读取函数)：集合有界才提供全量读取，分页只回定长数据，函数名体现载荷（`Ids`/`Infos`）与筛选条件（`By<Key>`/`By<Key>Ids`）
- [ ] 函数名、参数名与状态变量名符合[命名标准](naming-standards.md)：`By<Key>` 与入参同名、单 bool 返回是谓词、冻结值全大写且零参、`get*`/`Of`/`Data`/`Num` 无新增；`python3 matt-gov/script/check_naming.py --check` 无新增
- [ ] 按键取单值的新增函数能说出保留理由（新键 / 该键上无其他入口 / 旧接口保留成员），不是已有入口的投影；按显式 ID 数组批量读的函数写明下标对齐、无效即回滚不补空
- [ ] 数组、批量参数和分页参数默认有最大边界。只读、无状态写、按显式 ID 取详情的批量查询可以不设上限，但规格必须写明理由；Action 的 `joinedActionIdsByMemberId` / `memberIdsByActionId` 是只读定长分页，`limit` 由调用方按请求和区块状态自定，协议不设固定上限，结果长度为 `min(limit, remaining)`，见[参与索引](https://github.com/LOVE20BSC/action/blob/main/docs/specs/01-executor-base.md)。Provider 额度写批量例外仅覆盖 [`GroupActionExecutor.addProviderQuota` / `removeProviderQuota`](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md)。这两个授权外层入口保留调用方自定的批次大小，任一项失败时整笔交易回滚，调用者可缩小输入后重试。该批次长度不构成第三方必须完整遍历或完成的后续流程，Core 与其他模块的写批量规则另行适用

#### 5. 数学和单位

- [ ] 每个变量的单位、精度和分母已定义
- [ ] 向上取整、向下取整、余数和溢出处理明确
- [ ] 除数为零、供应量为零和总量为零均有规则
- [ ] 公式示例与公式本身一致

#### 6. 失败原子性

- [ ] 外部调用失败是否全部回滚
- [ ] 批量操作任一项失败是否整体回滚
- [ ] 更新、交互顺序是否避免重入和半完成状态
- [ ] 失败后是否不会留下已扣余额、已记次数或错误索引

#### 7. 验收

- [ ] 每个关键流程至少有成功、边界、失败三个场景
- [ ] 场景矩阵至少包含测试文件/用例名、输入、前置状态、操作、预期状态/事件/错误、判定命令和证据路径
- [ ] 测试要求没有只写“覆盖充分”或“通过测试”

### 第三轮：跨文档一致性

建立以下矩阵，逐项打勾：

| 主题 | 必须互相一致的文件 | 核查内容 |
| --- | --- | --- |
| 身份 | `CONTEXT.md`、Core、Action、Group Chat | 业务主体是否始终是 `memberId` |
| 时间 | `CONTEXT.md`、Core `03-phase`、Action `02-phase-model`、Group Chat Query | Phase、治理 Round、行动轮次是否可推导且不冲突 |
| 回调 | Core 的 `01`、`05`、`06`、`08`，Action 的 `00-executor-interface` | Proposal 直接保存的 Executor/模式、创建数据原样转发、回调鉴权和失败回滚是否一致 |
| 激励 | Core `07-mint`、Action `07-minting`、`acceptance.md` | 首票预留、轮末结算、未达标份额释放和行动内分配是否守恒 |
| 发射 | Core `00-protocol-model`、`08-launch`、`acceptance.md`、CHANGES | Launch 构造期的依赖绑定和首币创建、发射次数与阈值是否一致 |
| 参与 | Action `03-participation`、`05-group-action-executor`、`06-service-executor`、Group Chat 类型规格 | LP/GroupAction 加入退出、Provider-only 归属、GroupService 无成员登记、资产和资格来源是否一致 |
| 群聊身份 | `CONTEXT.md`、Group Chat 全部模块 | owner、sender、admin 是否都按 NFT 身份运行 |
| 仓库边界 | `repositories.md`、各 README、规格依赖 | 是否存在越界 import、循环依赖或运行时依赖误标 |
| 验收 | `acceptance.md`、各 testing 文件、CHANGES | 每个承诺是否都有测试用例名、边界、失败优先级和证据位置 |

发现冲突时，必须记录两份原文、冲突影响和唯一修订方向。

### 第四轮：可实现性与证据

选择至少三条真实流程，尝试只根据当前规格写伪代码：

1. `MemberNFT.mint` → 费用计算 → NFT 铸造；
2. 每轮首笔正数 `Vote` → 同笔触发 Mint 预留 → Round 结束后治理/Proposal 激励结算；
3. `Launch` 构造函数 → 首个代币 → AirdropDistributor → 首币 Pair；`Stake` 在首次质押时读取该 Pair；
4. 一条 Action 加入/退出/验证/铸造流程；
5. 一条 Group Chat 发言和黑名单流程。

每条流程都检查：

- [ ] 不需要猜测缺失参数
- [ ] 不需要阅读旧代码才能决定 BSC 行为
- [ ] 能写出成功和失败断言
- [ ] 能确定事件和状态差异
- [ ] 能确定部署顺序和外部地址来源

伪代码无法落地的位置就是规格缺口，至少标为 P1。

## 五、协议专项检查

### Core

- [ ] MemberNFT ID 从 `1` 开始且不复用
- [ ] NFT 转移只改变当前控制者，不回写历史
- [ ] Stake 的 LP 与加速质押不产生 SL/ST 凭证
- [ ] 解锁申请、等待期、提取和融合的权限及资产变化闭合
- [ ] `Phase` 的生成、观测、校准和历史不可回写
- [ ] Submit/Vote 的主体、门槛、增量投票和回调一致
- [ ] `totalRewardReserved` 每轮只增加一次
- [ ] `totalRewardReserved >= totalRewardMinted + totalRewardBurned`
- [ ] Proposal 激励以当轮总票权为分母，准备和单项预览无需读取提案列表
- [ ] 未达标提案的逐项销毁幂等，全轮未达标时最终释放取整尾差
- [ ] Launch 上限优先于阈值判断，`threshold == 0` 不除零
- [ ] `Launch` 构造函数同时完成依赖绑定和首个代币部署
- [ ] 代币创建只能通过 Launch 的内部路径完成

### Action

- [ ] Proposal 直接保存 `executor` 与 `executorMode`；创建、推举和投票只回调该 Executor，不存在 ActionTarget 或行动注册表
- [ ] `creationData` 原样交给具体 Executor 解析；不存在特殊 20 字节地址前缀，也不存在 Target 先剥离前缀再转发
- [ ] 三个 Executor 在 Submit 鉴权后、配置校验前对同一 token/action 的重复创建回 `AlreadyCreated(tokenAddress, actionId)`；`NoCallback` 与 `Callback` 的地址规则由 Core 统一执行
- [ ] `proposalId == actionId` 的别名边界清楚
- [ ] LP、Group Action、Service 的阶段映射分别可推导
- [ ] LP/GroupAction 的加入、追加、Provider 额度资产、部分撤回、退出的账本互不抵扣；Provider-only 参与（自有额为零、Provider 额为正）形成当前归属
- [ ] Group Action 参与索引的加入、退出、归属计数在最后一个关系退出后归零；不存在跨 Executor 强制清理入口
- [ ] Round 历史的懒继承不会把退出状态错误继承
- [ ] 验证者每轮唯一当选（平票保留领先者）、批次游标和不可接管规则可执行
- [ ] 验证不完整时行动激励为零，底层 Proposal 激励仍可独立处理
- [ ] Service 只复用已完成验证的 Group Action，聚合范围和代币关系明确；GroupService 没有独立加入、退出或成员登记
- [ ] GroupService 不提供参与量或 `joinTokenAddress` 查询；行动社区代币由 `GroupServiceExecutor.actionTokenAddress` 返回，行动社区的 GroupAction 的非同代币参与资产从绑定的 `GroupActionExecutor.joinTokenAddress` 查询
- [ ] Owner 结算读取链群的当轮参与快照，取消激活后仍可领取历史激励
- [ ] 成员批量结算使用等长 `rounds[]`/`actionIds[]`，鉴权先于形状、形状先于数量，最多 4 项且整批原子
- [ ] Provider/Partner 服务批量使用等长 `sourceActionIds[]`/`groupIds[]`，最多 32 项且整批原子
- [ ] GroupAction 成员激励没有销毁面，`memberReward` 与 `MemberRewardMinted.burnAmount` 恒为 0；验证者押金扣罚单独登记

### Group Chat

- [ ] 一个 MemberNFT 只能对应一个 Chat
- [ ] `senderId`、owner、admin 全部按 MemberNFT 校验
- [ ] 不存在默认 NFT 映射和地址主体接口
- [ ] owner 的资格绕过范围明确，admin 不会意外绕过黑名单
- [ ] scope → ban → before → 写入 → 事件 → after 的顺序固定
- [ ] `beforePost` 失败回滚，`afterPost` 失败保留消息并记录错误
- [ ] 消息、提及、引用、分页和 Round 索引的边界明确
- [ ] 五类 Chat（社区主群、治理群、链群行动主群、链群行动治理群、owner 管理型链群）的资格和黑名单权重来源逐一对应
- [ ] Group Action 当前归属、GroupService 角色和 Group Chat 发言资格是三套不同事实；GroupService 角色不创建群聊参与关系
- [ ] 四个 Manager 都公开 `VOTE_ADDRESS()`；两个 GroupAction Manager 公开 `SUBMIT_ADDRESS()`，且 Submit 从 Vote 派生而不是从 Executor 推断
- [ ] 部署配置分别使用 `GROUP_ACTION_MAIN_MANAGER_ADDRESS` 与 `GROUP_ACTION_GOV_MANAGER_ADDRESS`
- [ ] `GroupActionMainManager` 与 `GroupActionGovManager` 对无效、越过 Proposal 总数或 `NoCallback` 的 action 统一回 `ActionNotExist`；激活时从 `Submit.proposalExecutor` 解析并按 group 记录 executor；重复激活在各自 Manager 内回 `AlreadyManaged(existingGroupId)`
- [ ] `GroupActionChatActivated` 可由两个 GroupAction Manager 发射，索引器保留 emitter 并按 `am` / `ag` 区分行动主群与治理群
- [ ] 黑名单双阈值、撤票、刷新和权重快照可复现

### Compatibility

- [ ] 每个目标 profile 有独立地址、区块、代码摘要和提交
- [ ] WETH、Factory、Pair、Router 均有真实调用结果
- [ ] 记录 token 顺序、储备、供应、手续费、报价和舍入
- [ ] 覆盖 Pair 创建、LP 铸造/销毁、Swap、滑点容忍度和失败回滚
- [ ] 包含 Stake 加入、手续费结算、销毁和提取场景
- [ ] 未验证 profile 不会进入部署配置
- [ ] 测试仓库不成为生产合约运行时依赖

## 六、迁移与旧代码引用审查

### 迁移矩阵

对每个旧组件检查：

- [ ] 旧仓库和路径存在
- [ ] 来源提交已固定
- [ ] 新状态是保留、重构、修改、删除或新增之一
- [ ] 新位置明确
- [ ] CHANGES 与当前拆分规格一致
- [ ] 删除项没有在当前规格重新出现

旧代码引用格式统一为；提交版本集中查看 [`repositories.md`](repositories.md#旧代码基线)：

```text
LOVE20TKM/<repo>/<path>[#<function-or-symbol>]
```

`#<function-or-symbol>` 仅在需要定位符号时填写；仅提及仓库或组件时可以不写路径。只有无法访问、路径未固定或集中基线表尚未固定提交的引用，才标为“需人工验证”。不要接受只有文件名、模糊仓库目录或过大的行号范围。

### 组织边界

- [ ] `LOVE20TKM` 只读约束在迁移流程、脚本和验收中一致
- [ ] 旧组织地址、存储和历史状态没有被误写成 BSC 运行时依赖
- [ ] 首币 distributor 为本仓 `AirdropDistributor`，空投数据来源（来源链、来源区块、Merkle Root、首币地址）可追溯且可独立复算
- [ ] `interface-test` 是前端开发入口，`interface` 只在验收后人工同步
- [ ] `launch` 未被错误创建为独立代码库

## 七、安全、经济和可运维性审查

### 权限

- [ ] 每个写接口只有一个明确权限来源，写成 modifier 且为首道判定；同名 modifier 的每份副本都判 `msg.sender`（或 `_is*` 谓词）；跑 `./matt-gov/script/check_caller_auth.sh` 应输出 `violations: 0`
- [ ] NFT 转移后权限实时读取 owner，不缓存旧地址
- [ ] 回调、Launch、Executor 的调用链不能被旁路
- [ ] 外部合约地址检查非零、代码存在和初始化完成

### 资金与供应

- [ ] 所有代币转移前后余额守恒
- [ ] 最大铸币上限、预留、铸造、销毁不会重复计算
- [ ] LP 手续费增量不会被错误分配给旧质押者
- [ ] Provider 额度、二次分配和失败回滚不会锁死资金

### Gas 与可运维性

- [ ] 用户可控数组和集合有写入上限；[`GroupActionExecutor.addProviderQuota` / `removeProviderQuota`](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md) 是以调用方批次为边界的具名例外
- [ ] 历史扫描、Proposal 聚合和索引清理有界
- [ ] 批量接口仅在声明固定最大值时记录最大成功规模、首次失败规模及 N/N+1 边界。[`GroupActionExecutor.addProviderQuota` / `removeProviderQuota`](https://github.com/LOVE20BSC/action/blob/main/docs/specs/05-group-action-executor.md) 的两个调用方自定批次入口不使用这些最大值断言，33 项与失败整笔回滚是批次和原子性证据，不表示协议最大值；其他上限和边界要求不变
- [ ] 单轮当选不可替换、失联验证者、成员奖励 4 项上限与服务奖励 32 项上限等不可逆或可执行取舍有运维说明

## 八、问题分级与放行门槛

### P0：阻塞

- 权威入口冲突，导致实现者可能写出两种行为
- 核心接口、权限或部署顺序缺失
- 资金、供应或激励存在可重复铸造、锁死或越权风险
- 关键公式或状态机无法实现

处理：停止实现，修规格并重审。

### P1：实现前必须修复

- 公式分母、零值、舍入或状态边界不完整
- 回调、事件、错误或批量边界缺失
- 跨文档术语、依赖或阶段映射不一致
- 伪代码需要猜测关键行为

处理：进入实现前修复；修复后至少重跑相关专项和跨文档审查。

### P2：不阻塞但应修复

- 旧引用不精确但不影响行为判断
- 示例、导航或事件字段说明不完整
- 重复解释、过时统计和格式问题

### P3：后续优化

- 可读性、排版、额外图示或非关键示例

## 九、审查报告格式

```markdown
# LOVE20BSC 文档审查报告

审查提交：<sha>
审查日期：<date>

## 结论
- 是否可以开始实现：是 / 否
- P0：N
- P1：N
- P2：N
- P3：N

## P0 / P1 问题
### [P1] <一句话标题>
- 文件：`core/docs/specs/07-mint.md:42`
- 证据：引用原文或公式
- 问题：说明两种解释或缺失条件
- 影响：指出会导致错误实现、部署失败或验收无法判定
- 建议：给出唯一可执行的修订方向

## 跨文档矩阵
| 主题 | 文件 | 结果 | 证据 |
| --- | --- | --- | --- |

## 旧代码引用清单
| 当前文件 | 旧引用 | 提交/路径 | 状态 |
| --- | --- | --- | --- |

## 放行条件
1. ...
2. ...
```

每个问题只描述一个根因；不要把多个问题合并成“文档不完整”。报告最后必须明确：可以开始实现，还是必须先修规格。

## 十、完成标准

全文档审查只有同时满足以下条件才算完成：

- [ ] 所有必审文件已逐文件检查
- [ ] 规范入口和链接无歧义、无断链
- [ ] 跨文档矩阵无未解释冲突
- [ ] 至少三条关键流程可仅按当前规格写出伪代码
- [ ] 所有 P0 已关闭
- [ ] 所有影响正确性的 P1 已关闭或明确阻塞实现
- [ ] 旧代码引用均可追溯或标记人工验证
- [ ] 验收场景有输入、断言和证据位置
- [ ] 报告中给出明确放行结论
