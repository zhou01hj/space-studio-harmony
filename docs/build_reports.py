"""Build the two individual final reports from the course template."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEMPLATE = Path(r'E:\liulanqi\鸿蒙高级应用开发工程师认证_期末大作业个人报告模板.docx')
ROOT = Path(r'E:\harmony_workspace\space_studio')
OUT_DIR = ROOT / '成员材料'
OUT_DIR.mkdir(parents=True, exist_ok=True)

BODY = '宋体'
HEAD = '黑体'
INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x64, 0x74, 0x8B)
ACCENT = RGBColor(0xF9, 0x73, 0x16)
GREEN = RGBColor(0x0F, 0x76, 0x6E)
TEXT_WIDTH = 5.65

REPO = 'https://github.com/zhou01hj/space-studio-harmony'
REPO_HAN = REPO


def set_font(run, name=BODY, size=12, bold=False, color=INK):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)


def fill_cover(doc, member):
    values = {
        '学生姓名': '     学生姓名：           ' + member['name'] + '               ',
        '学    号': '     学    号：         ' + member['sid'] + '             ',
        '班    级': '     班    级：         23物联1                  ',
        '开课时间': '     开课时间：   2026—2027   学年    一   学期',
    }
    for p in doc.paragraphs:
        for key, value in values.items():
            if key in p.text:
                for i, run in enumerate(p.runs):
                    if i == 0:
                        run.text = value
                    else:
                        run.text = ''
                break


def remove_old_body(doc):
    body = doc.element.body
    children = list(body.iterchildren())
    start = -1
    for i, child in enumerate(children):
        if child.tag == qn('w:p'):
            text = ''.join(child.itertext())
            if '评分标准' in text:
                start = i
                break
    if start < 0:
        start = 0
    for child in children[start:]:
        if child.tag == qn('w:sectPr'):
            continue
        body.remove(child)


def body_para(doc, text='', indent=True, size=12, bold=False, color=INK,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align == WD_ALIGN_PARAGRAPH.JUSTIFY else align
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(text)
    set_font(r, BODY, size, bold, color)
    return p


def h1(doc, text, first=False):
    if not first:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, HEAD, 16, True, INK)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '4')
    bottom.set(qn('w:color'), 'F97316')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, HEAD, 14, True, INK)
    return p


def caption(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_font(r, BODY, 9, False, MUTED)
    return p


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), color)
    tcPr.append(shd)


def table(doc, headers, rows, widths=None, font_size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    t.autofit = False
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    t._tbl.tblPr.append(layout)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)
    for i, header in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.05
        set_font(p.add_run(header), HEAD, font_size, True, RGBColor(0xFF, 0xFF, 0xFF))
        shade(cell, '0F172A')
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.08
            p.paragraph_format.space_after = Pt(1)
            set_font(p.add_run(str(value)), BODY, font_size, False, INK)
    if widths:
        total = sum(widths)
        for i, width in enumerate(widths):
            scaled = width * TEXT_WIDTH / total
            t.columns[i].width = Inches(scaled)
            for row in t.rows:
                row.cells[i].width = Inches(scaled)
    return t


def code_block(doc, code, max_lines=52):
    lines = code.rstrip('\n').split('\n')
    if len(lines) > max_lines:
        lines = lines[:max_lines] + ['...']
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F1F5F9')
    pPr.append(shd)
    run = p.add_run()
    for i, line in enumerate(lines):
        run.add_text(line)
        if i != len(lines) - 1:
            run.add_break()
    set_font(run, 'Consolas', 8, False, RGBColor(0x1E, 0x29, 0x3B))
    return p


def image(doc, path, width=5.55, cap=''):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    if cap:
        caption(doc, cap)


def image_pair(doc, path1, cap1, path2, cap2):
    t = doc.add_table(rows=2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for row in t.rows:
        for cell in row.cells:
            cell.width = Inches(2.75)
            tcPr = cell._tc.get_or_add_tcPr()
            tcMar = OxmlElement('w:tcMar')
            for side in ('top', 'left', 'bottom', 'right'):
                el = OxmlElement(f'w:{side}')
                el.set(qn('w:w'), '30')
                el.set(qn('w:type'), 'dxa')
                tcMar.append(el)
            tcPr.append(tcMar)
    for col, (path, cap) in enumerate([(path1, cap1), (path2, cap2)]):
        p = t.rows[0].cells[col].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(2.6))
        p = t.rows[1].cells[col].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(p.add_run(cap), BODY, 8.5, False, MUTED)


def read_range(rel, start, end):
    lines = (ROOT / rel).read_text(encoding='utf-8').splitlines()
    return '\n'.join(lines[start - 1:end])


def screenshot(name):
    return ROOT / 'docs' / 'screenshots' / name


def info_table(doc, member):
    rows = [
        ('作品名称', '空间造物局 Space Studio'),
        ('指定主题', '主题二 空间造物局——交互式空间布置与方案编辑 App'),
        ('姓名（学号）', f"{member['name']}（{member['sid']}）"),
        ('GitHub账号', member['github']),
        ('GitHub仓库链接', member['repo']),
        ('小组成员', '周红杰（20230313131）、韩瑾（20230313137）'),
        ('开发环境', 'DevEco Studio 3.1.0.501，HarmonyOS/OpenHarmony API 9（ets 3.2.12.5）'),
    ]
    table(doc, ['项目要素', '填写内容'], rows, [1.25, 4.4], 9.5)


def summary_references(doc, member):
    h2(doc, '6.3 个人总结')
    if member['key'] == 'zhou':
        body_para(doc, '这次项目让我真正把“画布”当成一个需要设计状态、坐标和反馈的系统，而不是一张会动的图片。最初我以为 Canvas 只要把物件画出来、监听拖动即可，实际做下来，难点在于坐标体系、命中测试和撤销边界：画布用 vp 布局，业务数据用 cm，旋转之后的包围盒又和屏幕坐标不一致；如果不在领域层把这些问题拆开，界面代码会迅速失控。最终我把几何、布局引擎和历史栈做成不依赖 ArkUI 的纯函数/类，编辑器只负责把事件转成调用、把结果画出来，这让我在没有真机的情况下也能用 Node 复现大部分规则。')
        body_para(doc, '我重点使用了 ArkUI 的 Canvas、PanGesture、@State/@Prop 和 @Builder。Canvas 的用途是即时绘制空间、物件和选中框，适合这种对象数量不大但需要频繁重绘的场景；局限是它没有场景图，任何状态变化都要手动调用 draw()，而且旋转、命中测试、层级排序都要自己实现。PanGesture 的 offsetX/offsetY 单位是 vp，和业务 cm 之间需要一次除法；手势和点击同时存在时，还要区分“点选”和“拖动”。这些结论不是从概念上推出来的，而是通过 DevEco Previewer 实际跑、看日志、改代码验证的。')
        body_para(doc, '我遇到的最典型问题是 ArkUI 结构体成员命名冲突：我最初把画布缩放比命名为 `scale`，编译器只报 “ArkTs Compiler Error”，没有具体行号；逐段删代码后才发现 `scale` 与 ArkUI 通用属性方法同名，改名为 `canvasScale` 后立即通过。另一个问题是拖动开始时用 onTouch 的坐标做命中测试，和 Canvas 实际绘制原点存在偏移，导致点不中物件；后来改用 PanGesture 的 fingerList localX/localY，并补上 onClick 的本地坐标，选中和拖动才稳定。这两个问题让我意识到，ArkTS 的“声明式”并不等于不用理解底层坐标和生命周期。')
        body_para(doc, '在技术资料核查上，我主要对照了三类来源：OpenHarmony Gitee 文档中的 Canvas 组件与手势事件说明，确认 API 9 的 CanvasRenderingContext2D、PanGesture 参数和单位；华为开发者联盟的 ArkTS 状态管理指南，确认 @State/@Prop/@Builder 的适用边界；以及 DevEco Studio 3.1.0.501 的产品信息，确认课程环境对应的 API 9，而不是直接把 API 12 的写法搬过来。三份资料对“Canvas 是命令式绘制、状态变化需主动重绘”的判断是一致的，这也解释了为什么我在 EditorView 里保留显式的 draw() 调用。')
        body_para(doc, '下一步我想具体学习三个问题：第一，如何用分离轴定理（SAT）替代旋转包围盒 AABB，减少斜放家具的误判；第二，Canvas 在物件数量增加后的重绘性能，是否需要分层 Canvas 或离屏缓存；第三，API 12 之后 ArkUI 的状态管理（@ObservedV2/@Trace）和 Navigation 能否替代当前的单页壳。资料路径上，我会继续以 OpenHarmony Gitee 文档的 API 9/12 分支为主，配合华为开发者联盟的指南和 DevEco 自带示例，先在 Previewer 做小实验，再用真机回归；每学一个点，都会补一条对应的自动化测试，避免“看懂了但没跑通”。')
        body_para(doc, '如果重做一次，我会更早把“坐标换算”和“命中测试”写成可测试的纯函数，而不是先堆界面；也会在第一次提交前就建立 Canvas 坐标的基准截图，减少靠肉眼估坐标的时间。这次项目让我对 ArkUI 的能力边界有了更具体的认识：它适合快速搭建交互界面，但复杂编辑器的核心仍然是数据结构和几何算法。')
    else:
        body_para(doc, '我在项目中主要负责方案数据、业务规则和持久化。刚开始我把重点放在“页面能不能显示”，后来发现真正决定作品是否成立的是数据：方案名称是否合法、复制后 id 是否独立、进程结束后还能不能回来、损坏的 JSON 会不会把应用打崩。把这些规则收敛到 PlanService/PlanValidator/PlanModel 之后，首页、方案库和编辑器才能共享同一份可靠的方案数组。')
        body_para(doc, '我重点使用了 Preferences、JSON 序列化、async/await 和 ArkUI 的 @State/@Prop。Preferences 的用途是保存小体量的键值数据，适合本项目 20 份以内的方案 JSON；它的局限也很明显：没有关系查询、没有事务、容量和并发能力有限，数据量再大就应该迁移到 RDB。API 9 的 Preferences 需要 `getPreferences`、`put`、`flush` 三步，`flush` 不等待就可能丢数据，所以我在每次自动保存后都显式 flush，并在失败时保留内存副本。')
        body_para(doc, '最典型的一次问题是“编辑后重启数据回到旧版本”。早期版本只在用户点“保存”时写 Preferences，拖动结束并没有持久化；Previewer 重启后看到的是上一次保存的结果。我把 `onCommit` 接到 `PlanService.persist`，在拖动结束、添加、删除、旋转、缩放、层级调整后都写入，并在 `PreferencesPlanStore.save` 中 `put` 后立即 `flush`；随后用“添加椅子 → 结束 Previewer → 重新启动 → 方案库显示 7 件物件”的流程验证，才真正解决。另一个问题是损坏 JSON：`JSON.parse` 直接抛异常会让首页白屏，我改成 try/catch 返回 `LoadResult(false, ...)`，UI 回退到示例方案，保证不崩溃。')
        body_para(doc, '资料核查上，我对照了 OpenHarmony Gitee 的 Preferences API 文档、华为开发者联盟的 ArkTS 状态管理指南，以及 DevEco Studio 3.1.0.501 的 SDK 信息。Preferences 文档明确了键值类型、flush 的时机和容量限制；状态管理指南帮助我区分 @State 与 @Prop 的更新边界；SDK 信息让我确认课程环境是 API 9，避免使用 API 12 才有的关系型数据库新接口。三份资料共同支持了一个判断：本项目用 Preferences 足够，但必须把“保存失败/数据损坏”当成正常分支处理。')
        body_para(doc, '下一步我计划具体学习 RDB 的关系表设计、事务和迁移：把 plans、objects 拆成两张表，用外键和事务保证保存的原子性；同时学习 Preferences 的版本迁移，给 `plans_json` 加 schemaVersion，避免以后字段变化导致旧数据读不出来。资料路径上，我会先读 OpenHarmony Gitee 的 RDB 文档和关系型数据库示例，再在 DevEco 中写一个最小迁移实验，用单元测试验证“旧版本 JSON → 新版本对象”的兼容性。另一个想补的点是数据导出/导入，让方案可以离开设备。')
        body_para(doc, '这次项目让我意识到，持久化不是“最后加一个 put”，而是业务规则的一部分：什么时候保存、保存失败怎么办、重启后如何恢复、旧数据如何兼容，都要在需求说明书里写清楚。后续我会把测试前置，先写边界用例再写 UI，减少靠手动点页面发现问题的时间。')


def report_header(doc, member):
    h1(doc, '1 项目概述', first=True)
    h2(doc, '1.1 基本信息')
    caption(doc, '表1.1 项目基本信息', WD_ALIGN_PARAGRAPH.LEFT)
    info_table(doc, member)
    h2(doc, '1.2 项目简介')
    if member['key'] == 'zhou':
        body_para(doc, '空间造物局是一款面向宿舍、社团展位等小型空间的二维布置 App。用户从两套底图开始，把床、桌、柜、椅、展架、绿植等物件摆进画布，通过拖动、旋转、缩放和层级调整完成布局；应用实时检查越界与明显重叠，并把每次修改写入本地。作品的核心不是“看一张效果图”，而是“反复试错、随时回来继续改”。')
        body_para(doc, '我在项目中负责画布编辑器与几何引擎：Canvas 绘制、点击命中、拖动、旋转/缩放、边界夹取、AABB 冲突检测、撤销/重做，以及选中面板和冲突反馈。对应源码主要集中在 EditorView.ets 以及 Geometry、LayoutEngine、HistoryStack 三个模型文件。')
        body_para(doc, '选择这个主题，是因为空间布置天然包含持续操作和状态变化：一次拖动会同时改变物件坐标、边界状态、冲突数量、撤销栈和本地草稿；这些变化必须互相一致，不能只做页面跳转。把这条链路跑通，比堆很多静态页面更能体现 ArkTS/ArkUI 的综合运用。')
    else:
        body_para(doc, '空间造物局是一款面向宿舍、社团展位等小型空间的二维布置 App。用户从两套底图开始，把物件摆进画布，通过拖动、旋转、缩放和层级调整完成布局；应用实时检查越界与明显重叠，并把每次修改写入本地。作品强调“方案”而不是单张图片：可以命名保存至少 3 份方案，在列表中预览、重新打开、复制和继续编辑。')
        body_para(doc, '我在项目中负责方案数据与业务流程：空间/物件目录、SpacePlan/SpaceObject 模型、名称校验、方案创建/重命名/复制/删除、自动保存、Preferences 持久化，以及首页、方案库和单页壳的集成。对应源码主要集中在 `Index.ets`、`PlanService.ets`、`PlanRepository.ets`、`HomeView.ets`、`PlansView.ets`。')
        body_para(doc, '选择这个主题，是因为它能把“业务规则”落到真实数据上：名称不是随便写、方案不是只存在内存、复制不是共享同一个 id、重启不是回到初始状态。把这些规则做扎实，才能支撑编辑器持续操作，也才能让测试真正覆盖正常、边界和异常。')
    h2(doc, '1.3 需求完成情况')
    body_para(doc, '对照《软件需求说明书》的 FR-01—FR-16，本期功能全部完成；下表按用户可见能力汇总，并标出本人负责的部分。')
    rows = [
        ('F1 两套底图', '宿舍 800×600cm、展位 700×700cm，新建时选择', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F2 八类物件', '床/桌/柜/椅/沙发/展台/绿植/落地灯', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F3 画布渲染', '墙体、网格、物件、选中框、冲突描边', '已完成', '周红杰'),
        ('F4 添加物件', '点击物件库，中心附近添加并选中', '已完成', '周红杰' if member['key'] == 'zhou' else '共同'),
        ('F5 选中与拖动', '命中测试 + PanGesture，cm 坐标换算', '已完成', '周红杰'),
        ('F6 旋转/缩放', '±15°、±10%，边界夹取', '已完成', '周红杰'),
        ('F7 删除/层级', '删除、上移/下移一层', '已完成', '周红杰'),
        ('F8 边界反馈', '夹回空间 + Toast 提示', '已完成', '周红杰'),
        ('F9 重叠反馈', '面积比 >2% 红色描边 + 数量徽标', '已完成', '周红杰'),
        ('F10 撤销/重做', '30 步快照，空栈提示', '已完成', '周红杰'),
        ('F11 方案库', '缩略图、筛选、打开、复制、删除', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F12 命名新建', '2—20 字符、非法名称拒绝、重名加序号', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F13 自动保存', '编辑结束回写并 flush，重启恢复', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F14 数量上限', '最多 20 份，超出拒绝', '已完成', '韩瑾' if member['key'] == 'han' else '共同'),
        ('F15 提示与动画', 'Toast、弹窗、按钮过渡', '已完成', '共同'),
    ]
    table(doc, ['需求', '实现方式', '状态', '本人相关'], rows, [1.0, 3.3, 0.65, 0.85], 9)
    body_para(doc, '运行证据：DevEco Previewer 实际渲染的首页、方案库、编辑器、选中/冲突、保存弹窗和重启恢复截图见第 6 章；核心逻辑测试 20 条全部通过，完整日志在 `docs/test-output.txt`，设备侧 Hypium 用例在 `entry/src/ohosTest/ets/test/`。')


def architecture(doc, member):
    h1(doc, '2 系统架构')
    h2(doc, '2.1 整体架构')
    body_para(doc, '应用采用“单页壳 + 视图组件 + 领域服务 + 数据存储”的分层结构。Index 负责视图切换和全局方案状态；HomeView/PlansView/EditorView 负责页面；PlanService/PlanValidator/LayoutEngine/HistoryStack 负责业务规则；PlanModel/PlanRepository 负责数据与持久化。单页壳的选择是为了让编辑器、方案列表和保存流程共享同一份内存数据，避免路由参数与异步持久化之间的竞态。')
    body_para(doc, '下图用橙色标出我负责的模块，青绿色标出队友负责的模块；箭头表示调用/数据方向。一次拖动的数据流是：onTouch 命中 → PanGesture 位移 → moveObject 夹取 → findConflicts 检测 → draw() 重绘 → onCommit 回写 → Preferences.flush。')
    image(doc, ROOT / 'docs' / 'architecture.png', 5.6, '图2.1 系统架构图')
    body_para(doc, '从图中可以看到，编辑器并不直接读写 Preferences：它只把 `objects` 和 `name` 通过 `onCommit` 交给壳层，由壳层调用 `PlanService.persist`。这样几何/历史栈可以脱离 UI 测试，方案服务也可以在没有 Canvas 的情况下测试。')
    h2(doc, '2.2 模块划分')
    caption(doc, '表2.1 系统模块及接口关系', WD_ALIGN_PARAGRAPH.LEFT)
    rows = [
        ('Index 单页壳', '视图切换、加载方案、创建/删除/复制回调、全局提示', '用户操作、PlanService 结果 → 当前视图、方案数组', '韩瑾'),
        ('EditorView', 'Canvas 绘制、选中、拖动、旋转/缩放、撤销重做、保存弹窗', 'SpacePlan、手势 → 物件数组、onCommit', '周红杰'),
        ('LayoutEngine', '命中测试、边界夹取、AABB 冲突、层级调整', 'objects、id、目标坐标 → MoveFeedback', '周红杰'),
        ('HistoryStack', '快照栈、撤销/重做、容量限制', 'JSON 快照 → 上一/下一快照', '周红杰'),
        ('PlanService', '创建/重命名/复制/删除/草稿保存/上限', 'plans、名称、模板 → PlanActionResult', '韩瑾'),
        ('PlanModel/Validator', '名称规则、序列化/反序列化、示例数据', '字符串/对象 → ValidationResult/LoadResult', '韩瑾'),
        ('PreferencesPlanStore', 'Preferences 读写、失败兜底', 'JSON 字符串 → 成功/失败', '韩瑾'),
        ('HomeView/PlansView', '首页、方案库、筛选、卡片操作', 'plans → 打开/新建/复制/删除回调', '韩瑾'),
    ]
    table(doc, ['模块', '主要职责', '输入 → 输出', '负责人'], rows, [1.15, 2.45, 2.05, 0.65], 8.8)
    h2(doc, '2.3 本人职责')
    if member['key'] == 'zhou':
        body_para(doc, '我负责编辑器的“可操作”和“可回溯”：')
        body_para(doc, '（1）Canvas 绘制与坐标体系：把业务 cm 坐标换算成 vp，绘制墙体、50/100cm 网格、物件、选中框、冲突描边和空状态提示；在 `onReady` 后显式 draw()，并在每次状态变化后重绘。', indent=False)
        body_para(doc, '（2）几何与交互：`getObjectBounds` 处理旋转后的四角包围盒，`pointInObject` 做逆旋转命中，`findConflicts` 用 AABB 相交面积比判断冲突，`clampObject` 把越界物件夹回空间。', indent=False)
        body_para(doc, '（3）历史栈：每次修改前把 `objects` 序列化为 JSON 快照，`undo/redo` 恢复快照并清空重做栈；拖动只在开始时入栈一次，避免每帧都产生历史。', indent=False)
        body_para(doc, '（4）交互层：PanGesture 处理拖动，onClick/onTouch 处理选中，选中面板提供旋转、缩放、层级和删除；冲突/贴边通过徽标和 Toast 反馈。', indent=False)
        body_para(doc, '关键设计决定：几何与历史栈不依赖 ArkUI，界面只做事件转换和绘制；快照用 JSON 字符串而不是对象引用，避免后续修改污染历史；冲突阈值留 2% 容差，边缘接触不报警。')
    else:
        body_para(doc, '我负责“方案能存在、能找回、能继续编辑”：')
        body_para(doc, '（1）数据模型与目录：定义 `SpaceObject`/`SpacePlan`/`SpaceTemplate`/`ObjectType`，统一 cm 坐标；两套底图和八类物件的默认尺寸、颜色、分类集中管理。', indent=False)
        body_para(doc, '（2）业务规则：`PlanValidator` 负责 2—20 字符、空白、控制字符和重名序号；`PlanService` 负责创建、重命名、复制、删除、草稿保存和 20 份上限，统一返回 `PlanActionResult`。', indent=False)
        body_para(doc, '（3）持久化：`PreferencesPlanStore` 封装 `getPreferences/put/flush`，失败时保留内存副本；`PlanModel.deserializePlans` 捕获损坏 JSON，返回 `LoadResult` 而不是抛异常。', indent=False)
        body_para(doc, '（4）页面与集成：首页、方案库、缩略图卡片、新建/保存弹窗和单页壳；`Index` 负责把编辑器的 `onCommit` 合并进方案数组并持久化。', indent=False)
        body_para(doc, '关键设计决定：业务规则不写在页面里，所有方案变更走 PlanService；持久化失败不阻断编辑，但会通过 Toast 明确告知；首次启动生成 3 份示例方案，保证空数据也能看到完整流程。')


def module_design(doc, member):
    h1(doc, '3 模块设计')
    h2(doc, '3.1 功能设计')
    if member['key'] == 'zhou':
        body_para(doc, '我负责的核心业务是“在画布上编辑一个物件”。用户点选物件后，编辑器需要把屏幕坐标转换为业务坐标，判断点到哪个物件，再根据拖动位移更新位置；每次更新都要做边界夹取和冲突检测，并把结果同步到 Canvas、Inspector 和历史栈。')
        body_para(doc, '关键分支：命中为空 → 取消选中；拖动越界 → 夹回最近边界并置 `boundaryFlash`；重叠面积比 >2% → 红色描边并更新 `conflictCount`；拖动结束且确实移动 → `onCommit` 自动保存。撤销/重做时从快照恢复，清空选中，重新计算冲突。')
    else:
        body_para(doc, '我负责的核心业务是“方案的生命周期”。应用启动时先读 Preferences：有数据就反序列化，没有就生成 3 份示例方案并写入；用户新建时校验名称、检查 20 份上限、生成唯一名称和 id，再持久化；复制时克隆物件、生成新 id；删除时过滤数组并写回。')
        body_para(doc, '关键分支：名称为空/1 字符/>20 字符/控制字符 → 拒绝并返回具体提示；重名 → 追加 (2)/(3)；达到 20 份 → 拒绝创建；源方案不存在 → 返回业务错误；JSON 损坏 → 返回空列表并回退示例数据；Preferences 不可用 → 内存副本继续工作。')
    image(doc, ROOT / 'docs' / 'flow.png', 5.6, '图3.1 模块业务流程图')
    h2(doc, '3.2 数据设计')
    caption(doc, '表3.1 主要数据模型', WD_ALIGN_PARAGRAPH.LEFT)
    if member['key'] == 'zhou':
        rows = [
            ('SpaceObject', 'id:string; typeId:string; x/y:number(cm); width/height:number(cm); rotation:number; z:number', '画布中的可编辑物件', '随方案 JSON 序列化'),
            ('Bounds', 'left/top/right/bottom:number', '旋转后包围盒', '运行时计算'),
            ('ConflictPair', 'firstId/secondId:string; ratio:number', '一对冲突物件及重叠百分比', '运行时计算'),
            ('MoveFeedback', 'objects:SpaceObject[]; boundaryHit:boolean; conflictCount:number', '一次移动/旋转/缩放的反馈', '运行时返回'),
            ('HistoryStack', 'undoStack/redoStack:string[]; limit:number', '快照栈，保存 JSON 字符串', '内存'),
        ]
    else:
        rows = [
            ('SpacePlan', 'id/name/templateId:string; spaceWidth/Height:number; objects:SpaceObject[]; createdAt/updatedAt:number', '一份完整空间方案', 'Preferences plans_json'),
            ('SpaceObject', 'id/typeId/label:string; x/y/width/height/rotation/z:number; color:string', '方案中的物件', '随方案序列化'),
            ('ValidationResult', 'ok:boolean; message:string', '名称/物件校验结果', '不持久化'),
            ('PlanActionResult', 'ok/message:string; plan:SpacePlan|null; plans:SpacePlan[]', '方案业务统一返回', '不持久化'),
            ('LoadResult', 'ok/message:string; plans:SpacePlan[]', '反序列化结果', '不持久化'),
        ]
    table(doc, ['类/数据对象', '关键字段与类型', '业务含义', '存储与读取方式'], rows, [1.0, 2.6, 1.3, 1.3], 8.3)
    if member['key'] == 'zhou':
        body_para(doc, '状态变化：选中 `selectedId` → 拖动更新 `objects` → `conflictCount`/`boundaryFlash` 更新 → `dirty=true` → `onPanEnd` 调用 `onCommit` → 持久化后 `dirty=false`。撤销时从 `HistoryStack` 取快照，恢复 `objects` 并清空选中。')
    else:
        body_para(doc, '状态变化：`bootstrap` 读取 → `plans` 注入 Index → 新建/复制/删除后更新数组 → `persist` 写入 Preferences → 重启后再次 `bootstrap`。方案对象通过 `clone()` 复制，避免编辑器修改内存中的共享引用。')
    h2(doc, '3.3 接口设计')
    caption(doc, '表3.2 模块接口', WD_ALIGN_PARAGRAPH.LEFT)
    if member['key'] == 'zhou':
        rows = [
            ('getObjectBounds(obj)', 'SpaceObject', 'Bounds', 'rotation=0 时直接返回，非 0 时旋转四角后取 min/max'),
            ('pointInObject(obj,x,y)', 'SpaceObject, number, number', 'boolean', '先把点逆旋转到物件本地坐标，再判断是否在矩形内'),
            ('findConflicts(objects)', 'SpaceObject[]', 'ConflictPair[]', '面积比 ≤2% 或仅边缘接触返回空；O(n²)'),
            ('clampObject(obj,w,h)', 'SpaceObject, number, number', 'boolean', '按包围盒夹回 [0,w]×[0,h]，返回是否发生夹取'),
            ('moveObject(objects,id,x,y,w,h)', '数组、id、目标坐标、空间尺寸', 'MoveFeedback', 'id 不存在时返回原数组；越界置 boundaryHit=true'),
            ('HistoryStack.undo/redo(current)', '当前 JSON 快照', 'string|null', '空栈返回 null；push 后清空 redo'),
            ('EditorView.onCommit(name,objects,announce)', '名称、物件数组、提示文本', 'void', '由 Index 合并并调用 PlanService.persist'),
        ]
    else:
        rows = [
            ('validatePlanName(name)', 'string', 'ValidationResult', '空、1 字符、>20、控制字符拒绝；返回具体 message'),
            ('uniquePlanName(name,names)', 'string, string[]', 'string', '重名追加 (2)/(3)，最长仍为 20 字符'),
            ('PlanService.bootstrap(now)', 'number', 'PlanActionResult', '空/损坏数据时生成 3 份示例并尝试保存'),
            ('PlanService.create(plans,name,templateId,now)', '数组、名称、模板、时间', 'PlanActionResult', '达到 20 份或名称非法时 ok=false'),
            ('PlanService.duplicate(plans,id,now)', '数组、id、时间', 'PlanActionResult', '源不存在/达到上限失败；新 id + 副本名'),
            ('PlanService.saveDraft(plans,id,objects,now)', '数组、id、物件、时间', 'PlanActionResult', 'id 不存在失败；更新时间更新'),
            ('PlanModel.deserializePlans(raw)', 'string', 'LoadResult', '损坏 JSON 捕获异常，返回 ok=false 空列表'),
            ('PreferencesPlanStore.load/save', '无 / string', 'Promise<string>/Promise<boolean>', '失败返回内存副本/false，不抛到 UI'),
        ]
    table(doc, ['接口/方法', '输入参数', '返回值', '异常/边界处理'], rows, [1.65, 1.75, 1.15, 1.7], 8.2)


def code_section(doc, member):
    h1(doc, '4 代码实现与贡献')
    h2(doc, '4.1 核心代码')
    if member['key'] == 'zhou':
        body_para(doc, '下面四段代码分别解决“旋转包围盒/命中”“冲突与边界”“撤销重做”“手势到画布更新”四个问题。代码均来自本仓库实际实现，文件路径和行号已标注。')
        body_para(doc, '（1）旋转后的包围盒与命中测试：先把物件四角绕中心旋转，再取 min/max 得到 AABB；命中时把点击点逆旋转回本地坐标，避免直接拿屏幕坐标和未旋转矩形比较。', indent=False)
        caption(doc, '文件：entry/src/main/ets/model/Geometry.ets（第 31—86 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/model/Geometry.ets', 31, 86))
        body_para(doc, '这段实现的关键是“正旋转求包围盒、逆旋转做命中”的对称性。`rotatePoint` 被两个方向复用，减少了两套公式不一致的风险。')
        body_para(doc, '（2）冲突检测与边界夹取：冲突不是简单 `rect1.intersect(rect2)`，而是用相交面积占较小物件面积的比例判断；2% 容差可以忽略边缘接触和浮点误差。夹取按包围盒的 left/top/right/bottom 计算 dx/dy，一次修正回空间内。', indent=False)
        caption(doc, '文件：entry/src/main/ets/model/LayoutEngine.ets（第 16—84 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/model/LayoutEngine.ets', 16, 84))
        body_para(doc, '（3）快照式撤销/重做：保存 JSON 字符串而不是对象引用，避免后续修改污染历史；`push` 最多保留 30 步并清空 redo，`undo/redo` 在空栈时返回 null。', indent=False)
        caption(doc, '文件：entry/src/main/ets/model/HistoryStack.ets（第 4—54 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/model/HistoryStack.ets', 4, 54))
        body_para(doc, '（4）手势到画布更新：PanGesture 的 offsetX/offsetY 是 vp，除以 `canvasScale` 换成 cm；每次更新调用 `moveObject`，把返回的 `objects/conflictCount/boundaryHit` 同步到状态并重绘；拖动结束才提交持久化，避免每帧写盘。', indent=False)
        caption(doc, '文件：entry/src/main/ets/view/EditorView.ets（第 292—327 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/view/EditorView.ets', 292, 327))
        body_para(doc, '这段代码体现了“领域函数 + UI 状态”的分工：EditorView 不自己算碰撞，只负责把事件参数换算后交给 LayoutEngine；LayoutEngine 返回完整反馈，UI 根据 `boundaryFlash/conflictCount` 决定 Toast 和描边。')
        body_para(doc, '（5）Git 提交记录', indent=False)
        caption(doc, '表4.1 本人Git提交记录', WD_ALIGN_PARAGRAPH.LEFT)
        rows = [
            ('6cab4e3', 'feat(editor): 实现几何包围盒、命中测试、边界夹取与撤销重做', 'model/Geometry.ets、LayoutEngine.ets、HistoryStack.ets'),
            ('1f9abd4', 'feat(editor): Canvas 画布、选中拖动、旋转缩放与冲突反馈', 'view/EditorView.ets、components/CanvasThumbnail.ets、Pill.ets'),
            ('b634433', 'test(editor): 增加几何/历史回归与 Hypium 设备侧用例', 'tools/run-core-tests.cjs、ohosTest Geometry/History.test.ets'),
        ]
        table(doc, ['Commit短哈希', '提交说明', '涉及文件/功能'], rows, [1.05, 2.9, 1.9], 8.8)
        body_para(doc, '个人贡献以 GitHub 实际代码变更及提交记录为准。上述提交均由本人账号完成，报告只列出与本人模块直接相关的 3 次代表性提交。', indent=False)
    else:
        body_para(doc, '下面四段代码分别解决“名称规则”“损坏 JSON 安全恢复”“方案创建/初始化”“Preferences 读写”四个问题。代码均来自本仓库实际实现，文件路径和行号已标注。')
        body_para(doc, '（1）名称校验：先 trim + 合并空白，再按 2—20 字符、控制字符逐条判断，返回统一 `ValidationResult`，让 UI 只负责展示 message。', indent=False)
        caption(doc, '文件：entry/src/main/ets/model/PlanValidator.ets（第 3—22 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/model/PlanValidator.ets', 3, 22))
        body_para(doc, '（2）安全反序列化：空字符串视为合法空列表；`JSON.parse` 包在 try/catch 中；对每个字段用 `stringOr/numberOr` 兜底，缺字段不会产生 undefined 坐标；损坏数据返回 `LoadResult(false)`，由 UI 回退示例方案。', indent=False)
        caption(doc, '文件：entry/src/main/ets/model/PlanModel.ets（第 78—127 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/model/PlanModel.ets', 78, 127))
        body_para(doc, '（3）方案初始化与创建：`bootstrap` 先 load 再 deserialize，只有空列表才生成示例；`create` 先检查上限、名称、重名，再生成 plan、插入数组、persist。返回值统一为 `PlanActionResult`，UI 不需要判断异常类型。', indent=False)
        caption(doc, '文件：entry/src/main/ets/service/PlanService.ets（第 27—63 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/service/PlanService.ets', 27, 63))
        body_para(doc, '（4）Preferences 读写：`load` 失败返回内存副本，`save` 先更新内存再 `put + flush`；`getPreference` 单独捕获获取失败，避免每次读写都重复初始化。这样 Previewer 没有 Preferences 时也能演示，真机上则正常落盘。', indent=False)
        caption(doc, '文件：entry/src/main/ets/service/PlanRepository.ets（第 30—62 行）', WD_ALIGN_PARAGRAPH.LEFT)
        code_block(doc, read_range('entry/src/main/ets/service/PlanRepository.ets', 30, 62))
        body_para(doc, '这段代码的关键是“失败也要有结果”：存储不可用不是崩溃，而是降级为内存模式；UI 通过返回的 boolean 决定是否提示“本地写入失败”。')
        body_para(doc, '（5）Git 提交记录', indent=False)
        caption(doc, '表4.1 本人Git提交记录', WD_ALIGN_PARAGRAPH.LEFT)
        rows = [
            ('d590319', 'chore: 初始化 SpaceStudio 工程与共享数据模型', '工程配置、Types/Catalog/Theme/PlanStore'),
            ('b476b65', 'feat(plan): 方案业务规则、名称校验与 Preferences 持久化', 'PlanModel/Validator/Service/Repository'),
            ('b8ca7de', 'feat(ui): 首页、方案库、命名新建与单页壳集成', 'HomeView/PlansView/PlanCard/Index'),
            ('e3cbe24', 'docs: 补充需求说明书、README、架构图、截图与测试记录', 'docs/*、README.md、Plan 测试'),
        ]
        table(doc, ['Commit短哈希', '提交说明', '涉及文件/功能'], rows, [1.05, 2.9, 1.9], 8.8)
        body_para(doc, '个人贡献以 GitHub 实际代码变更及提交记录为准。上述提交均由本人账号完成，报告只列出与本人模块直接相关的 4 次代表性提交。', indent=False)


def tech_section(doc, member):
    h2(doc, '4.2 技术应用')
    if member['key'] == 'zhou':
        body_para(doc, 'Canvas 与手势是本模块的技术核心。Canvas 适合“对象数量不大、需要频繁重绘”的二维编辑器：所有物件、网格、选中框用同一套坐标绘制，冲突描边和选中框可以在同一帧完成。它的局限是命令式：没有场景图，状态变化后必须显式 `draw()`，所以我在每次新增/移动/旋转/缩放/撤销后都调用重绘，并在 `onReady` 后补一次首帧。')
        body_para(doc, 'PanGesture 负责拖动，`GestureEvent.offsetX/offsetY` 的单位是 vp，业务坐标是 cm，因此需要除以 `canvasScale`；选中用 `onClick` 的本地坐标和 `onTouch` 的 finger 坐标，避免把屏幕坐标直接当画布坐标。`@State` 管理 objects/selectedId/conflictCount 等可变状态，`@Prop` 接收方案，`@Builder` 复用按钮/物件卡片，减少重复布局代码。')
        body_para(doc, '撤销/重做没有使用命令模式，而是 JSON 快照：实现简单、对物件字段变化不敏感，30 步上限对本项目足够。局限是快照有序列化开销，物件很多时应改成增量命令；当前 20 件以内没有明显卡顿。冲突检测用旋转后 AABB，优点是稳定、可测试，缺点是对斜放家具有保守误判，这也是后续要学习 SAT 的原因。')
    else:
        body_para(doc, 'Preferences + JSON 是本模块的技术核心。方案数据是典型的“小体量、整份读写”对象，Preferences 的键值模型足够：一个 `plans_json` 保存整个数组，读取时一次性反序列化。它的局限是没有关系查询、没有事务、容量有限，所以我把方案上限设为 20 份，并在需求文档中明确后续迁移 RDB。')
        body_para(doc, '异步链路使用 async/await：`bootstrap` 先 load 再判断，`create/duplicate/remove/saveDraft` 都在修改数组后 `persist`；`PreferencesPlanStore.save` 里 `put` 后立即 `flush`，避免进程被结束时丢数据。UI 侧用 `@State` 管理 plans/currentView/弹窗状态，`@Prop` 把方案传给卡片和视图，`promptAction.showToast` 做统一反馈。')
        body_para(doc, '单页壳是刻意选择：编辑器的 `onCommit` 需要把名称和 objects 合并回方案数组，如果使用多路由，返回时容易出现“列表还是旧数据”的竞态。单页壳让 Index 持有唯一数据源，HomeView/PlansView/EditorView 只发回调，数据流单向、可追踪。局限是 Index 职责偏多，后续可以引入状态容器或 Navigation + 共享 ViewModel。')


def test_section(doc, member):
    h1(doc, '5 模块测试')
    h2(doc, '5.1 Mock测试设计')
    body_para(doc, '测试分两层：Node 侧直接加载 App 的 ArkTS 领域源码（用 TypeScript transpileModule 转 CommonJS），验证几何、冲突、历史、校验、序列化和方案服务；Hypium 用例放在 `entry/src/ohosTest`，用于设备侧集成。Node 侧不依赖 UI 和 Preferences，用 `MemoryPlanStore` 替代真实存储，因此可以在没有真机时重复执行。')
    body_para(doc, '选例原则：正常路径验证“输入合法 → 结果符合业务”；边界验证 0/2/20/21、边缘接触、空栈、20 份上限；异常验证空名、单字符、损坏 JSON、删除不存在方案。每条用例都断言具体值，而不是只看“没报错”。')
    if member['key'] == 'zhou':
        rows = [
            ('正常', 'T01 旋转 90° 包围盒', 'obj(100,100,100,40,90)', '宽 40、高 100', 'PASS'),
            ('正常', 'T02 旋转矩形命中', '点 (150,150)/(150,180)', '内 true，外 false', 'PASS'),
            ('正常', 'T03 明显重叠', '两个 100×100，偏移 (50,50)', '1 处冲突，ratio=25', 'PASS'),
            ('边界', 'T04 仅边缘接触', '两个 100×100，偏移 (100,0)', '0 处冲突', 'PASS'),
            ('边界', 'T05 物件越界', 'x=-20,y=-30，空间 800×600', '夹回 (0,0)，boundaryHit=true', 'PASS'),
            ('正常', 'T06 层级命中', '两个重叠物件 z=1/z=5', '返回 z=5 的物件', 'PASS'),
            ('正常', 'T07 撤销/重做', 'push(A)，undo(B)，redo(A)', 'A → B 快照正确', 'PASS'),
            ('异常', 'T08 空历史栈', '空栈 undo/redo', '返回 null，不崩溃', 'PASS'),
        ]
    else:
        rows = [
            ('边界', 'T09 名称 2/20/21 字符', '2 字、20 字、21 字', '前两者通过，21 字拒绝', 'PASS'),
            ('异常', 'T10 空白/单字符', '“   ”、“ A ”', 'ok=false，提示具体原因', 'PASS'),
            ('正常', 'T11 重名序号', '已有“宿舍方案”', '返回“宿舍方案 (2)”', 'PASS'),
            ('正常', 'T12 序列化往返', '2 个物件，角度 15/90', '对象、角度、时间保留', 'PASS'),
            ('异常', 'T13 损坏 JSON', '“{not-a-json”', 'ok=false，空列表，不抛异常', 'PASS'),
            ('边界', 'T14 空数据', '空字符串', 'ok=true，空列表', 'PASS'),
            ('正常', 'T15 首次启动', 'MemoryPlanStore 为空', '3 份示例并写入', 'PASS'),
            ('正常', 'T16 命名新建 3 份', '方案甲/甲/丙', '总数 6，重名变“甲 (2)”', 'PASS'),
            ('边界', 'T17 20 份上限', '创建第 21 份', 'ok=false，数量仍 20', 'PASS'),
            ('异常', 'T19 删除不存在', 'id=missing-id', 'ok=false，数组不变', 'PASS'),
        ]
    caption(doc, '表5.1 模块测试记录', WD_ALIGN_PARAGRAPH.LEFT)
    table(doc, ['类别', '用例', 'Mock输入 / 前置条件', '预期结果', '实际结果'], rows, [0.55, 1.5, 1.7, 1.6, 0.55], 8.2)
    body_para(doc, '实际执行命令：`node tools/run-core-tests.cjs`；最近一次结果 `TOTAL 20 PASS 20 FAIL 0`。下图是实际控制台输出，完整文本见 `docs/test-output.txt`。')
    image(doc, ROOT / 'docs' / 'test-console.png', 5.6, '图5.1 核心逻辑测试实际执行结果')
    body_para(doc, '从结果看，正常、边界、异常三类均通过。测试过程中也发现过一次用例坐标写错（旋转命中点落在矩形外），修正的是测试输入而不是实现；这说明断言具体值比“只断言不抛异常”更能暴露问题。')
    h2(doc, '5.3 问题与修复')
    if member['key'] == 'zhou':
        body_para(doc, '问题现象：编辑器编译时只报 `ArkTs Compiler Error`，没有文件名和行号，替换整段 draw() 也没用。最初怀疑是 Canvas API 或 @Builder 语法，逐段删除后把范围缩到结构体成员声明。')
        body_para(doc, '定位过程：把 `private scale: number = 1` 单独放回最小组件后，编译立即失败；删除后恢复。对照 ArkUI 通用属性发现 `scale` 是组件内置的属性方法名，成员同名导致编译器内部冲突。把字段改名为 `canvasScale`，并同步替换 `this.scale` 的引用后，编译通过。')
        body_para(doc, '修复后我又遇到拖动点不中物件的问题：onTouch 的坐标和 Canvas 绘制原点存在偏差，导致 hitTest 使用错误 cm 坐标。改为在 `onPanStart` 使用 `event.fingerList[0].localX/localY`，并补上 `onClick` 的本地坐标，选中/拖动才稳定。这两个问题都说明：ArkTS 的声明式语法仍然要求理解组件属性、坐标和生命周期，不能只靠“看起来对”的代码。')
        body_para(doc, '回归：修复后重新构建 HAP，并在 Previewer 中完成“首页 → 方案库 → 编辑器 → 选中床 → 添加椅子 → 保存 → 重启恢复”的完整流程；几何/历史 8 条 Node 用例全部通过。')
    else:
        body_para(doc, '问题现象：在编辑器中添加物件后直接结束 Previewer，重新打开方案库，物件数仍是旧值。早期实现只在点击“保存”按钮时写 Preferences，拖动/添加结束没有持久化，用户以为自动保存了，实际没有。')
        body_para(doc, '定位过程：在 `onCommit`、`saveDraft`、`PreferencesPlanStore.save` 三处加 hilog，发现添加物件后 `onCommit` 没有触发持久化；再检查 `PreferencesPlanStore.save`，发现只调用了 `put`，没有 `flush`，进程被结束时写入不稳定。')
        body_para(doc, '修复：把 `onCommit` 接到 `PlanService.persist`，在添加、删除、旋转、缩放、拖动结束、层级调整后都调用；`save` 中 `put` 后立即 `await flush()`；失败时保留内存副本并返回 false。随后用“添加椅子 → 结束 Previewer → 重启 → 方案库显示 7 件物件”的流程验证，截图见 6.2。')
        body_para(doc, '回归：20 条 Node 用例全部通过，其中 T20 专门验证草稿保存后 `updatedAt` 和物件数；Previewer 重启后方案库显示 7 件物件，证明持久化链路有效。')


def run_section(doc, member):
    h1(doc, '6 运行与总结')
    h2(doc, '6.1 运行效果')
    if member['key'] == 'zhou':
        body_para(doc, '完整流程：首页点击“查看方案”进入方案库 → 打开“暖光宿舍 · 初稿” → 画布显示 5 件物件 → 点击床选中，出现四角控制点和底部 Inspector → 从物件库添加椅子，画布中心出现新物件并自动选中 → 再次添加椅子，两个椅子重叠，顶部出现“1 处重叠”，画布红色描边 → 点击保存，弹出命名弹窗 → 保存后返回，重启 Previewer，方案库显示 7 件物件。')
        image_pair(doc, screenshot('03-editor.jpg'), '（a）编辑器：画布、网格与物件库',
                   screenshot('04-selection-conflict.jpg'), '（b）选中床 + 两把椅子重叠反馈')
        body_para(doc, '从截图可以看到：选中物件有白色/深色双层描边和四角控制点；重叠物件有红色描边，顶部徽标从“布局正常”变成“1 处重叠”；Inspector 显示位置和角度，提供旋转/缩放/层级/删除。')
    else:
        body_para(doc, '完整流程：首页显示 3 份示例方案统计 → 方案库显示缩略图、名称、模板、物件数、更新时间 → 打开“暖光宿舍 · 初稿” → 编辑器添加椅子 → 点击保存，弹出命名弹窗 → 保存后结束 Previewer → 重新打开方案库，显示 7 件物件、更新时间变化。')
        image_pair(doc, screenshot('01-home.jpg'), '（a）首页：品牌、统计与最近方案',
                   screenshot('02-plan-list.jpg'), '（b）方案库：缩略图、筛选与卡片操作')
        image_pair(doc, screenshot('05-save-dialog.jpg'), '（c）命名保存弹窗',
                   screenshot('06-restored.jpg'), '（d）重启后恢复：7 件物件')
    h2(doc, '6.2 数据恢复与集成')
    if member['key'] == 'zhou':
        body_para(doc, '数据恢复的关键不是“存了”，而是“什么时候存、失败怎么办”。编辑器的 `onCommit` 把名称和 objects 交给 Index，Index 合并进 plans 后调用 PlanService.persist；PreferencesPlanStore 在 `put` 后立即 `flush`。重启时 `bootstrap` 读取 JSON，`deserializePlans` 重建 SpacePlan/SpaceObject，方案库和编辑器拿到的就是上次的物件数与坐标。')
        body_para(doc, '验证方式：在编辑器中添加两把椅子（总数从 5 到 7），保存后结束 Previewer 进程，重新启动并进入方案库。下图显示“7 件物件 · 12-14 01:23”，打开后两把椅子仍在画布中心，说明草稿和方案数组都恢复了。')
        image(doc, screenshot('06-restored.jpg'), 2.55, '图6.2 重启后方案库恢复为 7 件物件')
        body_para(doc, '集成方面，编辑器只依赖 `SpaceObject/SpacePlan` 和 `onCommit` 回调，不直接依赖 Preferences；因此韩瑾替换存储实现时，编辑器不需要改。反向也成立：方案服务不依赖 Canvas，测试可以用 MemoryPlanStore 独立跑。')
    else:
        body_para(doc, '数据恢复的关键是“整份 JSON + flush + 安全反序列化”。每次编辑结束，Index 用 `PlanService.persist` 把完整 plans 写入 `plans_json`；`save` 中 `put` 后立即 `flush`；重启时 `bootstrap` 先 load，再 `deserializePlans`，空/损坏数据回退示例方案。')
        body_para(doc, '验证方式：在“暖光宿舍 · 初稿”中添加两把椅子（5→7），保存后结束 Previewer，重新启动。截图 6.1（d）显示方案库第一张卡片为“7 件物件 · 12-14 01:23”，比之前的 5 件多 2 件，证明进程结束后数据仍在。打开方案后两把椅子仍在画布中心。')
        body_para(doc, '集成方面，Index 是唯一数据源：HomeView/PlansView 只读 plans 并回调，EditorView 通过 `onCommit` 回写；PlanService 不操作 UI，PreferencesPlanStore 不依赖页面。这样编辑器和方案库可以独立替换/测试，接口在需求说明书第 6 章固定。')
    summary_references(doc, member)
    body_para(doc, '参考资料（访问日期：2026-12-14）：', indent=False, bold=True)
    if member['key'] == 'zhou':
        refs = [
            'OpenHarmony Docs，《Canvas 组件》，https://gitee.com/openharmony/docs/blob/master/zh-cn/application-dev/reference/apis-arkui/arkui-ts/ts-components-canvas-canvas.md（API 9 分支）',
            'OpenHarmony Docs，《手势事件 / PanGesture》，https://gitee.com/openharmony/docs/blob/master/zh-cn/application-dev/reference/apis-arkui/arkui-ts/ts-gesture-settings.md（API 9）',
            '华为开发者联盟，《ArkTS 状态管理概述》，https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/arkts-state-management-overview',
            'DevEco Studio 产品信息 3.1.0.501（本机安装 product-info.json）与 HarmonyOS SDK API 9 的 oh-uni-package.json（version 3.2.12.5）',
        ]
    else:
        refs = [
            'OpenHarmony Docs，《Preferences 首选项》，https://gitee.com/openharmony/docs/blob/master/zh-cn/application-dev/reference/apis-arkdata/js-apis-data-preferences.md（API 9）',
            '华为开发者联盟，《应用数据持久化》，https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/app-data-persistence',
            '华为开发者联盟，《ArkTS 状态管理概述》，https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/arkts-state-management-overview',
            'DevEco Studio 产品信息 3.1.0.501 与 HarmonyOS SDK API 9 的 oh-uni-package.json（version 3.2.12.5）',
        ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Pt(18)
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(2)
        set_font(p.add_run(ref), BODY, 9, False, MUTED)


def build(member):
    doc = Document(str(TEMPLATE))
    fill_cover(doc, member)
    remove_old_body(doc)
    report_header(doc, member)
    architecture(doc, member)
    module_design(doc, member)
    code_section(doc, member)
    test_section(doc, member)
    run_section(doc, member)
    for p in doc.paragraphs:
        for run in p.runs:
            if '`' in run.text:
                run.text = run.text.replace('`', '')
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for run in p.runs:
                        if '`' in run.text:
                            run.text = run.text.replace('`', '')
    out_dir = OUT_DIR / member['dir'] / '个人报告'
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / member['filename']
    doc.save(str(out))
    print('saved', out)


ZHOU = {
    'key': 'zhou',
    'name': '周红杰',
    'sid': '20230313131',
    'github': 'zhou01hj',
    'repo': REPO,
    'dir': '周红杰-20230313131',
    'filename': '鸿蒙高级应用开发工程师认证-20230313131-周红杰-期末大作业报告.docx',
}

HAN = {
    'key': 'han',
    'name': '韩瑾',
    'sid': '20230313137',
    'github': 'hanjin0410',
    'repo': REPO_HAN,
    'dir': '韩瑾-20230313137',
    'filename': '鸿蒙高级应用开发工程师认证-20230313137-韩瑾-期末大作业报告.docx',
}

if __name__ == '__main__':
    build(ZHOU)
    build(HAN)
