# 空间造物局 · Space Studio

> 《鸿蒙高级应用开发工程师认证》期末大作业  
> 选题：**主题二 空间造物局——交互式空间布置与方案编辑 App**  
> 成员：周红杰（20230313131）、韩瑾（20230313137）  
> 开发环境：DevEco Studio 3.1.0.501 · HarmonyOS/OpenHarmony SDK API 9 · ArkTS/ArkUI Stage 模型

---

## 0. 成员材料（按两人分组，每人两类）

| 成员 | 个人报告 | 个人代码 |
|---|---|---|
| 周红杰（20230313131） | [Word 个人报告](成员材料/周红杰-20230313131/个人报告/鸿蒙高级应用开发工程师认证-20230313131-周红杰-期末大作业报告.docx) | [个人代码说明与归档](成员材料/周红杰-20230313131/个人代码/README.md) |
| 韩瑾（20230313137） | [Word 个人报告](成员材料/韩瑾-20230313137/个人报告/鸿蒙高级应用开发工程师认证-20230313137-韩瑾-期末大作业报告.docx) | [个人代码说明与归档](成员材料/韩瑾-20230313137/个人代码/README.md) |

分组规则：`成员材料/<姓名-学号>/` 下只有两个目录——`个人报告/`（Word 原件）和 `个人代码/`（本人模块归档 + `tests/` + 模块说明与提交记录）。个人代码是可读的归档副本，真正参与编译的源码仍在 `entry/src/main/ets/`。

---

## 1. 项目简介

**空间造物局**是一款面向宿舍、社团展位等小型空间的二维布置 App。用户从两套空间底图开始，把家具、陈列和装饰物件摆进画布，通过拖动、旋转、缩放和层级调整完成布局；App 会实时检查越界与明显重叠，并把每一次修改自动写入本地 Preferences。退出应用进程后重新打开，方案列表、缩略图、物件位置和编辑时间都能恢复，可继续编辑。

项目不是静态页面拼装：编辑器以 `Canvas` 实时重绘，手势/点击驱动命中测试和几何运算，撤销/重做使用快照栈，方案库通过 `PlanService` 完成创建、命名、复制、删除、数量上限和持久化。

### 核心体验

1. **选底图 → 摆物件 → 调布局**：2 套底图、8 类物件，支持添加、选中、拖动、旋转、缩放、层级调整、删除。
2. **边界与冲突反馈**：越界物件被夹回空间；重叠物件红色描边，顶部显示冲突数量。
3. **可回溯编辑**：30 步快照式撤销/重做，拖动结束自动保存。
4. **至少 3 份命名方案**：列表缩略图预览、重新打开、继续编辑、复制、删除。
5. **进程重启恢复**：Preferences + JSON，首次启动生成 3 份示例方案，之后读取用户数据。

---

## 2. 功能清单

| 编号 | 功能 | 说明 | 状态 |
|---|---|---|---|
| F1 | 两套空间底图 | 宿舍改造 800×600cm、社团展位 700×700cm | 已完成 |
| F2 | 八类物件 | 单人床、书桌、衣柜、椅子、沙发、展台、绿植、落地灯 | 已完成 |
| F3 | 画布编辑 | Canvas 绘制网格、墙体、物件与选中框 | 已完成 |
| F4 | 添加物件 | 物件库点击添加，自动选中并置于顶层 | 已完成 |
| F5 | 选中与拖动 | 点击命中测试，`PanGesture` 拖动，cm 坐标换算 | 已完成 |
| F6 | 旋转与缩放 | 选中面板 ±15° 旋转、±10% 缩放，边界夹取 | 已完成 |
| F7 | 删除与层级 | 删除选中物件、上移/下移一层 | 已完成 |
| F8 | 边界反馈 | 旋转/缩放/拖动后按包围盒夹回空间，Toast 提示 | 已完成 |
| F9 | 重叠反馈 | AABB 相交面积比 > 2% 判为冲突，红色描边 + 数量徽标 | 已完成 |
| F10 | 撤销/重做 | `HistoryStack` 30 步快照，按钮状态随栈变化 | 已完成 |
| F11 | 方案库 | 命名新建、缩略图列表、筛选、打开、复制、删除 | 已完成 |
| F12 | 自动保存/恢复 | 每次编辑回写 `SpacePlan`，JSON 写入 Preferences | 已完成 |
| F13 | 名称校验 | 2—20 字符，空名/超长/控制字符拒绝，重名自动追加序号 | 已完成 |
| F14 | 数量上限 | 最多 20 份方案，达到上限时给出业务提示 | 已完成 |
| F15 | 动画与提示 | 选中/弹窗/Toast/按钮过渡 | 已完成 |

