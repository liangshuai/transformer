import importlib

from common import load
from draw import BLUE, CARD, GREEN, HOT, INK, LINE, ORANGE, SOFT, Fig, mix

i15 = importlib.import_module("15_inside")


def fig_heads():
    model, tok = load()
    f = Fig(720, 560, "关掉一个头，哪种能力受损")
    for j, name in enumerate(("国家→首都", "首都→国家", "天气→带什么", "谁吃了什么")):
        f.mid(258 + j * 124, 98, name, 18, SOFT)
    for layer in range(2):
        for head in range(4):
            keep = i15.silence(model, layer, head)
            got = i15.abilities(model, tok)
            model.params[f"{layer}.out"].data[:] = keep
            y = 122 + layer * 214 + head * 50
            f.text(178, y + 30, f"第 {layer + 1} 层　头 {head + 1}", 19, INK, "end")
            for j, v in enumerate(got):
                lost = 1 - v
                f.rect(198 + j * 124, y, 119, 45, mix("#f05a23", "#ffffff", min(1, lost * 1.05)) if lost > .005 else CARD, "#dfe1e5", 5, 1)
                f.mid(257 + j * 124, y + 23, f"{v:.0%}", 20, "#ffffff" if lost > .6 else INK, bold=lost > .3)
    f.save("15-heads")


def fig_path():
    f = Fig(720, 520, "两步接力")
    text = "小明有苹果，小红有香蕉。小红吃了"
    s, x0 = 41.5, 28
    y1, y2, y3 = 92, 262, 422
    mid = lambda i: x0 + (i + .5) * s  # noqa: E731
    for i, ch in enumerate(text):
        hot = i in (7, 13, 9) or i == 15
        f.rect(x0 + i * s, y1, s - 4, 48, ORANGE if i == 13 else GREEN if i == 9 else CARD, LINE, 5)
        f.mid(mid(i) - 2, y1 + 24, ch, 22, bold=hot)
        f.rect(x0 + i * s, y2, s - 4, 48, GREEN if i == 9 else ORANGE if i == 15 else CARD, LINE, 5)
        f.mid(mid(i) - 2, y2 + 24, ch, 22, bold=hot)
    f.arrow((mid(13), y1 + 50), (mid(13), 188), (mid(15) - 2, 188), (mid(15) - 2, y2 - 3), stroke=HOT, width=3)
    f.arrow((mid(7) - 2, y1 + 50), (mid(7) - 2, 206), (mid(9) - 2, 206), (mid(9) - 2, y2 - 3), stroke="#1c835f", width=3)
    f.text(28, 176, "第 1 层", 20, bold=True)
    f.text(mid(12) - 10, 176, "“是小红吃的”", 18, HOT, "end")
    f.text(mid(7) - 14, 232, "“香”记下：属于小红", 18, "#1c835f", "end")
    f.arrow((mid(9) - 2, y2 + 50), (mid(9) - 2, 366), (mid(15) - 2, 366), (mid(15) - 2, y3 - 3), stroke="#1c835f", width=3)
    f.text(28, 354, "第 2 层", 20, bold=True)
    f.text(mid(9) - 14, 354, "用“小红”去找，找到“香”", 18, "#1c835f", "end")
    f.card(mid(15) - 82, y3, 100, 58, "香", fill=GREEN, size=26)
    f.text(mid(15) - 98, y3 + 37, "下一个字", 19, SOFT, "end")
    f.save("15-path")
