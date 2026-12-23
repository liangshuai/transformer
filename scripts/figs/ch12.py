import json

from common import WEIGHTS
from draw import BLUE, CARD, GREEN, HOT, INK, ORANGE, SOFT, Fig


def fig_block():
    f = Fig(720, 640, "一层 Transformer")
    x = 170
    f.card(60, 70, 220, 54, "7 行 × 64 列", fill=CARD, size=20)
    f.line((x, 124), (x, 268))
    f.arrow((x, 304), (x, 494))
    f.arrow((x, 530), (x, 566))
    for y0, name, note, fill in ((142, "注意力，4 个头", "在字与字之间搬运信息", BLUE), (368, "前馈网络，256 个神经元", "对每个字单独加工", GREEN)):
        f.arrow((x, y0 + 14), (378, y0 + 14))
        f.card(380, y0 - 12, 300, 46, "归一化", fill=CARD, size=19)
        f.arrow((530, y0 + 34), (530, y0 + 52))
        f.card(380, y0 + 54, 300, 66, name, note, fill, 20)
        f.line((530, y0 + 120), (530, y0 + 144), (x + 22, y0 + 144))
        f.arrow((x + 40, y0 + 144), (x + 20, y0 + 144))
        f.dot(x, y0 + 144, 18, ORANGE, HOT)
        f.mid(x, y0 + 143, "+", 25, HOT, bold=True)
        f.text(x + 32, y0 + 172, "加回主干", 17, HOT)
    f.text(x - 16, 224, "主", 18, SOFT, "end")
    f.text(x - 16, 248, "干", 18, SOFT, "end")
    f.card(60, 568, 220, 54, "7 行 × 64 列", fill=CARD, size=20)
    f.text(300, 602, "形状不变，可以接着叠下一层", 18, SOFT)
    f.save("12-block")


def fig_layers():
    f = Fig(720, 440, "“……小红吃了”之后，答对的比例")
    x0, y0, pw, ph = 78, 372, 600, 280
    X, Y = lambda s: x0 + s / 3000 * pw, lambda v: y0 - v * ph
    for t in (0, .25, .5, .75, 1):
        f.line((x0, Y(t)), (x0 + pw, Y(t)), stroke="#dfe1e5", width=1)
        f.text(x0 - 10, Y(t) + 6, f"{t:.0%}", 17, SOFT, "end")
    for t in (0, 1000, 2000, 3000):
        f.mid(X(t), y0 + 20, t, 17, SOFT)
    f.text(x0 + pw, y0 + 50, "训练步数", 17, SOFT, "end")
    for file, color, name, at in (("history-one-layer.json", "#7d8894", "一层", (2650, .43)), ("history.json", "#f05a23", "两层", (2010, .9))):
        rows = json.loads((WEIGHTS / file).read_text(encoding="utf-8"))["fruit"]
        f.path("M" + "L".join(f"{X(s):.1f} {Y(v):.1f}" for s, v in rows), color, 3.5)
        f.text(X(at[0]), Y(at[1]), name, 21, HOT if name == "两层" else SOFT, "middle", bold=True)
    f.text(X(1300), Y(.36), "在两个水果之间猜", 18, SOFT, "middle")
    f.save("12-layers")
