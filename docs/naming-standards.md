# Solidity 命名规范

## 一、适用范围

适用于 `core`、`action`、`group-chat`、`libs`、`tools`、`periphery` 的自有 `src/`。测试和脚本按所在仓约定。标准接口沿用原名，固定上游源码遵循上游标准。

## 二、兼容性

优先保持已发布的 ABI。函数名和参数类型影响 selector，字段改名也会影响 ABI JSON、具名调用和生成的客户端。[接口兼容性](dev-standards.md#41-接口文件与声明)

## 三、词形

| 对象 | 写法 |
| --- | --- |
| 合约、库、结构体、枚举及枚举成员 | `PascalCase` |
| 公开函数、可变 public 状态、普通字段、参数、返回值和局部变量 | `lowerCamelCase` |
| 非公开可变状态、合约 internal/private 函数 | `_lowerCamelCase`。库内函数可省略前导下划线 |
| 常量、immutable、部署后固定的配置 | `UPPER_SNAKE_CASE`，无前导下划线 |

名称带上业务对象，避免裸 `data`、`state`、`info`、单字母语义前缀和含糊缩写。函数与状态名禁用 `Data` 后缀。缩写、禁词和标准接口豁免见[命名检查器](../script/check_naming.py)。

### 3.1 冻结值

大写 getter 仅用于零参数、部署后固定的值。固定配置优先通过同名 public 状态提供。运行期可设置的地址和按键查询用小驼峰。

## 四、函数文法

### 4.1 写函数与守卫

- 写操作以具体动词开头，互逆操作保持词根一致，例如 `add` / `remove`、`set` / `clear`、`join` / `exit`。公开名描述单一业务动作，避免拼接 `And` 或实现细节 `Try`、`Maybe`、`IfNeeded`。
- 自有函数禁用 `get`、`fetch` 等通用动词前缀，完整列表见[检查器](../script/check_naming.py)的 `BANNED_VERBS`。公开函数禁止重载。
- 只读检查不满足即回滚时用 `_check<对象>`，存在性用 `_checkExisting<对象>`。可以返回校验中已算出的值。N24 禁用 `_require*`、`_validate*` 守卫前缀。

### 4.2 读函数

按返回的业务内容命名。内部辅助以取值为目的且缺失时主动回滚，用 `_xxxOrRevert`。返回业务结果或仅透传依赖异常时，直接按结果命名。

### 4.3 回调

协议回调用 `on<Event>`，插件钩子用 `before<Event>` / `after<Event>`。执行验证的动作用 `verify*`。

## 五、布尔

带参数且只返回一个布尔值的公开查询用 `is`、`has`、`can` 或 `should` 开头。零参状态 getter 和布尔字段可用 `activated`、`postingAllowed` 等正向状态名。多返回值查询按整体结果命名。

## 六、批量

批量写用复数宾语，如 `addProviderQuotas`。批量判断用 `Batch` 后缀，如 `isMemberIdBatch`。批量读取写清所用的键数组。

## 七、读函数的载荷、键与聚合

### 7.1 文法

公开查询用 `<noun>[<Kind>][By<Key>…][Count]`。函数名表达结果和查询方向，参数表表达完整范围。

### 7.2 返回内容

记录用业务名词，必要时加 `Info` / `Infos` 消歧。编号、数额和地址集合可用 `Ids`、`Amounts`、`Addresses`，实体地址集合也可直接用 `tokens` 等复数名。

### 7.3 `By<Key>`

- 仅列区分方向或范围的键，多键按参数顺序。固定条件用限定词。层级键 `ByLayer` 或 `ByLayers` 放在最后。例见 `providerQuotasByMemberId` 和 `providerQuotasByProviderId`，代币、链群等共同条件留在参数中。
- 键对应同名参数或结构体入参的直接字段，区分 `Id` 和 `Ids`。与已有 getter 重名时保留 getter，按用途限定参数名。匹配键时可去掉 `added`、`removed`、`checked`、`requested` 前缀，例如 `requestedProposalIds` 匹配 `ByProposalIds`。

### 7.4 聚合

基数用 `Count` 收尾。多项数值求和用 `total` 前缀，范围可以是社区、行动、链群、成员或角色，如 `totalActionFinalScore`、`totalGeneratedActionRewardByGroupId`。按轮记录增减流量时区分 `total*Added`、`total*Removed` 与当前存量。N21 按实际求和含义人工核对。

### 7.5 分页

分页函数名省去 `Page`、`Paged`、`Paginated` 和 `List`。公开返回值中的总数用 `totalCount`，内部辅助可用 `total`。[分页参数与行为](dev-standards.md#43-集合读取函数)

### 7.6 单条与集合

同类记录使用同一词根，如 `providerQuota` 与 `providerQuotasByMemberId`。只读某个属性时写明属性，例如 `proposalIds`。

### 7.7 不用 Of

自有公开函数禁用 `Of` 词段。单实体属性由参数确定主体，筛选集合用 `By<Key>`。标准接口 `ownerOf` 等沿用标准名。内部读函数可用 `Of` 表达清晰的归属关系。

## 八、状态变量与类型

- 标量、数组映射写成 `<value>By<Key>`，完整记录可用主体名，如 `_memberStake`。数组用复数。存储根布局用 `_layout`，库的存储引用用 `self`。布局内固定配置和可变字段遵循词形规则。
- 可变状态用 `State`，写入后固定的记录用 `Record`，读取记录用 `Info`，输入包用 `Params`，配置用 `Config`。计算中间体用具体名词，保留约定的业务类型，如 `MemberStake` 和 `TotalStake`。

## 九、量纲

- `Amount` 表示代币最小单位数量，`Shares` 表示份额，`GovPower` 表示治理权，`VoteAmount` 表示治理票数，`Weight` 表示权重。比例用 `Ratio`，精度见[开发规范](dev-standards.md#52-命名与状态)。
- `Blocks` 表示区块数，`Timestamp` 表示秒级时间戳，`Index` 表示序号。阶段和业务轮分别用 `Phase`、`Round`。[阶段与轮次](https://github.com/LOVE20BSC/docs/blob/main/GLOSSARY.md#身份与轮次)

## 十、跨仓术语

- 协议身份用 `memberId`。链群和群聊各用 `groupId` 指代各自的 NFT。群聊发言者、操作者、验证者、提供者、合伙人分别用 `senderId`、`operatorId`、`verifierId`、`providerId`、`partnerId`。ERC-721 令牌语义使用 `tokenId`。
- Core 提案及通用回调用 `proposalId`，行动业务对同一编号用 `actionId`。需要区分来源与服务时加 `source`、`service` 等限定词。
- 实体地址用 `Address` 后缀，如 `tokenAddress`。角色或流向地址用 `owner`、`recipient`、`distributor`、`from`、`to`。只有对称的通用代币对沿用 `tokenA`、`tokenB`，社区与父币使用 `tokenAddress`、`parentTokenAddress`。

## 十一、参数与返回值

- 同一业务字段在接口、实现、结构体、事件和 getter 中保持语义一致。参数与返回值无下划线前后缀。群聊的 scope、ban 来源与前后置插件入参加 `Address` 避开 getter 冲突，配置字段保留角色名。
- 函数定位键按作用域从大到小排列，社区之后先轮次，再提案、行动和人员 ID。批量的 `rounds` 与 `actionIds` 按下标配对。库的 `self` 和依赖放在业务参数前，转发顺序一致。分页窗口或收款地址放在相应入口末尾。事件字段顺序见[事件规范](event-standards.md#61-字段顺序)。
- 新接口的返回值具名，注明具体对象。数组返回值与函数名冲突时可用 `<noun>List`。实现沿用已冻结接口的返回形态。

## 十二、接口与修饰器

接口用 `I<Name>`，事件与错误子接口用 `I<Name>Events`、`I<Name>Errors`，基类用 `<X>Base`。预检枚举成员与对应错误同名。修饰器用 `only<Role>` 或 `non<State>`，同一授权主体保持同名。

## 十三、检查器

在 Matt-Gov 运行 `python3 script/check_naming.py --check`，检查相对[命名基线](../registry/naming-baseline.txt)的新增违规。编号与自动判据见[检查器实现](../script/check_naming.py)，冻结状态、聚合含义和查询用途需按实际行为核对。
