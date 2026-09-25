"""Build the editable draw.io roadmap and its vector PDF for the paper."""

from pathlib import Path
from xml.etree import ElementTree as ET

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
FIGURES = ROOT.parent / "figures"
WIDTH, HEIGHT = 1200, 830
LEFT, RIGHT = 40, 1160
ROW_TOPS = (218, 374, 530, 686)
ROW_HEIGHT = 120
COLS = ((160, 325), (485, 340), (825, 335))

ROWS = (
    {
        "name": "问题一",
        "fill": "#EEF3FA",
        "task": ("逐区计算三种机型安全载荷", "不可拆货箱单点组批"),
        "method": ("往返能耗单调求根", "四类箱数动态规划"),
        "output": ("安全载荷与箱组方案", "架次下界、余量敏感性"),
    },
    {
        "name": "问题二",
        "fill": "#EEF3FA",
        "task": ("规划多点路线与逐箱送达", "安排机体、电池和开始时刻"),
        "method": ("候选路线与混合整数优化", "机体、电池双任务链"),
        "output": ("可执行运输时刻表", "时限与资源冲突核验"),
    },
    {
        "name": "问题三",
        "fill": "#EAF5F4",
        "task": ("直连不足时部署空中中继", "联合重排运输与中继时刻"),
        "method": ("DEM视线与链路预算", "连续区间认证、CP-SAT"),
        "output": ("联合时刻表与中继站点", "通信、能源及交付复核"),
    },
    {
        "name": "问题四",
        "fill": "#EEF5EA",
        "task": ("冻结第三问任务和时序", "划分两组、三组独立执行"),
        "method": ("同架次服务区归并", "CP-SAT与完整枚举"),
        "output": ("分组设备需求与库存缺口", "冗余、工作量均衡比较"),
    },
)

LINKS = (
    (73, 100, "附件输入"),
    (170, 218, "航段几何、时间与能耗"),
    (338, 374, "安全载荷与组批基础"),
    (494, 530, "后续沿用归档运输基准，联合重排时刻"),
    (650, 686, "固定运输与通信任务"),
)


def add_vertex(root, cell_id, value, x, y, width, height, style):
    cell = ET.SubElement(
        root,
        "mxCell",
        {"id": cell_id, "value": value, "style": style, "vertex": "1", "parent": "1"},
    )
    ET.SubElement(
        cell,
        "mxGeometry",
        {"x": str(x), "y": str(y), "width": str(width), "height": str(height), "as": "geometry"},
    )


def add_edge(root, edge_id, source, target, label):
    style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
        "exitX=0.5;exitY=1;entryX=0.5;entryY=0;"
        "endArrow=block;endFill=1;strokeColor=#475569;strokeWidth=2;"
        "fontFamily=Microsoft YaHei;fontSize=18;fontColor=#334155;"
        "labelBackgroundColor=#FFFFFF;"
    )
    cell = ET.SubElement(
        root,
        "mxCell",
        {"id": edge_id, "value": label, "style": style, "edge": "1", "parent": "1", "source": source, "target": target},
    )
    ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})


def build_drawio():
    mxfile = ET.Element("mxfile", {"host": "app.diagrams.net", "type": "device", "version": "24.7.17"})
    diagram = ET.SubElement(mxfile, "diagram", {"id": "fig-roadmap", "name": "四问总体路线图"})
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        {"dx": "1400", "dy": "1000", "grid": "1", "gridSize": "10", "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1", "fold": "1", "page": "1", "pageScale": "1", "pageWidth": str(WIDTH), "pageHeight": str(HEIGHT), "math": "0", "shadow": "0"},
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
    outer = "rounded=1;whiteSpace=wrap;html=1;arcSize=8;strokeColor=#475569;strokeWidth=2;"
    text = "whiteSpace=wrap;html=1;strokeColor=none;fillColor=none;fontFamily=Microsoft YaHei;"
    add_vertex(
        root, "source", "附件数据：货箱、服务区坐标、30 m DEM、运输机与电池、中继与通信参数",
        LEFT, 15, RIGHT - LEFT, 58,
        outer + "fillColor=#EAF0F7;fontColor=#172B4D;fontFamily=Microsoft YaHei;fontSize=26;align=center;verticalAlign=middle;",
    )
    add_vertex(
        root, "foundation", "数据预处理与基础量：统一坐标、货箱编号和DEM栅格；计算航段距离、巡航海拔、时间与能耗",
        LEFT, 100, RIGHT - LEFT, 70,
        outer + "fillColor=#F7F9FC;fontColor=#172B4D;fontFamily=Microsoft YaHei;fontSize=24;align=center;verticalAlign=middle;",
    )
    for index, (row, y) in enumerate(zip(ROWS, ROW_TOPS), 1):
        panel_id = f"q{index}"
        add_vertex(root, panel_id, "", LEFT, y, RIGHT - LEFT, ROW_HEIGHT, outer + "fillColor=#FFFFFF;")
        add_vertex(
            root, f"q{index}_badge", row["name"], LEFT + 1, y + 1, 118, ROW_HEIGHT - 2,
            "rounded=0;whiteSpace=wrap;html=1;strokeColor=none;fillColor=" + row["fill"] + ";fontColor=#172B4D;fontFamily=Microsoft YaHei;fontStyle=1;fontSize=27;align=center;verticalAlign=middle;",
        )
        for col_index, key in enumerate(("task", "method", "output")):
            x, width = COLS[col_index]
            heading = ("完成工作", "采用方法", "输出与核验")[col_index]
            add_vertex(
                root, f"q{index}_{key}_head", heading, x + 13, y + 8, width - 25, 28,
                text + "fontColor=#475569;fontStyle=1;fontSize=19;align=left;verticalAlign=middle;",
            )
            add_vertex(
                root, f"q{index}_{key}_body", "<br>".join(row[key]), x + 13, y + 39, width - 25, 72,
                text + "fontColor=#172B4D;fontSize=24;align=left;verticalAlign=middle;",
            )
    for n, label in enumerate(("附件输入", "航段几何、时间与能耗", "安全载荷与组批基础", "后续沿用归档运输基准，联合重排时刻", "固定运输与通信任务")):
        source = "source" if n == 0 else "foundation" if n == 1 else f"q{n-1}"
        target = "foundation" if n == 0 else f"q{n}"
        add_edge(root, f"edge{n+1}", source, target, label)
    ET.indent(mxfile, space="  ")
    single = ROOT / "fig-roadmap.drawio"
    ET.ElementTree(mxfile).write(single, encoding="utf-8", xml_declaration=True)

    combined = ROOT / "all-flowcharts.drawio"
    if combined.exists():
        combined_tree = ET.parse(combined)
        combined_root = combined_tree.getroot()
        for position, existing in enumerate(list(combined_root)):
            if existing.get("id") == "fig-roadmap":
                combined_root.remove(existing)
                combined_root.insert(position, ET.fromstring(ET.tostring(diagram)))
                break
        ET.indent(combined_root, space="  ")
        combined_tree.write(combined, encoding="utf-8", xml_declaration=True)


