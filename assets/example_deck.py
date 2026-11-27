"""Minimal deck showing every pattern in deck_kit. Run: python3 example_deck.py <template.pptx> [out.pptx]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import deck_kit  # noqa: E402
from deck_kit import *  # noqa: E402,F401,F403

deck_kit.IMG = Path("/tmp/talk_deck_example_img")


def make_placeholder_images():
    """Stand-ins for downloaded pictures: a dark banner and a light 'screenshot'."""
    from PIL import Image, ImageDraw
    deck_kit.IMG.mkdir(exist_ok=True)
    w, h = 1800, 400
    banner = Image.new("RGB", (w, h))
    px = banner.load()
    for x in range(w):
        for y in range(h):
            px[x, y] = (int(20 + 40 * x / w), int(30 + 120 * y / h * x / w), int(60 + 160 * x / w))
    banner.save(deck_kit.IMG / "banner.jpg")
    shot = Image.new("RGB", (1200, 700), (245, 245, 245))
    d = ImageDraw.Draw(shot)
    for i in range(6):
        d.rectangle([60, 80 + i * 95, 60 + 900 - i * 110, 140 + i * 95], fill=(74, 127, 224))
    shot.save(deck_kit.IMG / "screenshot.png")


make_placeholder_images()
deck_kit.DECOR.append(("按改动半径集成", "banner.jpg", 5.35, 1.25, 0.5))
TEMPLATE_PATH = sys.argv[1] if len(sys.argv) > 1 else None  # the path the user gave
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/talk_deck_example.pptx"

prs = new_deck(TEMPLATE_PATH)
cover(prs, "TEAM · TOPIC", ["Efficient Full-Stack", "Inference Optimization", "with Less Tokens"], "Name  ·  Team")

divider(prs, "01", "Optimization Loop", "一句话说明本章要回答的问题")

# 1) row of cards + decorative band (DECOR matches the title prefix)
s = slide(prs, "01 · Integrate", "按改动半径集成，由轻到重",
          notes="讲者备注：页面只放结论，论证和出处写在这里。")
row_of_cards(s, [
    dict(tag="01", title="参数调优", lines=["环境变量 · 调优表"], color=TEAL),
    dict(tag="02", title="替换后端", lines=["接口不变"], color=TEAL),
    dict(tag="03", title="跨算子融合", lines=["改模型层"], color=TEAL),
], h=2.4, gap=0.3, title_size=18)
text(s, X0, TOP + 2.65, W0, 0.4, [("改动越大，后面的验证越严", {"size": 15, "color": GOLD, "bold": True, "align": PP_ALIGN.CENTER})])

# 2) pipeline + table
s = slide(prs, "02 · Tool", "流程一行，数据一张表", foot="脚注：数字来源、口径、N")
pipeline(s, TOP, ["采集", "对齐", "归因", "结论"])
table(s, TOP + 1.2, [3.0, 4.0, 4.53], ["层级", "工具", "回答的问题"], [
    ["L1 端到端", "Benchmark", "时间花在哪个阶段"],
    ["L2 算子", "Profiler", "哪个算子最慢"],
], row_h=0.7, size=15)

# 3) timeline diagram drawn with native shapes (t in [0, 10] maps onto width tw)
s = slide(prs, "02 · Diagram", "示意图用原生形状画：可编辑、字体一致")
tx0, tw = X0 + 1.6, W0 - 1.6
for i, (lane, blocks) in enumerate([("stream 0", [(0, 3.2, BLUE, "GEMM"), (3.2, 7.0, RED, "all_to_all")]),
                                    ("stream 2", [(0.5, 9.0, ORANGE, "all_gather")])]):
    y = TOP + 0.3 + i * 0.8
    text(s, X0, y, 1.5, 0.55, [(lane, {"size": 13, "color": BODY})], anchor=MSO_ANCHOR.MIDDLE)
    for t0, t1, col, lab in blocks:
        tl_block(s, t0, t1, y, 0.55, col, lab, tx0, tw, fg=WHITE, size=12)
caption(s, X0, TOP + 2.0, W0, "示意图，数字为虚构 —— 虚构的比例必须在页面上写明")

# 4) native chart
s = slide(prs, "03 · Data", "数据图用原生图表：可在 PowerPoint 里改数")
share_chart(s, X0, TOP, W0, 3.0, ["短会话", "长会话"],
            [("未缓存", [5, 69], RED), ("缓存", [10, 23], TEAL), ("输出", [85, 8], GOLD)])

# 5) picture with source caption
s = slide(prs, "04 · Image", "网上找的图：放进来，注明出处和许可")
yb = picture(s, "screenshot.png", X0, TOP, 6.0, panel=WHITE, pad=0.12)
caption(s, X0, yb + 0.08, 6.0, "图：<来源页面> · <许可，例如 CC BY 4.0>")

end_slide(prs)
prs.save(OUT)
print(OUT, len(prs.slides))
