/*
 * 空间造物局 - 核心业务逻辑自动化测试
 *
 * 说明：
 * 1. 本脚本直接读取 entry/src/main/ets 下的 ArkTS 领域模块，用 TypeScript
 *    transpileModule 转为 CommonJS 后在 Node.js 中执行，测试的是 App 使用的同一份源码。
 * 2. 设备侧还有 entry/src/ohosTest 下的 Hypium 用例；本脚本用于在没有连接真机时
 *    也能对几何、冲突、撤销、校验、序列化和方案服务进行可重复回归。
 */
const fs = require('fs');
const path = require('path');
const assert = require('assert');

const ts = require('C:/Users/30258/.hvigor/project_caches/d0df98714ef90168bee09cf10cd166bc/workspace/node_modules/.pnpm/typescript@4.7.4/node_modules/typescript');

const root = path.resolve(__dirname, '..');
const sourceRoot = path.join(root, 'entry/src/main/ets');
const buildRoot = path.join(__dirname, '.test-build');
const files = [
  'model/Types.ets',
  'common/Theme.ets',
  'model/Geometry.ets',
  'model/LayoutEngine.ets',
  'model/HistoryStack.ets',
  'model/Catalog.ets',
  'model/PlanValidator.ets',
  'model/PlanModel.ets',
  'service/PlanStore.ets',
  'service/PlanService.ets'
];

