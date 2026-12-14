"""Generate the architecture and workflow figures used by README and reports."""
from PIL import Image, ImageDraw, ImageFont
import math

FONT = r'C:\Windows\Fonts\msyh.ttc'
BOLD = r'C:\Windows\Fonts\msyhbd.ttc'


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def center_text(draw, box, text, f, fill):
    x0, y0, x1, y1 = box
    bb = draw.multiline_textbbox((0, 0), text, font=f, spacing=8, align='center')
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.multiline_text(((x0 + x1 - w) / 2, (y0 + y1 - h) / 2), text,
                       font=f, fill=fill, spacing=8, align='center')


def box(draw, xy, title, sub, owner, fill, outline, width=3):
    draw.rounded_rectangle(xy, radius=22, fill=fill, outline=outline, width=width)
    x0, y0, x1, y1 = xy
    draw.text((x0 + 24, y0 + 18), title, font=font(26, True), fill='#0F172A')
    draw.multiline_text((x0 + 24, y0 + 62), sub, font=font(23), fill='#475569', spacing=8)
    if owner and owner[0]:
        label, color = owner
        tw = draw.textlength(label, font=font(20, True))
        draw.rounded_rectangle((x1 - tw - 32, y1 - 42, x1 - 12, y1 - 10), radius=12, fill=color)
        draw.text((x1 - tw - 22, y1 - 38), label, font=font(18, True), fill='#FFFFFF')


def arrow(draw, p1, p2, color='#94A3B8', width=5, head=16):
    draw.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for sign in (-1, 1):
        draw.line([p2, (p2[0] - head * math.cos(ang + sign * 0.5),
                        p2[1] - head * math.sin(ang + sign * 0.5))], fill=color, width=width)


def architecture(path):
    img = Image.new('RGB', (2200, 1500), '#F7F4EE')
    d = ImageDraw.Draw(img)
    d.text((80, 55), '空间造物局 · 系统架构', font=font(50, True), fill='#0F172A')
    d.text((82, 120), '页面、业务逻辑与数据管理的协作关系；橙色为周红杰负责，青绿色为韩瑾负责。',
           font=font(24), fill='#64748B')
    d.rounded_rectangle((1390, 55, 1560, 100), radius=14, fill='#FFF1E6', outline='#F97316', width=2)
    d.text((1410, 64), '周红杰模块', font=font(24, True), fill='#C2410C')
    d.rounded_rectangle((1580, 55, 1740, 100), radius=14, fill='#E6FFFA', outline='#14B8A6', width=2)
    d.text((1600, 64), '韩瑾模块', font=font(24, True), fill='#0F766E')

    for y, label, color, height in [
        (230, '表现层', '#F97316', 200), (690, '领域层', '#3B82F6', 240),
        (1030, '数据层', '#14B8A6', 200), (1300, '系统能力', '#64748B', 140)
    ]:
        d.rounded_rectangle((60, y, 180, y + height), radius=18, fill=color)
        d.text((92, y + 24), label, font=font(26, True), fill='#FFFFFF')

    box(d, (215, 220, 610, 400), 'Index 单页壳', '视图切换 / 生命周期\n全局方案状态',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (635, 220, 1030, 400), 'HomeView / PlansView', '首页、方案库、筛选\n命名新建与删除确认',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (1055, 220, 1500, 400), 'EditorView + Canvas', '画布绘制、选中与手势\n工具栏、保存弹窗',
        ('周红杰', '#F97316'), '#FFFFFF', '#F97316')
    box(d, (1525, 220, 1880, 400), '通用组件', 'PlanCard / Pill\nCanvasThumbnail',
        None, '#FFFFFF', '#CBD5E1')

    box(d, (215, 690, 640, 900), 'PlanService', '方案创建/复制/删除\n草稿保存与 20 份上限',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (665, 690, 1080, 900), 'PlanValidator / PlanModel', '名称规则、JSON 序列化\n损坏数据安全回退',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (1105, 690, 1540, 900), 'LayoutEngine', '命中测试、边界夹取\nAABB 冲突检测',
        ('周红杰', '#F97316'), '#FFFFFF', '#F97316')
    box(d, (1565, 690, 1880, 900), 'HistoryStack', '30 步快照\n撤销 / 重做',
        ('周红杰', '#F97316'), '#FFFFFF', '#F97316')

    box(d, (215, 1030, 640, 1210), 'PlanModel / JSON', 'SpacePlan、SpaceObject\n统一 cm 坐标模型',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (665, 1030, 1080, 1210), 'PreferencesPlanStore', 'Preferences 读写\n失败时内存兜底',
        ('韩瑾', '#14B8A6'), '#FFFFFF', '#14B8A6')
    box(d, (1105, 1030, 1540, 1210), 'Canvas 2D / Gesture', '实时绘制、PanGesture\nonTouch / onClick',
        ('周红杰', '#F97316'), '#FFFFFF', '#F97316')
    box(d, (1565, 1030, 1880, 1210), 'History 快照', 'JSON 字符串\n防引用污染',
        ('周红杰', '#F97316'), '#FFFFFF', '#F97316')

    for x0, x1, title, sub in [
        (215, 700, 'ArkUI 声明式框架', '@State / @Prop / @Builder / 动画'),
        (730, 1215, 'HarmonyOS 系统能力', 'Preferences · promptAction · hilog')
    ]:
        d.rounded_rectangle((x0, 1300, x1, 1430), radius=22, fill='#0F172A')
        d.text((x0 + 25, 1328), title, font=font(24, True), fill='#FFFFFF')
        d.text((x0 + 25, 1368), sub, font=font(20), fill='#CBD5E1')
    d.rounded_rectangle((1245, 1300, 1880, 1430), radius=22, fill='#EFF6FF', outline='#3B82F6', width=3)
    d.text((1265, 1322), '数据流（一次拖动）', font=font(24, True), fill='#1D4ED8')
    d.text((1265, 1360), 'onTouch 命中 → PanGesture 位移 → 边界夹取', font=font(19), fill='#334155')
    d.text((1265, 1390), '→ 冲突检测 → draw() → onCommit → Preferences', font=font(19), fill='#334155')

    for x in (412, 832, 1277, 1702):
        arrow(d, (x, 400), (x, 690), '#94A3B8', 4)
    for x in (427, 872, 1322, 1722):
        arrow(d, (x, 900), (x, 1030), '#94A3B8', 4)
    arrow(d, (1277, 1210), (1277, 1300), '#F97316', 4)
    arrow(d, (427, 1210), (427, 1300), '#14B8A6', 4)
    img.save(path)


