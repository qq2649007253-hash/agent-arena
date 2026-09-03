from io import BytesIO
from pathlib import Path

from PIL import Image
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT_DIR = ROOT.parent / "output" / "pdf"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "Agent-Arena-UI-Portfolio.pdf"

W, H = 960, 540

INK = HexColor("#050611")
INK_2 = HexColor("#09091B")
SURFACE = HexColor("#101126")
SURFACE_2 = HexColor("#17152F")
WHITE = HexColor("#F5F3FF")
MUTED = HexColor("#A39EBB")
LAVENDER = HexColor("#B7A4FF")
CYAN = HexColor("#81E7FF")
CORAL = HexColor("#FF826B")
LINE = HexColor("#343052")

SITE_URL = "https://agent-arena.qq2649007253.chatgpt.site"
GITHUB_URL = "https://github.com/qq2649007253-hash/agent-arena"

pdfmetrics.registerFont(TTFont("CN", r"C:\Windows\Fonts\msyh.ttc"))
pdfmetrics.registerFont(TTFont("CN-B", r"C:\Windows\Fonts\msyhbd.ttc"))


def tint(color, alpha):
    return Color(color.red, color.green, color.blue, alpha=alpha)


def polygon(c, points, fill, stroke=None, width=1):
    path = c.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    c.setFillColor(fill)
    c.setStrokeColor(stroke or fill)
    c.setLineWidth(width)
    c.drawPath(path, fill=1, stroke=1 if stroke else 0)


def cut_panel(c, x, y, w, h, cut=14, fill=SURFACE, stroke=LINE, line_width=0.8):
    points = [
        (x + cut, y),
        (x + w - cut, y),
        (x + w, y + cut),
        (x + w, y + h - cut),
        (x + w - cut, y + h),
        (x + cut, y + h),
        (x, y + h - cut),
        (x, y + cut),
    ]
    polygon(c, points, fill, stroke, line_width)
    return points


def corner_marks(c, x, y, w, h, color=LAVENDER, length=18):
    c.setStrokeColor(color)
    c.setLineWidth(1.4)
    c.line(x, y + length, x, y)
    c.line(x, y, x + length, y)
    c.line(x + w - length, y + h, x + w, y + h)
    c.line(x + w, y + h, x + w, y + h - length)