def build_pdf():
    FIGURES.mkdir(exist_ok=True)
    pdfmetrics.registerFont(TTFont("RoadSong", r"C:\Windows\Fonts\STSONG.TTF"))
    pdfmetrics.registerFont(TTFont("RoadHei", r"C:\Windows\Fonts\simhei.ttf"))
    c = canvas.Canvas(str(FIGURES / "roadmap.pdf"), pagesize=(WIDTH, HEIGHT), pageCompression=1)

    def rect(x, y, width, height, fill, stroke="#475569", radius=9):
        c.setFillColor(HexColor(fill))
        c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(1.8)
        c.roundRect(x, HEIGHT - y - height, width, height, radius, stroke=1, fill=1)

    def label(value, x, y, font="RoadSong", size=24, color="#172B4D", center=False):
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        width = pdfmetrics.stringWidth(value, font, size)
        c.drawString(x - width / 2 if center else x, HEIGHT - y, value)

    rect(LEFT, 15, RIGHT - LEFT, 58, "#EAF0F7")
    label("附件数据：货箱、服务区坐标、30 m DEM、运输机与电池、中继与通信参数", WIDTH / 2, 53, "RoadHei", 25, center=True)
    rect(LEFT, 100, RIGHT - LEFT, 70, "#F7F9FC")
    label("数据预处理与基础量：统一坐标、货箱编号和DEM栅格", WIDTH / 2, 130, "RoadHei", 24, center=True)
    label("计算航段距离、巡航海拔、时间与能耗", WIDTH / 2, 158, "RoadSong", 23, center=True)

    for row, y in zip(ROWS, ROW_TOPS):
        rect(LEFT, y, RIGHT - LEFT, ROW_HEIGHT, "#FFFFFF")
        c.setFillColor(HexColor(row["fill"]))
        c.rect(LEFT + 2, HEIGHT - y - ROW_HEIGHT + 2, 118, ROW_HEIGHT - 4, stroke=0, fill=1)
        label(row["name"], LEFT + 60, y + 70, "RoadHei", 27, center=True)
        for x in (160, 485, 825):
            c.setStrokeColor(HexColor("#CBD5E1"))
            c.setLineWidth(1)
            c.line(x, HEIGHT - y - 13, x, HEIGHT - y - ROW_HEIGHT + 13)
        for (x, _), key, heading in zip(COLS, ("task", "method", "output"), ("完成工作", "采用方法", "输出与核验")):
            label(heading, x + 15, y + 31, "RoadHei", 19, "#475569")
            for line_no, line in enumerate(row[key]):
                label(line, x + 15, y + 69 + 31 * line_no, "RoadSong", 24)

    for y1, y2, caption in LINKS:
        cx = WIDTH / 2
        c.setStrokeColor(HexColor("#475569"))
        c.setFillColor(HexColor("#475569"))
        c.setLineWidth(2)
        c.line(cx, HEIGHT - y1, cx, HEIGHT - y2 + 7)
        arrow = c.beginPath()
        arrow.moveTo(cx - 6, HEIGHT - y2 + 9)
        arrow.lineTo(cx + 6, HEIGHT - y2 + 9)
        arrow.lineTo(cx, HEIGHT - y2)
        arrow.close()
        c.drawPath(arrow, fill=1, stroke=0)
        if caption != "附件输入":
            size = 18
            w = pdfmetrics.stringWidth(caption, "RoadSong", size) + 18
            mid = (y1 + y2) / 2
            c.setFillColor(HexColor("#FFFFFF"))
            c.rect(cx - w / 2, HEIGHT - mid - 12, w, 25, stroke=0, fill=1)
            label(caption, cx, mid + 7, "RoadSong", size, "#334155", center=True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    build_drawio()
    build_pdf()