def workflow(path):
    img = Image.new('RGB', (2300, 1420), '#F7F4EE')
    d = ImageDraw.Draw(img)
    d.text((70, 45), '一次「编辑 → 冲突检查 → 保存 → 重启恢复」业务流', font=font(44, True), fill='#0F172A')
    d.text((72, 108), '橙色节点由周红杰实现，青绿色节点由韩瑾实现。', font=font(23), fill='#64748B')
    d.rounded_rectangle((55, 180, 2245, 640), radius=24, fill='#FFF7ED', outline='#FDBA74', width=2)
    d.rounded_rectangle((55, 680, 2245, 1190), radius=24, fill='#F0FDFA', outline='#5EEAD4', width=2)
    d.text((85, 198), '交互与画布', font=font(26, True), fill='#C2410C')
    d.text((85, 700), '业务与持久化', font=font(26, True), fill='#0F766E')

    def node(x, y, w, h, text, color):
        d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill='#FFFFFF', outline=color, width=3)
        center_text(d, (x + 8, y + 8, x + w - 8, y + h - 8), text, font(22, True), '#0F172A')

    top = [
        (180, 260, 260, 110, '打开方案\nclone 到编辑态', '#F97316'),
        (520, 260, 270, 110, '点击画布\n命中测试', '#F97316'),
        (880, 260, 270, 110, '拖动 / 旋转 / 缩放', '#F97316'),
        (1240, 260, 270, 110, '边界夹取\n贴边反馈', '#F97316'),
        (1600, 260, 270, 110, '重叠检测\nAABB + 红色描边', '#F97316'),
        (1950, 260, 220, 110, 'draw()\nInspector 刷新', '#F97316')
    ]
    for n in top:
        node(*n)
    for x in (440, 790, 1150, 1510, 1870):
        arrow(d, (x, 315), (x + 80, 315), '#F97316', 5)

    bottom = [
        (180, 760, 270, 110, '快照入 History\n可撤销/重做', '#14B8A6'),
        (540, 760, 250, 110, 'onCommit\n回写方案对象', '#14B8A6'),
        (880, 760, 270, 110, 'PlanService\npersist(plans)', '#14B8A6'),
        (1240, 760, 270, 110, 'JSON 序列化\nPreferences.put', '#14B8A6'),
        (1600, 760, 270, 110, 'flush 落盘\n进程结束', '#14B8A6'),
        (1950, 760, 220, 110, '重启\nbootstrap', '#14B8A6')
    ]
    for n in bottom:
        node(*n)
    for x in (450, 790, 1150, 1510, 1870):
        arrow(d, (x, 815), (x + 80, 815), '#14B8A6', 5)
    arrow(d, (2070, 370), (2070, 760), '#64748B', 5)
    arrow(d, (2070, 870), (2070, 1230), '#64748B', 5)
    d.rounded_rectangle((1500, 1240, 2180, 1340), radius=18, fill='#FFFFFF', outline='#0F766E', width=3)
    center_text(d, (1510, 1248, 2170, 1332), '方案列表恢复：名称 / 物件数 / 更新时间 / 可继续编辑',
                font(22, True), '#0F766E')

    d.rounded_rectangle((1340, 500, 1720, 600), radius=16, fill='#FEE2E2', outline='#EF4444', width=3)
    center_text(d, (1348, 506, 1712, 594), '有重叠：提示 + 红色描边\n用户继续调整', font(20, True), '#B91C1C')
    arrow(d, (1735, 370), (1530, 500), '#EF4444', 4)
    d.rounded_rectangle((950, 500, 1290, 600), radius=16, fill='#FFF1E6', outline='#F97316', width=3)
    center_text(d, (958, 506, 1282, 594), '越界：夹回最近边界\nToast 提示', font(20, True), '#C2410C')
    arrow(d, (1375, 370), (1120, 500), '#F97316', 4)
    img.save(path)


if __name__ == '__main__':
    architecture(r'E:\harmony_workspace\space_studio\docs\architecture.png')
    workflow(r'E:\harmony_workspace\space_studio\docs\flow.png')
    print('diagrams saved')