def draw_image(c, path, x, y, w, h, mode="cover", cut=12):
    with Image.open(path) as source:
        image = source.convert("RGB")
        iw, ih = image.size
        if mode == "cover":
            scale = max(w / iw, h / ih)
            crop_w, crop_h = int(w / scale), int(h / scale)
            left = max(0, (iw - crop_w) // 2)
            top = max(0, (ih - crop_h) // 2)
            image = image.crop((left, top, left + crop_w, top + crop_h))
            draw_x, draw_y, draw_w, draw_h = x, y, w, h
        else:
            scale = min(w / iw, h / ih)
            draw_w, draw_h = iw * scale, ih * scale
            draw_x = x + (w - draw_w) / 2
            draw_y = y + (h - draw_h) / 2

        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=94, optimize=True)
        buffer.seek(0)

        c.saveState()
        clip_points = [
            (x + cut, y),
            (x + w - cut, y),
            (x + w, y + cut),
            (x + w, y + h - cut),
            (x + w - cut, y + h),
            (x + cut, y + h),
            (x, y + h - cut),
            (x, y + cut),
        ]
        clip = c.beginPath()
        clip.moveTo(*clip_points[0])
        for point in clip_points[1:]:
            clip.lineTo(*point)
        clip.close()
        c.clipPath(clip, fill=0, stroke=0)
        c.drawImage(ImageReader(buffer), draw_x, draw_y, draw_w, draw_h, mask="auto")
        c.restoreState()
        c.setStrokeColor(tint(LAVENDER, 0.36))
        c.setLineWidth(0.7)
        border = c.beginPath()
        border.moveTo(*clip_points[0])
        for point in clip_points[1:]:
            border.lineTo(*point)
        border.close()
        c.drawPath(border, fill=0, stroke=1)


def text_width(value, font, size):
    return pdfmetrics.stringWidth(value, font, size)


def wrap(value, font, size, max_width):
    lines = []
    for paragraph in value.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        current = ""
        for char in paragraph:
            candidate = current + char
            if current and text_width(candidate, font, size) > max_width:
                lines.append(current.rstrip())
                current = char.lstrip()
            else:
                current = candidate
        if current:
            lines.append(current.rstrip())
    return lines


def paragraph(c, value, x, y, width, size=10.5, color=MUTED, bold=False, leading=None):
    font = "CN-B" if bold else "CN"
    leading = leading or size * 1.55
    c.setFillColor(color)
    c.setFont(font, size)
    for line in wrap(value, font, size, width):
        c.drawString(x, y, line)
        y -= leading
    return y


def label(c, value, x, y, color=LAVENDER):
    c.setFillColor(color)
    c.setFont("CN-B", 8.5)
    c.drawString(x, y, value.upper())


def chip(c, value, x, y, w, color=LAVENDER):
    points = [(x + 7, y), (x + w, y), (x + w, y + 20), (x + w - 7, y + 27), (x, y + 27), (x, y + 7)]
    polygon(c, points, tint(color, 0.14), tint(color, 0.5), 0.7)
    c.setFillColor(color)
    c.setFont("CN-B", 8)
    c.drawCentredString(x + w / 2, y + 9, value)


def metric(c, value, caption, x, y, color=LAVENDER):
    c.setFillColor(color)
    c.setFont("CN-B", 21)
    c.drawString(x, y, value)
    c.setFillColor(MUTED)
    c.setFont("CN", 8)
    c.drawString(x, y - 15, caption)


def callout(c, number, heading, body, x, y, width, color=LAVENDER):
    c.setFillColor(color)
    c.setFont("CN-B", 9)
    c.drawString(x, y, f"0{number}")
    c.setStrokeColor(tint(color, 0.55))
    c.setLineWidth(1)
    c.line(x + 22, y + 3, x + 48, y + 3)
    c.setFillColor(WHITE)
    c.setFont("CN-B", 11.5)
    c.drawString(x + 58, y, heading)
    paragraph(c, body, x + 58, y - 20, width - 58, 9.2, MUTED, leading=15)


def page_base(c, page, section):
    c.setFillColor(INK)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(INK_2)
    c.rect(0, H - 42, W, 42, fill=1, stroke=0)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(38, H - 42, W - 38, H - 42)
    label(c, "AGENT ARENA / UI CASE STUDY", 38, H - 27, CYAN)
    c.setFillColor(MUTED)
    c.setFont("CN", 7.5)
    c.drawRightString(W - 38, H - 27, f"{section}  /  0{page}")
    c.setStrokeColor(tint(LAVENDER, 0.24))
    c.line(38, 25, W - 38, 25)


def section_title(c, kicker, heading, summary=None):
    label(c, kicker, 48, 464, CYAN)
    c.setFillColor(WHITE)
    c.setFont("CN-B", 29)
    c.drawString(48, 420, heading)
    if summary:
        paragraph(c, summary, 48, 393, 570, 10, MUTED, leading=16)


def qr_code(c, url, x, y, size):
    c.setFillColor(WHITE)
    c.rect(x - 6, y - 6, size + 12, size + 12, fill=1, stroke=0)
    widget = qr.QrCodeWidget(url)
    bounds = widget.getBounds()
    drawing = Drawing(
        size,
        size,
        transform=[size / (bounds[2] - bounds[0]), 0, 0, size / (bounds[3] - bounds[1]), 0, 0],
    )
    drawing.add(widget)
    renderPDF.draw(drawing, c, x, y)


c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
c.setTitle("Agent Arena - Game UI Case Study")
c.setAuthor("qq2649007253-hash")
c.setSubject("Game UI design, interaction design and frontend implementation portfolio")


# 01 / COVER
page_base(c, 1, "COVER")
draw_image(c, ASSETS / "01-start.png", 346, 56, 576, 424, "cover", 18)
c.setFillColor(tint(INK, 0.58))
c.rect(346, 56, 218, 424, fill=1, stroke=0)
c.setFillColor(tint(INK, 0.18))
c.rect(564, 56, 358, 424, fill=1, stroke=0)
corner_marks(c, 346, 56, 576, 424, CYAN, 28)

label(c, "GAME UI CASE STUDY / 2026", 48, 460, CYAN)
c.setFillColor(WHITE)
c.setFont("CN-B", 49)
c.drawString(48, 365, "AGENT")
c.setFillColor(LAVENDER)
c.drawString(48, 307, "ARENA")
c.setStrokeColor(CYAN)
c.setLineWidth(2)
c.line(48, 286, 273, 286)
paragraph(c, "AI Agent 主题 Roguelite 生存游戏", 48, 250, 260, 13, WHITE, bold=True)
paragraph(c, "游戏 UI 设计 - 交互设计 - 前端实现", 48, 218, 255, 10.5, MUTED)
chip(c, "COMBAT HUD", 48, 155, 92, CYAN)
chip(c, "UPGRADE", 148, 155, 76, LAVENDER)
chip(c, "RESPONSIVE", 232, 155, 92, CORAL)
label(c, "ROLE", 48, 108, LAVENDER)
paragraph(c, "独立设计与开发", 48, 88, 230, 9.5, WHITE, bold=True)
c.showPage()


# 02 / VISUAL SYSTEM
page_base(c, 2, "VISUAL SYSTEM")
section_title(c, "01 / ART DIRECTION", "全息圣域：克制、神秘、可战斗", "让视觉风格先建立世界观，再把界面信息收进统一的战术系统。")
draw_image(c, ASSETS / "01-start.png", 48, 80, 494, 276, "cover", 14)

cut_panel(c, 568, 80, 344, 276, 14, SURFACE)
label(c, "DESIGN PRINCIPLES", 594, 326, LAVENDER)
callout(c, 1, "圣域空间", "深靛背景与水晶光源制造沉浸感，不抢夺操作信息。", 594, 294, 282, CYAN)
callout(c, 2, "战术秩序", "顶部指标、左侧状态、底部控制形成稳定阅读路径。", 594, 224, 282, LAVENDER)
callout(c, 3, "克制反馈", "少量高亮色只服务于可交互、危险和成长事件。", 594, 154, 282, CORAL)

palette = [
    ("#050611", "MIDNIGHT"),
    ("#B7A4FF", "SANCTUARY"),
    ("#81E7FF", "SIGNAL"),
    ("#FF826B", "ALERT"),
]
for i, (hex_value, name) in enumerate(palette):
    x = 594 + i * 70
    c.setFillColor(HexColor(hex_value))
    c.rect(x, 102, 48, 16, fill=1, stroke=0)
    c.setFillColor(MUTED)
    c.setFont("CN", 5.8)
    c.drawCentredString(x + 24, 88, name)
c.showPage()


# 03 / COMBAT HUD
page_base(c, 3, "COMBAT HUD")
section_title(c, "02 / INFORMATION ARCHITECTURE", "把战斗中心留给判断", "高频信息靠近视线边缘，战场保持安静；玩家无需暂停也能完成状态扫描。")
draw_image(c, ASSETS / "02-gameplay.png", 48, 66, 616, 296, "contain", 14)

cut_panel(c, 688, 66, 224, 296, 14, SURFACE)
callout(c, 1, "全局指标置顶", "波次、倒计时、击杀和等级一次扫完。", 708, 324, 178, CYAN)
callout(c, 2, "状态固定左下", "生命与经验避开敌人密集的画面中心。", 708, 244, 178, LAVENDER)
callout(c, 3, "反馈分层", "粒子、闪白、危险色各自承担单一语义。", 708, 164, 178, CORAL)
label(c, "RESULT", 708, 104, MUTED)
paragraph(c, "视觉噪声更低，战斗信息更快被识别。", 708, 84, 175, 8.8, WHITE, bold=True)
c.showPage()


# 04 / UPGRADE
page_base(c, 4, "UPGRADE SYSTEM")
section_title(c, "03 / DECISION MOMENT", "把数值升级做成“模块部署”", "暂停战斗、突出选择，让成长节点既可理解，也能强化 AI Agent 的主题记忆。")
draw_image(c, ASSETS / "03-upgrade.png", 48, 148, 864, 214, "cover", 14)

cut_panel(c, 48, 66, 270, 60, 10, SURFACE)
label(c, "01 / HIERARCHY", 66, 104, CYAN)
paragraph(c, "名称 > 核心效果 > 当前等级", 66, 84, 230, 9.4, WHITE, bold=True)
cut_panel(c, 345, 66, 270, 60, 10, SURFACE)
label(c, "02 / LANGUAGE", 363, 104, LAVENDER)
paragraph(c, "将技能机制翻译为 Agent 能力", 363, 84, 230, 9.4, WHITE, bold=True)
cut_panel(c, 642, 66, 270, 60, 10, SURFACE)
label(c, "03 / ACTION", 660, 104, CORAL)
paragraph(c, "高亮边框明确 hover 与选择", 660, 84, 230, 9.4, WHITE, bold=True)
c.showPage()


# 05 / RESPONSIVE
page_base(c, 5, "RESPONSIVE")
section_title(c, "04 / TOUCH DESIGN", "同一套系统，适配两种操作姿态", "窄屏不只是缩小桌面端，而是重新分配信息密度、触控热区和卡片流向。")

cut_panel(c, 48, 58, 210, 324, 18, SURFACE)
draw_image(c, ASSETS / "04-mobile-start.png", 61, 71, 184, 298, "contain", 10)
label(c, "START / 390 PX", 72, 346, CYAN)
cut_panel(c, 278, 58, 210, 324, 18, SURFACE)
draw_image(c, ASSETS / "05-mobile-gameplay.png", 291, 71, 184, 298, "contain", 10)
label(c, "COMBAT / 390 PX", 302, 346, LAVENDER)

cut_panel(c, 516, 58, 396, 324, 14, SURFACE)
callout(c, 1, "拇指热区", "虚拟摇杆固定左下，射击自动锁敌，减少双手操作负担。", 542, 334, 334, CYAN)
callout(c, 2, "指标压缩", "顶部数据保持同一顺序，字号与间距同步收紧。", 542, 246, 334, LAVENDER)
callout(c, 3, "触控优先", "升级模块改为纵向滚动，保证每个选项的可点击面积。", 542, 158, 334, CORAL)
c.showPage()


# 06 / DELIVERY
page_base(c, 6, "DELIVERY")
section_title(c, "05 / SHIPPED WORK", "从视觉概念到可运行作品", "不是静态效果图：完整交付响应式界面、游戏循环与可在线体验的版本。")

cut_panel(c, 48, 72, 426, 286, 14, SURFACE)
label(c, "MY ROLE", 74, 326, CYAN)
paragraph(c, "游戏 UI 设计 / 交互设计 / 前端实现 / 响应式适配", 74, 300, 352, 10.5, WHITE, bold=True, leading=18)
label(c, "DELIVERED", 74, 246, LAVENDER)
paragraph(c, "01. 开场、战斗 HUD、升级与结算界面\n02. 键盘移动与移动端虚拟摇杆\n03. 4 类敌人、8 个升级模块、Boss 波次\n04. 本地最高分、粒子与受击反馈", 74, 220, 350, 9.5, MUTED, leading=22)

metric(c, "04", "ENEMY TYPES", 74, 104, CYAN)
metric(c, "08", "UPGRADE MODULES", 174, 104, LAVENDER)
metric(c, "02", "INPUT MODES", 304, 104, CORAL)

cut_panel(c, 500, 72, 412, 286, 14, SURFACE_2)
label(c, "LIVE BUILD", 526, 326, CYAN)
qr_code(c, SITE_URL, 526, 174, 108)
paragraph(c, "在线体验", 526, 150, 120, 9.5, WHITE, bold=True)
paragraph(c, SITE_URL.replace("https://", ""), 526, 132, 142, 6.8, MUTED, leading=10)

label(c, "SOURCE", 700, 326, LAVENDER)
qr_code(c, GITHUB_URL, 700, 174, 108)
paragraph(c, "项目源码", 700, 150, 120, 9.5, WHITE, bold=True)
paragraph(c, "github.com/qq2649007253-hash/agent-arena", 700, 132, 164, 6.8, MUTED, leading=10)
chip(c, "TYPESCRIPT", 526, 88, 88, CYAN)
chip(c, "CANVAS 2D", 622, 88, 90, LAVENDER)
chip(c, "RESPONSIVE", 720, 88, 94, CORAL)

c.showPage()
c.save()
print(OUT)