function clean(dir) {
  if (fs.existsSync(dir)) {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function transpile() {
  clean(buildRoot);
  for (const relative of files) {
    const input = path.join(sourceRoot, relative);
    const output = path.join(buildRoot, relative.replace(/\.ets$/, '.js'));
    fs.mkdirSync(path.dirname(output), { recursive: true });
    const source = fs.readFileSync(input, 'utf8');
    const result = ts.transpileModule(source, {
      compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2020,
        esModuleInterop: true,
        removeComments: false
      },
      fileName: input,
      reportDiagnostics: true
    });
    const errors = (result.diagnostics || []).filter(d => d.category === ts.DiagnosticCategory.Error);
    if (errors.length > 0) {
      const text = errors.map(d => ts.flattenDiagnosticMessageText(d.messageText, '\n')).join('\n');
      throw new Error(`transpile failed for ${relative}:\n${text}`);
    }
    fs.writeFileSync(output, result.outputText, 'utf8');
  }
}

function load(relative) {
  return require(path.join(buildRoot, relative));
}

transpile();

const {
  SpaceObject,
  SpacePlan,
  ValidationResult
} = load('model/Types.js');
const Geometry = load('model/Geometry.js');
const Layout = load('model/LayoutEngine.js');
const { HistoryStack } = load('model/HistoryStack.js');
const Validator = load('model/PlanValidator.js');
const Model = load('model/PlanModel.js');
const { MemoryPlanStore } = load('service/PlanStore.js');
const { PlanService, MAX_PLANS } = load('service/PlanService.js');

let passed = 0;
let failed = 0;
const rows = [];

function test(owner, name, fn) {
  try {
    fn();
    passed++;
    rows.push({ owner, name, status: 'PASS', detail: '' });
    console.log(`PASS  [${owner}] ${name}`);
  } catch (error) {
    failed++;
    rows.push({ owner, name, status: 'FAIL', detail: error.message });
    console.log(`FAIL  [${owner}] ${name}`);
    console.log(`      ${error.message}`);
  }
}

function makeObject(id, x, y, w, h, rotation = 0, z = 1) {
  return new SpaceObject(id, 'desk', id, x, y, w, h, rotation, '#3B82F6', z);
}

function nameOfLength(length) {
  return '空'.repeat(length);
}

async function main() {
  // ---------------- 周红杰：几何 / 冲突 / 边界 / 历史 ----------------
  test('周红杰', '旋转 90° 后包围盒宽高互换', () => {
    const obj = makeObject('rotated', 100, 100, 100, 40, 90);
    const bounds = Geometry.getObjectBounds(obj);
    assert.ok(Math.abs((bounds.right - bounds.left) - 40) < 0.001);
    assert.ok(Math.abs((bounds.bottom - bounds.top) - 100) < 0.001);
  });

  test('周红杰', '旋转矩形内点命中判断', () => {
    const obj = makeObject('rotated-hit', 100, 100, 100, 40, 90);
    assert.strictEqual(Geometry.pointInObject(obj, 150, 150), true);
    assert.strictEqual(Geometry.pointInObject(obj, 150, 180), false);
  });

  test('周红杰', '两个物件明显重叠返回冲突', () => {
    const a = makeObject('a', 0, 0, 100, 100);
    const b = makeObject('b', 50, 50, 100, 100);
    const pairs = Layout.findConflicts([a, b]);
    assert.strictEqual(pairs.length, 1);
    assert.strictEqual(pairs[0].ratio, 25);
  });

  test('周红杰', '仅边缘接触不算重叠（边界）', () => {
    const a = makeObject('a', 0, 0, 100, 100);
    const b = makeObject('b', 100, 0, 100, 100);
    assert.strictEqual(Layout.findConflicts([a, b]).length, 0);
  });

  test('周红杰', '物件越界被夹回空间内', () => {
    const obj = makeObject('clamp', -20, -30, 100, 80);
    const feedback = Layout.moveObject([obj], 'clamp', -20, -30, 800, 600);
    assert.strictEqual(feedback.boundaryHit, true);
    assert.strictEqual(feedback.objects[0].x, 0);
    assert.strictEqual(feedback.objects[0].y, 0);
  });

  test('周红杰', '命中测试优先返回层级更高的物件', () => {
    const bottom = makeObject('bottom', 0, 0, 100, 100, 0, 1);
    const top = makeObject('top', 20, 20, 100, 100, 0, 5);
    const hit = Layout.hitTest([bottom, top], 40, 40);
    assert.strictEqual(hit.id, 'top');
  });

  test('周红杰', '撤销与重做恢复快照', () => {
    const history = new HistoryStack(30);
    const stateA = '[{"x":0}]';
    const stateB = '[{"x":50}]';
    history.push(stateA);
    const undo = history.undo(stateB);
    assert.strictEqual(undo, stateA);
    assert.strictEqual(history.canRedo(), true);
    const redo = history.redo(stateA);
    assert.strictEqual(redo, stateB);
  });

  test('周红杰', '空历史栈撤销返回 null（异常边界）', () => {
    const history = new HistoryStack(30);
    assert.strictEqual(history.undo('[]'), null);
    assert.strictEqual(history.redo('[]'), null);
    assert.strictEqual(history.canUndo(), false);
  });

  // ---------------- 韩瑾：名称 / 序列化 / 方案服务 ----------------
  test('韩瑾', '合法名称与 20/21 字符边界', () => {
    assert.strictEqual(Validator.validatePlanName('暖光宿舍').ok, true);
    assert.strictEqual(Validator.validatePlanName(nameOfLength(20)).ok, true);
    assert.strictEqual(Validator.validatePlanName(nameOfLength(21)).ok, false);
  });

  test('韩瑾', '空白名称与单字符名称被拒绝（异常）', () => {
    assert.strictEqual(Validator.validatePlanName('   ').ok, false);
    assert.strictEqual(Validator.validatePlanName('  A  ').ok, false);
  });

  test('韩瑾', '重复名称自动追加序号', () => {
    assert.strictEqual(Validator.uniquePlanName('宿舍方案', []), '宿舍方案');
    assert.strictEqual(Validator.uniquePlanName('宿舍方案', ['宿舍方案']), '宿舍方案 (2)');
    assert.strictEqual(Validator.uniquePlanName('宿舍方案', ['宿舍方案', '宿舍方案 (2)']), '宿舍方案 (3)');
  });

  test('韩瑾', '方案序列化/反序列化保留对象、角度与时间', () => {
    const plan = Model.createPlan('回归方案', 'dorm', 1000);
    plan.objects.push(makeObject('obj-a', 10, 20, 100, 50, 15, 1));
    plan.objects.push(makeObject('obj-b', 300, 200, 60, 60, 90, 2));
    const raw = Model.serializePlans([plan]);
    const result = Model.deserializePlans(raw);
    assert.strictEqual(result.ok, true);
    assert.strictEqual(result.plans.length, 1);
    assert.strictEqual(result.plans[0].name, '回归方案');
    assert.strictEqual(result.plans[0].objects.length, 2);
    assert.strictEqual(result.plans[0].objects[1].rotation, 90);
    assert.strictEqual(result.plans[0].updatedAt, 1000);
  });

  test('韩瑾', '损坏 JSON 不抛异常并返回失败结果（异常）', () => {
    const result = Model.deserializePlans('{not-a-json');
    assert.strictEqual(result.ok, false);
    assert.strictEqual(result.plans.length, 0);
  });

  test('韩瑾', '空数据返回空列表而不是报错（边界）', () => {
    const result = Model.deserializePlans('');
    assert.strictEqual(result.ok, true);
    assert.strictEqual(result.plans.length, 0);
  });

  // ---------------- 方案服务（Mock Store） ----------------
  test('韩瑾', '首次启动生成 3 份示例方案并写入存储', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    const result = await service.bootstrap(2000);
    assert.strictEqual(result.ok, true);
    assert.strictEqual(result.plans.length, 3);
    assert.ok(store.value.length > 100);
  });

  test('韩瑾', '命名新建 3 份方案并保持唯一名称', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    let plans = (await service.bootstrap(2000)).plans;
    plans = (await service.create(plans, '方案甲', 'dorm', 3000)).plans;
    plans = (await service.create(plans, '方案甲', 'booth', 3001)).plans;
    plans = (await service.create(plans, '方案丙', 'dorm', 3002)).plans;
    assert.strictEqual(plans.length, 6);
    assert.strictEqual(plans[0].name, '方案丙');
    assert.ok(plans.some(p => p.name === '方案甲 (2)'));
  });

  test('韩瑾', '方案数量上限 20（边界）', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    let plans = (await service.bootstrap(2000)).plans;
    while (plans.length < MAX_PLANS) {
      const result = await service.create(plans, `批量${plans.length}`, 'dorm', 4000 + plans.length);
      assert.strictEqual(result.ok, true);
      plans = result.plans;
    }
    const overflow = await service.create(plans, '第 21 份', 'dorm', 5000);
    assert.strictEqual(overflow.ok, false);
    assert.strictEqual(overflow.plans.length, MAX_PLANS);
  });

  test('韩瑾', '复制方案生成独立 id 与副本名称', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    const plans = (await service.bootstrap(2000)).plans;
    const source = plans[0];
    const result = await service.duplicate(plans, source.id, 6000);
    assert.strictEqual(result.ok, true);
    assert.notStrictEqual(result.plan.id, source.id);
    assert.ok(result.plan.name.indexOf('副本') >= 0);
    assert.strictEqual(result.plans.length, 4);
  });

  test('韩瑾', '删除不存在方案返回业务错误（异常）', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    const plans = (await service.bootstrap(2000)).plans;
    const result = await service.remove(plans, 'missing-id');
    assert.strictEqual(result.ok, false);
    assert.strictEqual(result.plans.length, 3);
  });

  test('韩瑾', '自动保存草稿更新物件与更新时间', async () => {
    const store = new MemoryPlanStore();
    const service = new PlanService(store);
    const plans = (await service.bootstrap(2000)).plans;
    const target = plans[0];
    const objects = target.objects.slice();
    objects.push(makeObject('draft-extra', 400, 300, 50, 50));
    const result = await service.saveDraft(plans, target.id, objects, 7000);
    assert.strictEqual(result.ok, true);
    assert.strictEqual(result.plan.objects.length, target.objects.length + 1);
    assert.strictEqual(result.plan.updatedAt, 7000);
    const reloaded = Model.deserializePlans(store.value);
    const stored = reloaded.plans.find(p => p.id === target.id);
    assert.strictEqual(stored.objects.length, target.objects.length + 1);
  });

  console.log('\n----------------------------------------');
  console.log(`TOTAL ${passed + failed}  PASS ${passed}  FAIL ${failed}`);
  console.log('----------------------------------------');

  const report = [];
  report.push('空间造物局 - 核心业务逻辑自动化测试记录');
  report.push(`执行时间：${new Date().toISOString()}`);
  report.push(`执行方式：Node.js + TypeScript transpileModule（同一份 ArkTS 领域源码）`);
  report.push('');
  for (const row of rows) {
    report.push(`${row.status}  [${row.owner}] ${row.name}${row.detail ? ' :: ' + row.detail : ''}`);
  }
  report.push('');
  report.push(`TOTAL ${passed + failed}  PASS ${passed}  FAIL ${failed}`);
  fs.mkdirSync(path.join(root, 'docs'), { recursive: true });
  fs.writeFileSync(path.join(root, 'docs/test-output.txt'), report.join('\n') + '\n', 'utf8');

  if (failed > 0) {
    process.exit(1);
  }
}

main().catch(error => {
  console.error('HARNESS_ERROR', error);
  process.exit(2);
});