---

## 3. 运行截图

| 首页 | 方案库 |
|---|---|
| ![首页](docs/screenshots/01-home.jpg) | ![方案库](docs/screenshots/02-plan-list.jpg) |

| 编辑器（空选中） | 选中 + 重叠反馈 |
|---|---|
| ![编辑器](docs/screenshots/03-editor.jpg) | ![选中与冲突](docs/screenshots/04-selection-conflict.jpg) |

| 命名保存弹窗 | 重启后恢复（7 件物件） |
|---|---|
| ![保存弹窗](docs/screenshots/05-save-dialog.jpg) | ![重启恢复](docs/screenshots/06-restored.jpg) |

演示视频：[docs/demo.mp4](docs/demo.mp4)（由 DevEco Previewer 实际渲染帧合成，覆盖首页 → 方案库 → 编辑器 → 添加物件 → 保存弹窗 → 重启恢复）。

---

## 4. 系统架构

![系统架构](docs/architecture.png)

### 分层说明

| 层 | 主要文件 | 职责 |
|---|---|---|
| 表现层 | `pages/Index.ets`、`view/HomeView.ets`、`view/PlansView.ets`、`view/EditorView.ets`、`components/*` | 单页壳导航、首页、方案库、画布编辑、弹窗和组件 |
| 领域层 | `service/PlanService.ets`、`model/LayoutEngine.ets`、`model/HistoryStack.ets`、`model/PlanValidator.ets` | 方案业务规则、碰撞/边界、撤销重做、名称校验 |
| 数据层 | `model/PlanModel.ets`、`model/Types.ets`、`service/PlanRepository.ets` | 数据模型、JSON 序列化、Preferences 读写 |
| 系统能力 | ArkUI、Canvas、PanGesture、Preferences、promptAction、hilog | 声明式 UI、绘制、手势、持久化、提示和日志 |

### 一次拖动的数据流

```
onTouch 命中测试
  → PanGesture.onActionUpdate 计算位移
  → LayoutEngine.moveObject：更新 cm 坐标
  → clampObject：按旋转后包围盒夹回空间
  → findConflicts：AABB 相交面积比检测
  → Canvas 重绘 + Inspector 刷新
  → onPanEnd → onCommit → PlanService.persist
  → PlanRepository → Preferences.put + flush
```

![业务流](docs/flow.png)

---

## 5. 目录结构

