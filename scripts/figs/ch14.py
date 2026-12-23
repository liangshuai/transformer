import json

from common import WEIGHTS
from draw import ARROW, CARD, GREEN, HOT, INK, LINE, ORANGE, SOFT, Fig

HISTORY = json.loads((WEIGHTS / "history.json").read_text(encoding="utf-8"))


def fig_batch():
    f = Fig(720, 380, "错开一位，题目和答案就都有了")
    text = "｜越南的首都是哪里"
    f.text(28, 128, "输入", 20, bold=True)
    f.text(28, 268, "答案", 20, bold=True)
    for i in range(len(text) - 1):
        x = 92 + i * 75
        f.rect(x, 90, 60, 60, CARD)
        f.mid(x + 30, 120, text[i], 26)
        f.arrow((x + 30, 152), (x + 30, 226), stroke=HOT, width=2.5)
        f.rect(x, 230, 60, 60, ORANGE)
        f.mid(x + 30, 260, text[i + 1], 26, bold=True)
    f.text(28, 338, "“首”那一格的题目是：看到“｜越南的首”，下一个字是什么？", 19, SOFT)
    f.save("14-batch")


def fig_curve():
    f = Fig(720, 640, "平均损失早就平了，能力后来才出现")
    x0, pw = 78, 612
    X = lambda s: x0 + s / 3000 * pw  # noqa: E731
    f.rect(X(1800), 92, X(2250) - X(1800), 478, ORANGE, "none", 0)
    for top, name, rows, high, ticks, fmt in (
            (100, "训练损失", HISTORY["curve"], 5.2, (0, 1, 2, 3, 4, 5), "{}"),
            (366, "“谁吃了什么”答对的比例", HISTORY["fruit"], 1.05, (0, .5, 1), "{:.0%}")):
        ph = 204
        Y = lambda v: top + ph - v / high * ph  # noqa: E731,B023
        for t in ticks:
            f.line((x0, Y(t)), (x0 + pw, Y(t)), stroke="#d5d8dd", width=1)
            f.text(x0 - 10, Y(t) + 6, fmt.format(t), 17, SOFT, "end")
        f.path("M" + "L".join(f"{X(s):.1f} {Y(v):.1f}" for s, v in rows), INK if high > 2 else "#f05a23", 2.6)
        f.text(x0 + (230 if high > 2 else 12), top + (26 if high > 2 else 40), name, 20, INK if high > 2 else HOT, bold=True)
    for t in (0, 1000, 2000, 3000):
        f.mid(X(t), 590, t, 17, SOFT)
    f.text(x0 + pw, 622, "训练步数", 17, SOFT, "end")
    f.save("14-curve")
