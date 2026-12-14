# 韩瑾 · 个人代码归档

> 学号：20230313137  
> GitHub：`hanjin0410`  
> 负责方向：方案数据模型、名称校验、方案 CRUD、Preferences 持久化、首页/方案库/单页壳集成

本目录是本人负责模块的归档副本，便于按人查看。可运行工程仍以仓库根目录的 `entry/` 为准，本目录不单独参与编译。

## 一、模块清单

| 本目录文件 | 工程内实际路径 | 作用 |
|---|---|---|
| `Types.ets` | `entry/src/main/ets/model/Types.ets` | SpaceObject、SpacePlan、SpaceTemplate、ObjectType、结果对象 |
| `Catalog.ets` | `entry/src/main/ets/model/Catalog.ets` | 两套底图、八类物件、分类查询 |
| `PlanValidator.ets` | `entry/src/main/ets/model/PlanValidator.ets` | 名称 2—20 字符、空白/控制字符、重名序号 |
| `PlanModel.ets` | `entry/src/main/ets/model/PlanModel.ets` | 方案创建、JSON 序列化/反序列化、3 份示例方案 |
| `Theme.ets` | `entry/src/main/ets/common/Theme.ets` | 颜色、时间格式化、id 生成 |
| `PlanStore.ets` | `entry/src/main/ets/service/PlanStore.ets` | 存储接口与 MemoryPlanStore（测试替身） |
| `PlanRepository.ets` | `entry/src/main/ets/service/PlanRepository.ets` | Preferences 读写、失败时内存兜底 |
| `PlanService.ets` | `entry/src/main/ets/service/PlanService.ets` | bootstrap、创建、重命名、复制、删除、草稿保存、20 份上限 |
| `PlanCard.ets` | `entry/src/main/ets/components/PlanCard.ets` | 方案卡片与操作 |
| `HomeView.ets` | `entry/src/main/ets/view/HomeView.ets` | 首页、统计、最近方案、模板入口 |
| `PlansView.ets` | `entry/src/main/ets/view/PlansView.ets` | 方案库、筛选、空状态 |
| `Index.ets` | `entry/src/main/ets/pages/Index.ets` | 单页壳、视图切换、创建/删除/复制、全局提示 |
| `tests/PlanRules.test.ets` | `entry/src/ohosTest/ets/test/PlanRules.test.ets` | Hypium 名称规则设备侧用例 |
| `tests/PlanPersistence.test.ets` | `entry/src/ohosTest/ets/test/PlanPersistence.test.ets` | Hypium 序列化设备侧用例 |

## 二、实现要点

- 名称规则：`trim` 后合并空白，2—20 字符；空名、1 字符、超长、控制字符拒绝；重名自动追加 `(2)`/`(3)`。
- 数据安全：`deserializePlans` 对空字符串、损坏 JSON、缺字段分别兜底，不把异常抛到 UI。
- 方案业务：统一返回 `PlanActionResult`；创建检查 20 份上限和唯一名称；复制生成新 id 与副本名。
- 持久化：`getPreferences → get/put → flush`；失败保留内存副本并返回 false；首次启动生成 3 份示例方案。
- 单页壳：Index 持有唯一 plans 数据源，HomeView/PlansView/EditorView 只读或回调，避免路由与异步持久化竞态。

## 三、测试

```powershell
node tools/run-core-tests.cjs
```

最近结果：`TOTAL 20 PASS 20 FAIL 0`，本人在其中负责 12 条（名称边界/异常、重名、序列化、损坏 JSON、空数据、首次启动、创建/复制/删除、20 份上限、自动保存）。

## 四、Git 提交记录

| Commit | 说明 | 涉及文件/功能 |
|---|---|---|
| `d590319` | 初始化 SpaceStudio 工程与共享数据模型 | 工程配置、`Types.ets`、`Catalog.ets`、`Theme.ets`、`PlanStore.ets` |
| `b476b65` | 方案业务规则、名称校验与 Preferences 持久化 | `PlanModel.ets`、`PlanValidator.ets`、`PlanService.ets`、`PlanRepository.ets` |
| `b8ca7de` | 首页、方案库、命名新建与单页壳集成 | `HomeView.ets`、`PlansView.ets`、`PlanCard.ets`、`Index.ets` |
| `e3cbe24` | 补充需求说明书、README、架构图、截图与测试记录 | `docs/*`、`README.md`、方案测试 |

> 以上提交均以韩瑾本人 GitHub 账号 `hanjin0410` 归属，可在仓库提交历史中核验。