```
space_studio/
├─ AppScope/                         # 应用级配置与图标
├─ entry/
│  ├─ src/main/
│  │  ├─ ets/
│  │  │  ├─ entryability/EntryAbility.ts
│  │  │  ├─ pages/Index.ets           # 单页壳：首页/方案库/编辑器
│  │  │  ├─ view/HomeView.ets
│  │  │  ├─ view/PlansView.ets
│  │  │  ├─ view/EditorView.ets       # Canvas 编辑核心
│  │  │  ├─ components/PlanCard.ets
│  │  │  ├─ components/CanvasThumbnail.ets
│  │  │  ├─ components/Pill.ets
│  │  │  ├─ model/Types.ets
│  │  │  ├─ model/Catalog.ets
│  │  │  ├─ model/Geometry.ets
│  │  │  ├─ model/LayoutEngine.ets
│  │  │  ├─ model/HistoryStack.ets
│  │  │  ├─ model/PlanValidator.ets
│  │  │  ├─ model/PlanModel.ets
│  │  │  ├─ service/PlanStore.ets
│  │  │  ├─ service/PlanRepository.ets
│  │  │  ├─ service/PlanService.ets
│  │  │  └─ common/Theme.ets
│  │  └─ resources/
│  └─ src/ohosTest/ets/test/          # Hypium 设备侧用例（12 条）
├─ 成员材料/
│  ├─ 周红杰-20230313131/
│  │  ├─ 个人报告/                    # 周红杰 Word 报告
│  │  └─ 个人代码/                    # 周红杰模块归档 + tests
│  └─ 韩瑾-20230313137/
│     ├─ 个人报告/                    # 韩瑾 Word 报告
│     └─ 个人代码/                    # 韩瑾模块归档 + tests
├─ docs/                              # 需求说明书、图、截图、录屏、测试日志
├─ tools/run-core-tests.cjs           # Node 侧核心逻辑回归（20 条）
├─ build-profile.json5
├─ hvigorfile.ts
└─ README.md
```

---

## 6. 开发环境与运行方法

### 环境

- DevEco Studio **3.1.0.501**
- HarmonyOS/OpenHarmony SDK **API 9**（ets 3.2.12.5）
- Stage 模型，ArkTS/ArkUI
- 预览器：`Sdk/openharmony/9/previewer/common/bin/Previewer.exe`
- Node.js：DevEco 自带或 Node 18+（本仓库的测试脚本使用 Node 运行）

### 在 DevEco Studio 中运行

1. 打开 DevEco Studio，`File → Open` 选择本仓库根目录 `space_studio`。
2. 等待 `Sync Now` 完成；确认 `local.properties` 中的 `sdk.dir` 指向本机 HarmonyOS/OpenHarmony SDK。
3. 选择 `entry` 模块，设备选择 Previewer 或真机/模拟器。
4. 点击 Run，入口为 `pages/Index`。

### 命令行构建（可选）

```powershell
$env:JAVA_HOME = "C:\Program Files\Huawei\DevEco Studio\jbr"
$env:DEVECO_SDK_HOME = "C:\Users\<user>\AppData\Local\Huawei\Sdk\openharmony"
.\hvigorw.bat assembleHap --no-daemon
```

生成物：`entry/build/default/outputs/default/entry-default-unsigned.hap`。真机安装前需在 DevEco 中配置签名。

> 注意：hvigor 对工程路径中的非 ASCII 字符较敏感，建议将仓库放在纯英文路径下构建。

---

## 7. 数据模型与持久化

### 关键模型

```ts
class SpaceObject {
  id: string; typeId: string; label: string;
  x: number; y: number;          // cm，左上角
  width: number; height: number; // cm
  rotation: number;              // 0—359
  color: string; z: number;
}

class SpacePlan {
  id: string; name: string; templateId: string;
  spaceWidth: number; spaceHeight: number;
  objects: SpaceObject[];
  createdAt: number; updatedAt: number;
  version: number;
}
```

### 持久化键

- `space_studio_store` / `plans_json`
- 值：`SpacePlan[]` 的 JSON 字符串
- 保存时机：添加、删除、旋转、缩放、层级调整、拖动结束、保存弹窗确认、方案创建/复制/删除
- 读取时机：`Index.aboutToAppear → PlanService.bootstrap`
- 异常兜底：`PreferencesPlanStore` 读写失败时保留内存副本；`deserializePlans` 捕获损坏 JSON 并返回空列表

### 状态变化

```
加载方案 → 编辑态(dirty=true)
  → 拖动/旋转/缩放 → 实时重绘 + 冲突数量更新
  → 松开 → onCommit → 持久化 → dirty=false
  → 撤销/重做 → 快照恢复 → 持久化
  → 重启 → bootstrap → 方案列表/编辑器恢复
```

---

## 8. 测试

### 8.1 Node 侧核心逻辑回归（真实执行，20 条）

```powershell
node tools/run-core-tests.cjs
```

