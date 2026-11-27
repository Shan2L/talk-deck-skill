"""Dark AMD-template slide kit (python-pptx): palette, grid and drawing helpers.

Usage: from deck_kit import *; prs = new_deck(); s = slide(prs, "kicker", "title", notes=...); ...; prs.save(out)
Units are inches on a 13.33 x 7.5 slide. Text marks: **gold**, !!red!!, ~~teal~~.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# no default: the user names the template for every deck (new_deck(path) or DECK_TEMPLATE)
TEMPLATE = os.environ.get("DECK_TEMPLATE", "")
IMG = Path(os.environ.get("DECK_IMG", "img"))  # reassign deck_kit.IMG = Path(...) before band()/picture()

BLACK = RGBColor(0x00, 0x00, 0x00)
SURFACE = RGBColor(0x14, 0x14, 0x14)
SURFACE_HI = RGBColor(0x26, 0x26, 0x26)
HAIR = RGBColor(0x40, 0x40, 0x40)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY = RGBColor(0xD9, 0xD9, 0xD9)
MUTED = RGBColor(0x8C, 0x8C, 0x8C)
GOLD = RGBColor(0xC1, 0xA9, 0x68)
TEAL = RGBColor(0x00, 0xC2, 0xDE)
RED = RGBColor(0xED, 0x1C, 0x24)
# secondary colours for diagrams only (lanes, categories)
BLUE = RGBColor(0x4A, 0x7F, 0xE0)
PURPLE = RGBColor(0x9A, 0x6F, 0xD6)
GREY = RGBColor(0x55, 0x55, 0x55)
ORANGE = RGBColor(0xE0, 0x8A, 0x3C)
SLATE = RGBColor(0x6E, 0x8B, 0x8F)
DARK_RED = RGBColor(0x8A, 0x1F, 0x24)

X0, W0 = 0.9, 11.53
TOP = 2.0  # content starts here; leaves a clear band under the title

# template layouts: 0 cover, 7 content, 26 section divider, 30 closing
L_COVER, L_CONTENT, L_DIVIDER, L_END = 0, 7, 26, 30

# (title prefix, image, top, height, vertical focus): decorative strips added by slide()
DECOR: list[tuple[str, str, float, float, float]] = []

TOKEN = re.compile(r"(\*\*.*?\*\*|!!.*?!!|~~.*?~~)")

def _run(p, txt, size, color, bold):
    r = p.add_run()
    r.text = txt
    f = r.font
    f.name, f.size, f.bold = "Arial", Pt(size), bold
    f.color.rgb = color
    rpr = r._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rpr, qn("a:ea"))
    ea.set("typeface", "Microsoft YaHei")


def text(sl, x, y, w, h, paras, size=15, color=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=8, ls=1.25):
    """paras: str or (str, opts). Inline marks: **gold**, !!red!!, ~~teal~~."""
    tf = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(paras):
        s, o = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = o.get("align", align)
        p.space_after = Pt(o.get("space", space))
        p.line_spacing = o.get("ls", ls)
        sz, col, bd = o.get("size", size), o.get("color", color), o.get("bold", False)
        for seg in TOKEN.split(s):
            if not seg:
                continue
            mark = {"**": GOLD, "!!": RED, "~~": TEAL}.get(seg[:2]) if len(seg) > 4 and seg[:2] == seg[-2:] else None
            if mark:
                _run(p, seg[2:-2], sz, mark, True)
            else:
                _run(p, seg, sz, col, bd)


def rect(sl, x, y, w, h, fill=SURFACE, line=None):
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def arrow(sl, x1, y1, x2, y2, color=MUTED, w=1.5):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    t = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
    t.set("type", "triangle")
    return c


def card(sl, x, y, w, h, title=None, lines=(), color=GOLD, tag=None, big=None, big_size=40,
         title_size=19, body_size=15, align=PP_ALIGN.LEFT):
    rect(sl, x, y, w, h)
    if color is not None:
        rect(sl, x, y, w, 0.05, color)
    paras = []
    if tag:
        paras.append((tag, {"size": 11, "color": color or MUTED, "bold": True, "space": 10}))
    if big:
        paras.append((big, {"size": big_size, "color": color or GOLD, "bold": True, "space": 8, "ls": 1.0}))
    if title:
        paras.append((title, {"size": title_size, "color": WHITE, "bold": True, "space": 12}))
    paras += list(lines)
    text(sl, x + 0.32, y + 0.34, w - 0.64, h - 0.5, paras, size=body_size, align=align, space=8, ls=1.3)


def row_of_cards(sl, specs, y=TOP, h=3.4, gap=0.4, **kw):
    n = len(specs)
    w = (W0 - gap * (n - 1)) / n
    for i, sp in enumerate(specs):
        card(sl, X0 + i * (w + gap), y, w, h, **{**kw, **sp})
    return w


def table(sl, y, widths, header, rows, row_h=0.62, size=15):
    total = sum(widths)
    x = X0
    rect(sl, x, y, total, 0.5, SURFACE_HI)
    cx = x
    for hd, cw in zip(header, widths):
        text(sl, cx + 0.2, y, cw - 0.3, 0.5, [(hd, {"size": 12.5, "color": GOLD, "bold": True})], anchor=MSO_ANCHOR.MIDDLE)
        cx += cw
    ry = y + 0.5
    for r in rows:
        line = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(ry + row_h), Inches(x + total), Inches(ry + row_h))
        line.line.color.rgb = HAIR
        line.line.width = Pt(0.6)
        cx = x
        for j, (v, cw) in enumerate(zip(r, widths)):
            text(sl, cx + 0.2, ry, cw - 0.3, row_h, [(v, {"size": size, "color": WHITE if j == 0 else BODY, "bold": j == 0})],
                 anchor=MSO_ANCHOR.MIDDLE)
            cx += cw
        ry += row_h


def band(sl, name, y, h, x=None, w=None, focus=0.5):
    """Decorative strip: IMG/name at width w, centre-cropped vertically to height h."""
    from PIL import Image
    x = X0 if x is None else x
    w = W0 if w is None else w
    iw, ih = Image.open(IMG / name).size
    full = w * ih / iw
    pic = sl.shapes.add_picture(str(IMG / name), Inches(x), Inches(y), Inches(w), Inches(h))
    if full > h:
        cut = 1 - h / full
        pic.crop_top = cut * focus
        pic.crop_bottom = cut * (1 - focus)
    elif full < h:
        cut = 1 - (h * iw / ih) ** -1 * w
        pic.crop_left = cut / 2
        pic.crop_right = cut / 2
    return y + h


def picture(sl, name, x, y, w, panel=None, pad=0.0):
    """Place IMG/name at width w; optional solid panel behind it. Returns bottom y."""
    from PIL import Image
    iw, ih = Image.open(IMG / name).size
    h = (w - 2 * pad) * ih / iw
    if panel is not None:
        rect(sl, x, y, w, h + 2 * pad, panel)
    sl.shapes.add_picture(str(IMG / name), Inches(x + pad), Inches(y + pad), Inches(w - 2 * pad), Inches(h))
    return y + h + 2 * pad


def caption(sl, x, y, w, s):
    text(sl, x, y, w, 0.3, [(s, {"size": 10.5, "color": MUTED})])


def share_chart(sl, x, y, w, h, cats, series):
    """Native 100%-stacked horizontal bar chart; series = [(name, values, color)]."""
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
    cd = CategoryChartData()
    cd.categories = list(reversed(cats))
    for name, vals, _ in series:
        cd.add_series(name, list(reversed(vals)))
    ch = sl.shapes.add_chart(XL_CHART_TYPE.BAR_STACKED_100, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(14)
    ch.legend.font.color.rgb = BODY
    ch.value_axis.visible = False
    ch.value_axis.has_major_gridlines = False
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(16)
    ca.tick_labels.font.bold = True
    ca.tick_labels.font.color.rgb = WHITE
    ca.format.line.fill.background()
    plot = ch.plots[0]
    plot.gap_width = 45
    plot.overlap = 100
    for ser, (_, _, col) in zip(plot.series, series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
        dl = ser.data_labels
        dl.show_value = True
        dl.number_format = '0"%"'
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.CENTER
        dl.font.size = Pt(18)
        dl.font.bold = True
        dl.font.color.rgb = BLACK
    return ch


def _axis_style(ax, size=12, fmt=None, lo=None, hi=None, log=False, major=None, grid=True):
    ax.tick_labels.font.size = Pt(size)
    ax.tick_labels.font.color.rgb = BODY
    ax.format.line.color.rgb = HAIR
    ax.has_major_gridlines = grid
    if grid:
        ax.major_gridlines.format.line.color.rgb = SURFACE_HI
    if fmt:
        ax.tick_labels.number_format = fmt
        ax.tick_labels.number_format_is_linked = False
    if lo is not None:
        ax.minimum_scale = lo
    if hi is not None:
        ax.maximum_scale = hi
    if major is not None:
        ax.major_unit = major
    if log:
        scaling = ax._element.find(qn("c:scaling"))
        lb = etree.SubElement(scaling, qn("c:logBase"))
        lb.set("val", "10")
        scaling.remove(lb)
        scaling.insert(0, lb)


def trend_chart(sl, x, y, w, h, pts, labels, color, ylo, yhi, yfmt):
    """Log-scale XY trend; pts = [(year, value)], labels = {index: (text, position)}."""
    from pptx.chart.data import XyChartData
    from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE
    cd = XyChartData()
    ser_d = cd.add_series("s")
    for a, b in pts:
        ser_d.add_data_point(a, b)
    ch = sl.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_legend = False
    _axis_style(ch.category_axis, fmt="0", lo=2019, hi=2027, major=2, grid=False)
    _axis_style(ch.value_axis, fmt=yfmt, lo=ylo, hi=yhi, log=True)
    ser = ch.plots[0].series[0]
    ser.smooth = False
    ser.format.line.color.rgb = color
    ser.format.line.width = Pt(2)
    ser.marker.style = XL_MARKER_STYLE.CIRCLE
    ser.marker.size = 7
    ser.marker.format.fill.solid()
    ser.marker.format.fill.fore_color.rgb = color
    ser.marker.format.line.color.rgb = color
    for i, (txt, pos) in labels.items():
        dl = ser.points[i].data_label
        dl.has_text_frame = True
        dl.text_frame.text = txt
        dl.position = pos
        f = dl.text_frame.paragraphs[0].runs[0].font
        f.size = Pt(11)
        f.color.rgb = WHITE
    return ch


def tl_block(s, t0, t1, y, h, fill, label, tx0, tw, fg=BLACK, size=10):
    x, w = tx0 + t0 * tw / 10, (t1 - t0) * tw / 10
    rect(s, x, y, w, h, fill)
    if label:
        text(s, x, y, w, h, [(label, {"size": size, "color": fg, "bold": True, "align": PP_ALIGN.CENTER})],
             anchor=MSO_ANCHOR.MIDDLE, space=0, ls=1.0)


def _clear_placeholders(sl):
    for sh in list(sl.shapes):
        if sh.is_placeholder:
            sh._element.getparent().remove(sh._element)


def slide(prs, kicker, title, notes="", foot=None):
    sl = prs.slides.add_slide(prs.slide_layouts[7])
    _clear_placeholders(sl)
    text(sl, X0, 0.55, W0, 0.3, [(kicker.upper(), {"size": 11, "color": GOLD, "bold": True})])
    text(sl, X0, 0.88, W0, 0.7, [(title, {"size": 27, "color": WHITE, "bold": True, "ls": 1.1})])
    if foot:
        text(sl, X0, 6.45, 10.4, 0.4, [(foot, {"size": 13, "color": MUTED})])
    hits = [d for d in DECOR if title.startswith(d[0])]
    assert len(hits) <= 1, title
    for _, name, y, h, focus in hits:
        band(sl, name, y, h, focus=focus)
    if notes:
        sl.notes_slide.notes_text_frame.text = notes.strip()
    return sl


def divider(prs, num, en, zh):
    sl = prs.slides.add_slide(prs.slide_layouts[26])
    _clear_placeholders(sl)
    text(sl, X0, 2.3, 3, 0.9, [(num, {"size": 54, "color": GOLD, "bold": True})])
    rect(sl, X0, 3.35, 1.1, 0.04, GOLD)
    text(sl, X0, 3.6, 11, 0.9, [(en, {"size": 38, "color": WHITE, "bold": True})])
    text(sl, X0, 4.55, 11, 0.6, [(zh, {"size": 19, "color": BODY})])


def pipeline(sl, y, steps, color=TEAL, h=0.8):
    gap = 0.32
    bw = (W0 - gap * (len(steps) - 1)) / len(steps)
    for i, st in enumerate(steps):
        x = X0 + i * (bw + gap)
        rect(sl, x, y, bw, h)
        rect(sl, x, y + h - 0.04, bw, 0.04, color)
        text(sl, x, y, bw, h, [(st, {"size": 15, "color": WHITE, "bold": True, "align": PP_ALIGN.CENTER})], anchor=MSO_ANCHOR.MIDDLE)
        if i < len(steps) - 1:
            arrow(sl, x + bw + 0.04, y + h / 2, x + bw + gap - 0.04, y + h / 2, color, 1.5)


def new_deck(template=None):
    """Open the template and drop its sample slides (layouts stay)."""
    path = Path(template or TEMPLATE).expanduser()
    if not str(template or TEMPLATE) or not path.is_file():
        raise SystemExit(f"template not found: '{template or TEMPLATE}' (ask the user for the template path)")
    prs = Presentation(str(path))
    lst = prs.slides._sldIdLst
    for sid in list(lst):
        prs.part.drop_rel(sid.rId)
        lst.remove(sid)
    return prs


def cover(prs, kicker, title_lines, author, footnote=""):
    """Cover on the template's left artwork; last title line is gold."""
    s = prs.slides.add_slide(prs.slide_layouts[L_COVER])
    _clear_placeholders(s)
    text(s, 6.08, 1.8, 6.5, 0.35, [(kicker, {"size": 12, "color": GOLD, "bold": True})])
    n = len(title_lines)
    text(s, 6.08, 2.25, 6.5, 2.1, [(t, {"size": 34, "color": GOLD if i == n - 1 else WHITE, "bold": True, "space": 2})
                                   for i, t in enumerate(title_lines)])
    rect(s, 6.08, 4.6, 1.3, 0.04, GOLD)
    paras = [(author, {"size": 16, "color": WHITE, "bold": True})]
    if footnote:  # e.g. the company's distribution / classification line
        paras.append((footnote, {"size": 11.5, "color": MUTED}))
    text(s, 6.08, 4.85, 6.5, 0.9, paras)
    return s


def end_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[L_END])


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3 or sys.argv[1] != "--layouts":
        raise SystemExit("usage: deck_kit.py --layouts <template.pptx>")
    p = Presentation(sys.argv[2])
    print(f"slide size {p.slide_width / 914400:.2f} x {p.slide_height / 914400:.2f} in, {len(p.slides)} sample slides")
    from collections import Counter
    for i, lay in enumerate(p.slide_layouts):
        kinds = Counter(str(s.placeholder_format.type).split(".")[-1].split(" ")[0] for s in lay.placeholders)
        ph = ", ".join(k if n == 1 else f"{k}x{n}" for k, n in kinds.items())
        print(f"{i:3d}  {lay.name}  [{ph}]")
