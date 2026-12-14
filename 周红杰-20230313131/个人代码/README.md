# 周红杰 · 个人代码归档

> 学号：20230313131  
> GitHub：`zhou01hj`  
> 负责方向：画布编辑器、几何/碰撞检测、边界夹取、撤销重做、手势交互与冲突反馈

本目录是本人负责模块的归档副本，便于按人查看。可运行工程仍以仓库根目录的 `entry/` 为准，本目录不单独参与编译。

## 一、模块清单

| 本目录文件 | 工程内实际路径 | 作用 |
|---|---|---|
| `EditorView.ets` | `entry/src/main/ets/view/EditorView.ets` | Canvas 绘制、选中、拖动、旋转/缩放、删除、保存弹窗、冲突反馈 |
| `Geometry.ets` | `entry/src/main/ets/model/Geometry.ets` | 旋转点、旋转后 AABB、点命中、重叠面积 |
| `LayoutEngine.ets` | `entry/src/main/ets/model/LayoutEngine.ets` | 冲突检测、命中排序、边界夹取、移动/旋转/缩放反馈 |
| `HistoryStack.ets` | `entry/src/main/ets/model/HistoryStack.ets` | 30 步快照、撤销/重做 |
| `CanvasThumbnail.ets` | `entry/src/main/ets/components/CanvasThumbnail.ets` | 方案列表缩略图绘制 |
| `Pill.ets` | `entry/src/main/ets/components/Pill.ets` | 分类/筛选胶囊组件 |
| `tests/Geometry.test.ets` | `entry/src/ohosTest/ets/test/Geometry.test.ets` | Hypium 几何设备侧用例 |
| `tests/History.test.ets` | `entry/src/ohosTest/ets/test/History.test.ets` | Hypium 历史栈设备侧用例 |
| `tests/run-core-tests.cjs` | `tools/run-core-tests.cjs` | 20 条 Node 侧回归脚本（同时覆盖两人模块） |

## 二、实现要点

- 画布与业务坐标分离：业务使用 cm，Canvas 使用 vp，按 `canvasScale` 换算。
- 旋转包围盒：四角绕中心旋转后取 min/max；点命中先逆旋转到本地坐标。
- 冲突判定：AABB 相交面积占较小物件面积的比例 > 2%，仅边缘接触不算。
- 边界夹取：按旋转后包围盒的 left/top/right/bottom 计算 dx/dy，一次修正回空间。
- 历史栈：保存 JSON 字符串而非对象引用，避免后续修改污染快照。
- 手势：`PanGesture` 的 `offsetX/offsetY` 转为 cm；`onClick`/`onTouch` 本地坐标负责选中。

## 三、测试

```powershell
node tools/run-core-tests.cjs
```

最近结果：`TOTAL 20 PASS 20 FAIL 0`，本人在其中负责 8 条（几何、命中、冲突、边界、历史栈）。

## 四、Git 提交记录

| Commit | 说明 | 涉及文件/功能 |
|---|---|---|
| `6cab4e3` | 实现几何包围盒、命中测试、边界夹取与撤销重做 | `Geometry.ets`、`LayoutEngine.ets`、`HistoryStack.ets` |
| `1f9abd4` | Canvas 画布、选中拖动、旋转缩放与冲突反馈 | `EditorView.ets`、`CanvasThumbnail.ets`、`Pill.ets` |
| `b634433` | 增加几何/历史回归与 Hypium 设备侧用例 | `tools/run-core-tests.cjs`、`Geometry.test.ets`、`History.test.ets` |

> 以上提交均以周红杰本人 GitHub 账号 `zhou01hj` 归属，可在仓库提交历史中核验。