最近一次结果：

```
TOTAL 20  PASS 20  FAIL 0
```

覆盖：

- 周红杰（8 条）：旋转包围盒、旋转命中、重叠/边缘接触、越界夹取、层级命中、撤销重做、空历史栈。
- 韩瑾（12 条）：名称 2/20/21 边界、空白/单字符异常、重名序号、序列化往返、损坏 JSON、空数据、首次启动 3 份示例、命名新建 3 份、20 份上限、复制、删除不存在方案、自动保存草稿。

完整日志：[docs/test-output.txt](docs/test-output.txt)

### 8.2 Hypium 设备侧用例（12 条）

`entry/src/ohosTest/ets/test/`：

- `Geometry.test.ets`（4 条，周红杰）
- `History.test.ets`（2 条，周红杰）
- `PlanRules.test.ets`（3 条，韩瑾）
- `PlanPersistence.test.ets`（3 条，韩瑾）

在 DevEco 中配置 `ohosTest` 目标并安装 `@ohos/hypium` 后，可在真机/模拟器运行。设备侧用例与 Node 用例共用同一份领域源码，二者互为补充。

---

## 9. 团队分工

| 成员 | 学号 | 负责模块 | 关键文件 |
|---|---|---|---|
| 周红杰 | 20230313131 | 画布编辑器、几何与碰撞、边界夹取、撤销/重做、选中/拖动/旋转/缩放交互、冲突反馈 | `view/EditorView.ets`、`model/Geometry.ets`、`model/LayoutEngine.ets`、`model/HistoryStack.ets` |
| 韩瑾 | 20230313137 | 数据模型、空间/物件目录、方案业务规则、名称校验、Preferences 持久化、首页/方案库/新建与保存流程 | `model/PlanModel.ets`、`model/PlanValidator.ets`、`service/PlanService.ets`、`service/PlanRepository.ets`、`view/HomeView.ets`、`view/PlansView.ets`、`pages/Index.ets` |

### 接口约定

- `PlanService.persist(plans)`：编辑器每次 `onCommit` 调用，输入为完整方案数组。
- `EditorView.onCommit(name, objects, announce)`：编辑器向壳层回写名称和物件数组。
- `PlanService.bootstrap(now)`：返回 `PlanActionResult`，首次启动生成示例方案。
- `PlanStore`：`load(): Promise<string>` / `save(value): Promise<boolean>`，测试用 `MemoryPlanStore` 替换 Preferences。
- `LayoutEngine.moveObject/rotateObject/scaleObject`：输入物件数组、id、目标值/系数，返回 `MoveFeedback`（objects、boundaryHit、conflictCount）。

---

## 10. Git 协作

仓库：`https://github.com/zhou01hj/space-studio-harmony`

成员账号与提交：

| 成员 | GitHub 账号 | 主要提交 |
|---|---|---|
| 周红杰 | `zhou01hj` | 几何/碰撞/历史栈、编辑器 Canvas 与手势、冲突反馈、测试 |
| 韩瑾 | `hanjin0410` | 工程脚手架、数据模型、方案服务、Preferences、首页/方案库、需求文档 |

> 所有提交均使用成员本人账号完成；个人报告中的 Commit 短哈希以仓库 `git log` 为准。

---

## 11. 已知限制与后续计划

- 冲突检测使用旋转后 AABB，不是任意多边形 SAT；对极端斜放家具会偏保守。
- 当前为二维编辑，不含 3D 视角和真实尺寸导出。
- Preferences 适合单机小数据，方案数量上限 20；后续可迁移到 RDB 并增加导入/导出。
- 真机 Hypium 用例需要在 DevEco 中配置 `ohosTest` 目标和 Hypium 依赖；本仓库已提供 Node 侧可重复回归作为补充。

---

## 12. 学术说明

本项目为课程期末大作业，代码、截图、测试日志均由小组成员在 DevEco Studio/Previewer 中实际运行产生。演示视频由 Previewer 实际渲染帧合成，未使用在线素材或他人代码。
