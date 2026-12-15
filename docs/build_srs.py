"""Build the team software requirements specification (Word)."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_BREAK

ROOT = Path(r'E:\harmony_workspace\space_studio')
DOCS = ROOT / 'docs'
OUT = ROOT / '软件需求说明书-空间造物局.docx'

BODY_FONT = '宋体'
HEAD_FONT = '黑体'
INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x64, 0x74, 0x8B)
ORANGE = RGBColor(0xF9, 0x73, 0x16)


def set_run_font(run, name=BODY_FONT, size=10.5, bold=False, color=INK):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)


def body(doc, text='', size=10.5, bold=False, indent=True, color=INK, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, size, bold, color)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, HEAD_FONT, 16 if level == 1 else 13 if level == 2 else 11.5, True, INK)
    if level == 1:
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


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_run_font(run, BODY_FONT, 9, False, MUTED)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def table(doc, headers, rows, widths=None, font_size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)
    hdr = t.rows[0].cells
    trPr = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)
    for i, h in enumerate(headers):
        hdr[i].text = ''
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, HEAD_FONT, font_size, True, RGBColor(0xFF, 0xFF, 0xFF))
        shade(hdr[i], '0F172A')
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(val))
            set_run_font(run, BODY_FONT, font_size, False, INK)
    if widths:
        total = sum(widths)
        scaled = [w * 6.2 / total for w in widths]
        for i, w in enumerate(scaled):
            t.columns[i].width = Inches(w)
            for row in t.rows:
                row.cells[i].width = Inches(w)
    return t


def code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(12)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F1F5F9')
    pPr.append(shd)
    run = p.add_run(text)
    set_run_font(run, 'Consolas', 8.5, False, RGBColor(0x1E, 0x29, 0x3B))
    return p


def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    set_run_font(run, BODY_FONT, 9, False, MUTED)


def add_header(section):
    p = section.header.paragraphs[0]
    p.text = ''
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run('空间造物局 · 软件需求说明书')
    set_run_font(run, BODY_FONT, 9, False, MUTED)


def cover(doc):
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('软件需求说明书')
    set_run_font(run, HEAD_FONT, 30, True, INK)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('空间造物局 · 交互式空间布置与方案编辑 App')
    set_run_font(run, HEAD_FONT, 16, False, ORANGE)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('《鸿蒙高级应用开发工程师认证》期末大作业')
    set_run_font(run, BODY_FONT, 12, False, MUTED)
    for _ in range(4):
        doc.add_paragraph()
    rows = [
        ('课程名称', '鸿蒙高级应用开发工程师认证'),
        ('选题方向', '主题二 空间造物局'),
        ('项目名称', '空间造物局 Space Studio'),
        ('团队成员', '周红杰（20230313131）、韩瑾（20230313137）'),
        ('专业班级', '物联网工程（华为班）· 23物联1'),
        ('指导教师', '王旗'),
        ('开发环境', 'DevEco Studio 3.1.0.501 / HarmonyOS API 9'),
        ('文档版本', 'V1.0'),
        ('编写日期', '2026年12月'),
    ]
    t = doc.add_table(rows=0, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in rows:
        cells = t.add_row().cells
        cells[0].width = Inches(1.5)
        cells[1].width = Inches(4.3)
        p = cells[0].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        set_run_font(p.add_run(k), HEAD_FONT, 10.5, True, MUTED)
        p = cells[1].paragraphs[0]
        set_run_font(p.add_run(v), BODY_FONT, 10.5, False, INK)
        shade(cells[0], 'F8FAFC')
    doc.add_page_break()


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.different_first_page_header_footer = True
    add_page_number(section)
    add_header(section)
    section.first_page_header.paragraphs[0].text = ''
    section.first_page_footer.paragraphs[0].text = ''

    cover(doc)

    heading(doc, '文档修订记录', 1)
    table(doc, ['版本', '日期', '修订人', '修订说明'], [
        ('V0.1', '2026-12-08', '韩瑾', '建立需求框架、数据模型与模块边界'),
        ('V0.5', '2026-12-10', '周红杰', '补充画布编辑、碰撞检测、撤销重做需求'),
        ('V0.8', '2026-12-12', '韩瑾', '补充持久化、异常处理、测试与验收标准'),
        ('V1.0', '2026-12-14', '周红杰、韩瑾', '对照实现与测试结果完成终稿'),
    ], [0.8, 1.2, 1.2, 3.4])

    heading(doc, '1 引言', 1)
    heading(doc, '1.1 编写目的', 2)
    body(doc, '本文档面向课程指导教师、项目组成员和后续维护者，明确“空间造物局”App 的业务范围、功能需求、数据模型、模块接口、异常边界、测试与验收方式。文档同时作为两名成员分工与集成的依据：任何跨模块调用都以本文档第 6 章的接口表为准，实现完成后以第 8 章测试记录和第 9 章验收标准进行核对。')
    heading(doc, '1.2 项目范围', 2)
    body(doc, '本项目为单机 HarmonyOS 应用，不依赖服务器、不调用 AI 生成内容。核心业务是二维空间布置：用户在宿舍或社团展位底图上添加、移动、旋转、缩放、删除物件，应用提供边界与重叠反馈、撤销重做、方案命名保存、列表预览和进程重启恢复。')
    body(doc, '不在本期范围内：3D 建模、真实户型扫描、多人实时协作、云端同步、在线素材商店、家具真实尺寸库。上述内容在第 10 章作为后续演进方向说明。')
    heading(doc, '1.3 术语与缩写', 2)
    table(doc, ['术语', '说明'], [
        ('空间底图 / 模板', '定义空间尺寸、地面色、墙色和用途的模板，本期为宿舍改造与社团展位两套'),
        ('物件', '画布中的一个可编辑对象，含类型、位置、尺寸、旋转角、颜色、层级'),
        ('包围盒（AABB）', '物件旋转后四个角点的轴对齐矩形，用于碰撞与越界判断'),
        ('冲突', '两个物件的包围盒相交面积占较小物件面积的比例大于 2%'),
        ('快照', '一次编辑前的物件数组 JSON 字符串，用于撤销/重做'),
        ('Preferences', 'HarmonyOS 轻量级键值持久化能力，本期保存方案 JSON'),
        ('Hypium', 'HarmonyOS 单元测试框架，设备侧测试使用'),
    ], [1.5, 5.3])

    heading(doc, '1.4 项目仓库与账号', 2)
    table(doc, ['项目', '信息'], [
        ('GitHub 仓库', 'https://github.com/zhou01hj/space-studio-harmony'),
        ('周红杰 GitHub 账号', 'zhou01hj（学号 20230313131）'),
        ('韩瑾 GitHub 账号', 'hanjin0410（学号 20230313137）'),
        ('协作方式', '一个小组仓库、一个整合工程、一份需求说明书；两位成员分别提交本人负责模块的代码，并在个人报告中说明本人模块'),
        ('工程入口', 'entry/src/main/ets/pages/Index.ets；核心逻辑测试入口 tools/run-core-tests.cjs'),
    ], [1.8, 4.5])

    heading(doc, '2 项目概述', 1)
    heading(doc, '2.1 业务背景', 2)
    body(doc, '宿舍、社团展位等小型空间在改造前通常只能用纸笔或聊天工具比划，缺少“可反复试错、能保存、能恢复”的低成本工具。用户真正需要的不是一张静态效果图，而是一个可以不断调整的编辑过程：搬动家具时能立即看到位置变化，越界或明显重叠时能得到提示，离开后还能回来继续改。')
    body(doc, '空间造物局把这一过程抽象为“底图 → 物件 → 布局 → 冲突检查 → 命名保存 → 重新打开”的闭环，强调编辑状态的可追溯和方案数据的可恢复。')
    heading(doc, '2.2 目标用户', 2)
    table(doc, ['用户', '典型场景', '核心诉求'], [
        ('住校学生', '四人间/六人间宿舍改造，调整床、桌、柜、椅的位置', '快速试摆、不要越界、方案能保存'),
        ('社团负责人', '招新展位、作品陈列区的摊位布置', '多套方案对比、可复制、可继续编辑'),
        ('课程评审教师', '检查学生是否真正实现编辑、规则、持久化和测试', '流程可复现、源码可核验、证据完整'),
    ], [1.3, 3.1, 2.4])
    heading(doc, '2.3 建设目标', 2)
    body(doc, '（1）完成一个真实可运行的 ArkTS/ArkUI 应用，具备持续操作和状态变化，不是静态页面集合。')
    body(doc, '（2）把几何计算、冲突检测、撤销重做等业务规则做成可独立测试的领域函数，界面只负责输入和呈现。')
    body(doc, '（3）用 Preferences 保存方案与草稿，进程结束后重新打开仍能恢复，损坏数据不能导致应用崩溃。')
    body(doc, '（4）至少 6 条自动化测试覆盖正常、边界、异常，团队实际完成 20 条 Node 回归 + 12 条 Hypium 用例。')
    heading(doc, '2.4 运行环境', 2)
    table(doc, ['项目', '要求'], [
        ('开发工具', 'DevEco Studio 3.1.0.501 及以上'),
        ('SDK', 'HarmonyOS/OpenHarmony API 9（ets 3.2.12.5）'),
        ('模型', 'Stage 模型，ArkTS/ArkUI'),
        ('设备', 'Phone/Tablet，API 9 及以上；也可用 Previewer 预览'),
        ('存储', '应用沙箱 Preferences，无需额外权限'),
        ('构建', 'hvigor 2.4.2，JDK 17（DevEco 自带 JBR）'),
    ], [1.4, 5.4])

    heading(doc, '3 功能需求', 1)
    body(doc, '功能编号用于需求、实现、测试三者对照。优先级 P0 为必须完成，P1 为应完成，P2 为可选增强。')
    table(doc, ['编号', '功能', '需求描述', '优先级', '验收要点'], [
        ('FR-01', '两套底图', '提供宿舍改造（800×600cm）与社团展位（700×700cm）两套空间底图，新建时选择', 'P0', '底图尺寸、地面色、名称正确'),
        ('FR-02', '物件目录', '提供床、桌、柜、椅、沙发、展台、绿植、落地灯 8 类物件，含默认尺寸和颜色', 'P0', '至少 6 类可选，点击可添加'),
        ('FR-03', '画布渲染', 'Canvas 绘制墙体、网格、物件、选中框、冲突描边、空状态提示', 'P0', '操作后画面即时变化'),
        ('FR-04', '添加物件', '点击物件库卡片，在空间中心附近添加并自动选中，层级置顶', 'P0', '数量 +1，选中面板出现'),
        ('FR-05', '选中与拖动', '点击命中物件后选中；PanGesture 拖动，坐标由像素换算为 cm，松开保存', 'P0', '物件跟随手指，位置变化'),
        ('FR-06', '旋转', '选中后按 ±15° 旋转，旋转后仍在空间内', 'P0', '角度值变化，越界被夹回'),
        ('FR-07', '缩放', '选中后按 ±10% 缩放，最小 20cm、最大 300cm', 'P0', '尺寸变化，边界反馈'),
        ('FR-08', '删除与层级', '删除选中物件；支持上移/下移一层', 'P0', '数量、遮挡关系变化'),
        ('FR-09', '边界反馈', '拖动/旋转/缩放后按旋转包围盒夹回空间，并 Toast 提示“已贴边”', 'P0', '不出现物件完全跑出画布'),
        ('FR-10', '重叠反馈', '两物件相交面积比 >2% 判为冲突，红色描边，顶部显示冲突数量', 'P0', '重叠时出现红色描边和徽标'),
        ('FR-11', '撤销/重做', '30 步快照，按钮可用态随栈变化，空栈操作给提示', 'P0', '连续撤销/重做结果正确'),
        ('FR-12', '方案库', '方案列表含缩略图、名称、模板、物件数、更新时间；支持筛选、打开、复制、删除', 'P0', '至少 3 份方案可管理'),
        ('FR-13', '命名新建', '名称 2—20 字符，空名/超长/控制字符拒绝，重名自动追加序号', 'P0', '非法名称有提示，不写入'),
        ('FR-14', '自动保存', '编辑结束回写方案并持久化，重启后恢复', 'P0', '杀进程后重新打开数据仍在'),
        ('FR-15', '数量上限', '最多 20 份方案，超出时拒绝并提示', 'P1', '第 21 份创建失败'),
        ('FR-16', '提示与动画', '选中、弹窗、Toast、按钮过渡，反馈清晰', 'P1', '操作有可见反馈'),
    ], [0.7, 0.9, 2.7, 0.6, 1.9], 8.5)
    heading(doc, '3.1 用户主流程', 2)
    body(doc, '主流程：首页 → 新建空间（选择底图、输入名称）→ 编辑器 → 添加物件 → 选中/拖动/旋转/缩放 → 检查冲突 → 命名保存 → 返回方案库 → 结束进程 → 重新打开 → 方案库/编辑器恢复。')
    body(doc, '异常流程：名称非法 → 停留在弹窗并提示；方案达到 20 份 → 拒绝创建；Preferences 写入失败 → 保留内存数据并提示“本地写入失败”；本地 JSON 损坏 → 返回空列表并生成示例方案，不崩溃。')

    heading(doc, '4 非功能需求', 1)
    table(doc, ['编号', '类别', '需求', '度量 / 验收'], [
        ('NFR-01', '性能', 'Canvas 重绘和冲突检测在手机端流畅', '20 件物件时拖动无可感知卡顿；单次冲突检测 O(n²) 可接受'),
        ('NFR-02', '可靠性', '异常输入不崩溃', '损坏 JSON、空名称、越界坐标均被捕获或修正'),
        ('NFR-03', '数据', '进程重启可恢复', '保存后杀进程，重新打开方案与物件数一致'),
        ('NFR-04', '可用性', '操作反馈清晰', '选中、冲突、保存、删除均有视觉或 Toast 反馈'),
        ('NFR-05', '可维护性', '领域逻辑与 UI 分离', '几何/校验/服务可被 Node 测试直接加载'),
        ('NFR-06', '兼容性', 'API 9 起可用', 'DevEco Previewer 与 API 9 设备运行'),
        ('NFR-07', '代码规范', 'ArkTS 严格类型，无 any 滥用', '主工程编译通过，无 ArkTS 错误'),
        ('NFR-08', '可测试性', '至少 6 条自动化测试，每人至少 3 条', '实际 20 条 Node + 12 条 Hypium'),
    ], [0.8, 1.1, 2.8, 2.3], 8.8)

    heading(doc, '5 系统设计', 1)
    heading(doc, '5.1 总体架构', 2)
    body(doc, '应用采用“单页壳 + 视图组件 + 领域服务 + 数据存储”的分层结构。Index 负责视图切换和全局方案状态；HomeView/PlansView/EditorView 负责页面；PlanService/PlanValidator/LayoutEngine/HistoryStack 负责业务规则；PlanModel/PlanRepository 负责数据与持久化。选择单页壳而不是多路由，是为了让编辑器状态、方案列表和保存流程共享同一份内存数据，避免路由参数与异步持久化之间的竞态。')
    doc.add_picture(str(DOCS / 'architecture.png'), width=Inches(6.2))
    caption(doc, '图 5.1 系统架构图（橙色为周红杰负责，青绿色为韩瑾负责）')

    heading(doc, '5.2 模块划分', 2)
    table(doc, ['模块', '主要职责', '输入', '输出', '负责人'], [
        ('Index 单页壳', '视图切换、加载方案、创建/删除/复制回调、全局提示', '用户操作、PlanService 结果', '当前视图、方案数组', '韩瑾'),
        ('HomeView', '首页、最近方案、模板入口、统计', 'plans', '打开/新建/浏览回调', '韩瑾'),
        ('PlansView', '方案列表、筛选、空状态、卡片操作', 'plans、筛选条件', '打开/复制/删除/新建回调', '韩瑾'),
        ('PlanCard / CanvasThumbnail', '方案卡片与缩略图绘制', 'SpacePlan', '可点击卡片、缩略图', '韩瑾'),
        ('EditorView', 'Canvas 绘制、选中、拖动、旋转、缩放、层级、撤销重做、保存弹窗', 'SpacePlan、用户手势', '物件数组、onCommit', '周红杰'),
        ('LayoutEngine', '命中测试、边界夹取、AABB 冲突、层级调整', 'objects、id、目标坐标', 'MoveFeedback', '周红杰'),
        ('HistoryStack', '快照栈、撤销/重做、容量限制', 'JSON 快照', '上一/下一快照', '周红杰'),
        ('PlanService', '创建/重命名/复制/删除/草稿保存/上限', 'plans、名称、模板、时间', 'PlanActionResult', '韩瑾'),
        ('PlanValidator / PlanModel', '名称规则、序列化/反序列化、示例数据', '字符串/对象', 'ValidationResult/LoadResult', '韩瑾'),
        ('PreferencesPlanStore', 'Preferences 读写、失败兜底', 'JSON 字符串', '成功/失败', '韩瑾'),
    ], [1.3, 2.4, 1.3, 1.3, 0.8], 8.2)

    heading(doc, '5.3 数据模型', 2)
    table(doc, ['类 / 对象', '关键字段与类型', '业务含义', '存储方式'], [
        ('SpaceObject', 'id:string, typeId:string, label:string, x/y:number(cm), width/height:number(cm), rotation:number, color:string, z:number', '画布中的可编辑物件', '随方案 JSON 序列化'),
        ('SpacePlan', 'id, name, templateId, spaceWidth/Height, objects:SpaceObject[], createdAt/updatedAt:number, version:number', '一份完整空间方案', 'Preferences 的 plans_json'),
        ('SpaceTemplate', 'id, name, width, height, floorColor, wallColor, accent', '两套底图配置', '代码常量'),
        ('ObjectType', 'id, name, glyph, width, height, color, category', '八类物件目录', '代码常量'),
        ('ConflictPair', 'firstId, secondId, ratio:number', '一对冲突物件及重叠比例', '运行时计算'),
        ('PlanActionResult', 'ok, message, plan, plans', '方案业务统一返回', '不持久化'),
        ('LoadResult', 'ok, message, plans', '反序列化结果', '不持久化'),
    ], [1.3, 2.9, 1.7, 1.3], 8.2)
    body(doc, '坐标统一使用厘米（cm），Canvas 绘制时按 `canvasWidth / spaceWidth` 换算为 vp；旋转以物件中心为原点。这样几何模块可以脱离 UI 单独测试。')

    heading(doc, '5.4 关键接口', 2)
    table(doc, ['接口 / 方法', '输入参数', '返回值', '异常 / 边界处理'], [
        ('PlanService.bootstrap(now)', 'now:number', 'PlanActionResult', '读取失败/空数据时生成 3 份示例并尝试保存'),
        ('PlanService.create(plans,name,templateId,now)', '方案数组、名称、模板、时间', 'PlanActionResult', '名称非法、达到 20 份时 ok=false'),
        ('PlanService.rename(plans,id,name,now)', '方案数组、id、新名称、时间', 'PlanActionResult', '找不到 id 时 ok=false'),
        ('PlanService.remove(plans,id)', '方案数组、id', 'PlanActionResult', '不存在时 ok=false，不修改原数组'),
        ('PlanService.duplicate(plans,id,now)', '方案数组、id、时间', 'PlanActionResult', '源不存在/达到上限时失败'),
        ('PlanService.saveDraft(plans,id,objects,now)', '方案数组、id、物件、时间', 'PlanActionResult', 'id 不存在时失败'),
        ('PlanService.persist(plans)', '完整方案数组', 'Promise<boolean>', '存储失败返回 false，UI 提示'),
        ('PlanModel.deserializePlans(raw)', 'JSON 字符串', 'LoadResult', '损坏 JSON 捕获异常，返回空列表'),
        ('LayoutEngine.findConflicts(objects)', '物件数组', 'ConflictPair[]', '边缘接触不算冲突；O(n²)'),
        ('LayoutEngine.moveObject(objects,id,x,y,w,h)', '物件数组、id、目标坐标、空间尺寸', 'MoveFeedback', '越界夹回并置 boundaryHit=true'),
        ('LayoutEngine.rotateObject/scaleObject', '物件数组、id、角度/系数、空间尺寸', 'MoveFeedback', '缩放限制 20—300cm'),
        ('HistoryStack.undo(current)/redo(current)', '当前快照', 'string|null', '空栈返回 null'),
        ('PlanValidator.validatePlanName(name)', '名称', 'ValidationResult', '空、1 字符、>20 字符、控制字符均拒绝'),
        ('PlanStore.load()/save(value)', '无 / JSON 字符串', 'Promise<string>/Promise<boolean>', '测试用 MemoryPlanStore 替换'),
    ], [2.4, 1.9, 1.2, 2.1], 8.2)

    heading(doc, '5.5 状态与业务流程', 2)
    body(doc, '编辑器状态包括 objects、selectedId、conflictCount、dirty、canUndo/canRedo、canvasW/H、showSave。一次拖动的流程如下：手指按下时通过 onTouch 记录坐标并命中测试；PanGesture 更新时按位移换算 cm，调用 moveObject 完成夹取与冲突检测；手指抬起时 onCommit 回写方案并持久化。任何修改前先 pushHistory，保证撤销能回到修改前。')
    doc.add_picture(str(DOCS / 'flow.png'), width=Inches(6.2))
    caption(doc, '图 5.2 编辑—冲突—保存—恢复业务流程图')

    heading(doc, '6 团队分工与接口约定', 1)
    table(doc, ['成员', '学号', '负责模块', '交付物'], [
        ('周红杰', '20230313131', 'Geometry/LayoutEngine/HistoryStack、EditorView Canvas 与手势、冲突反馈、个人报告与测试', '编辑器源码、几何与历史栈、8 条 Node 测试、4+2 条 Hypium 用例'),
        ('韩瑾', '20230313137', 'Types/Catalog/PlanModel/PlanValidator、PlanService/Repository、HomeView/PlansView/Index、需求文档与 README', '数据与方案服务、首页/方案库、12 条 Node 测试、3+3 条 Hypium 用例'),
    ], [0.8, 1.1, 3.3, 2.2], 8.8)
    body(doc, '接口约定：EditorView 只通过 `onCommit(name, objects, announce)` 向 Index 回写；Index 负责把名称/物件合并进 plans 并调用 `PlanService.persist`；PlanService 不直接操作 UI。LayoutEngine 不依赖 ArkUI，HistoryStack 不依赖存储，保证可测试性。跨模块变更必须先更新本章接口表，再修改实现和测试。')

    heading(doc, '7 数据与持久化设计', 1)
    body(doc, '存储键：Preferences 文件名 `space_studio_store`，键 `plans_json`。值为 `SpacePlan[]` 的 JSON 字符串。首次启动时 `bootstrap` 读取为空，生成 3 份示例方案并保存；后续启动直接反序列化。')
    body(doc, '保存时机：添加、删除、旋转、缩放、拖动结束、层级调整、保存弹窗确认、方案创建/复制/删除。读取时机：Index.aboutToAppear。异常兜底：Preferences 读写失败时内存副本仍然可用；`deserializePlans` 捕获损坏 JSON 并返回 `ok=false`，UI 使用示例方案避免白屏。')
    table(doc, ['场景', '输入', '处理', '结果'], [
        ('首次启动', 'plans_json 为空', 'seedPlans(now) + persist', '展示 3 份示例方案'),
        ('正常重启', 'plans_json 有 7 件物件的方案', 'deserializePlans', '列表显示 7 件，可继续编辑'),
        ('损坏 JSON', '"{broken"', 'try/catch，返回 ok=false', '不崩溃，使用示例方案'),
        ('Preferences 不可用', 'getPreferences 抛错', '返回内存副本，save 返回 false', '演示模式仍可操作'),
        ('方案达到 20 份', 'create 第 21 份', '返回 ok=false', '提示上限，不写入'),
    ], [1.4, 2.2, 2.2, 1.8], 8.8)

    heading(doc, '8 测试计划', 1)
    body(doc, '测试分为两层：Node 侧核心逻辑回归（20 条，真实执行）与 Hypium 设备侧用例（12 条）。Node 用例直接加载 App 的 ArkTS 领域源码，覆盖正常、边界、异常；Hypium 用例用于真机/模拟器上的 UI 与集成验证。每位成员至少 3 条，团队至少 6 条。')
    table(doc, ['编号', '负责人', '类型', '用例', '预期'], [
        ('T01', '周红杰', '正常', '旋转 90° 后包围盒宽高互换', '宽 40、高 100'),
        ('T02', '周红杰', '正常', '旋转矩形内点命中', '中心附近命中，外侧不命中'),
        ('T03', '周红杰', '正常', '两个物件明显重叠', '1 处冲突，比例 25%'),
        ('T04', '周红杰', '边界', '仅边缘接触', '0 处冲突'),
        ('T05', '周红杰', '边界', '物件越界', '夹回 0,0，boundaryHit=true'),
        ('T06', '周红杰', '正常', '层级命中', '返回 z 更大的物件'),
        ('T07', '周红杰', '正常', '撤销/重做', '快照恢复正确'),
        ('T08', '周红杰', '异常', '空历史栈撤销', '返回 null，不崩溃'),
        ('T09', '韩瑾', '边界', '名称 2/20/21 字符', '2/20 通过，21 拒绝'),
        ('T10', '韩瑾', '异常', '空白/单字符名称', '拒绝并提示'),
        ('T11', '韩瑾', '正常', '重名追加序号', '(2)/(3)'),
        ('T12', '韩瑾', '正常', '序列化往返', '对象、角度、时间保留'),
        ('T13', '韩瑾', '异常', '损坏 JSON', 'ok=false，空列表'),
        ('T14', '韩瑾', '边界', '空数据', 'ok=true，空列表'),
        ('T15', '韩瑾', '正常', '首次启动', '3 份示例并写入'),
        ('T16', '韩瑾', '正常', '命名新建 3 份', '总数 6，重名唯一'),
        ('T17', '韩瑾', '边界', '20 份上限', '第 21 份失败'),
        ('T18', '韩瑾', '正常', '复制方案', '新 id、名称含副本'),
        ('T19', '韩瑾', '异常', '删除不存在方案', 'ok=false，数量不变'),
        ('T20', '韩瑾', '正常', '自动保存草稿', '物件 +1，更新时间更新'),
    ], [0.65, 0.85, 0.65, 2.8, 2.2], 8.2)

    heading(doc, '9 验收标准', 1)
    table(doc, ['编号', '验收项', '通过条件'], [
        ('A01', '工程可运行', 'DevEco 打开无 ArkTS 错误，Previewer/设备可进入首页'),
        ('A02', '编辑闭环', '新建 → 添加 → 拖动/旋转/缩放 → 删除 → 撤销/重做均可复现'),
        ('A03', '边界与冲突', '越界被夹回，重叠出现红色描边和数量提示'),
        ('A04', '至少 3 份方案', '可命名保存 3 份，列表缩略图、物件数、更新时间正确'),
        ('A05', '进程恢复', '保存后结束进程，重启仍能看到方案与物件'),
        ('A06', '异常安全', '空名、超长名、损坏 JSON、存储失败不崩溃'),
        ('A07', '测试', 'Node 20 条全部通过；Hypium 用例可在设备侧执行'),
        ('A08', '交付', 'README、需求说明书、个人报告、录屏、Git 记录齐全'),
    ], [0.7, 2.1, 4.0], 8.8)

    heading(doc, '10 风险与后续计划', 1)
    table(doc, ['风险 / 限制', '影响', '应对'], [
        ('旋转后 AABB 偏保守', '斜放家具可能被误判重叠', '保留 2% 容差；后续可换 SAT/OBB'),
        ('Preferences 容量有限', '方案很多时读写变慢', '限制 20 份；后续迁移 RDB'),
        ('Previewer 与真机差异', '手势/字体略有差异', '以真机/模拟器为准，Previewer 用于快速回归'),
        ('单页壳状态集中', 'Index 职责偏多', '按视图/服务拆分，后续可引入路由与状态容器'),
        ('hvigor 路径限制', '非 ASCII 路径构建失败', 'README 明确要求纯英文路径'),
    ], [2.0, 2.3, 2.5], 8.8)

    heading(doc, '附录 A 目录与运行', 1)
    code(doc, '''space_studio/
├─ entry/src/main/ets/
│  ├─ pages/Index.ets
│  ├─ view/HomeView.ets | PlansView.ets | EditorView.ets
│  ├─ components/PlanCard.ets | CanvasThumbnail.ets | Pill.ets
│  ├─ model/Types.ets | Catalog.ets | Geometry.ets | LayoutEngine.ets
│  │        HistoryStack.ets | PlanValidator.ets | PlanModel.ets
│  ├─ service/PlanStore.ets | PlanRepository.ets | PlanService.ets
│  └─ common/Theme.ets
├─ entry/src/ohosTest/ets/test/  (Hypium 12 条)
├─ tools/run-core-tests.cjs      (Node 20 条)
└─ docs/                          (本文件、图、截图、测试日志、录屏)''')
    body(doc, '运行：DevEco Studio 打开仓库 → Sync → 选择 entry → Previewer/设备 → Run。命令行：`hvigorw assembleHap --no-daemon`。测试：`node tools/run-core-tests.cjs`，最近结果 `TOTAL 20 PASS 20 FAIL 0`。', indent=False)

    doc.save(str(OUT))
    print('saved', OUT)


if __name__ == '__main__':
    build()
