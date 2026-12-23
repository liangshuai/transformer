import importlib

from common import load, top
from draw import CARD, INK, SOFT, Fig

s16 = importlib.import_module("16_sampling")


def fig_temperature():
    model, tok = load()
    p = model.next_probs([0] + tok.encode("小猫喜欢吃"))
    names = [c for c, _ in top(p, tok.vocab, 4)]
    f = Fig(720, 500, "同一组分数，不同的温度", "“小猫喜欢吃”之后")
    for k, t in enumerate((0.2, 0.5, 1.0, 2.0)):
        x0, y0 = 28 + (k % 2) * 342, 96 + (k // 2) * 196
        q = s16.reshape(p, t)
        f.rect(x0, y0, 322, 180, CARD)
        f.text(x0 + 16, y0 + 28, f"温度 {t:g}", 20, INK, bold=True)
        if t == 1:
            f.text(x0 + 306, y0 + 28, "模型原本的概率", 17, SOFT, "end")
        f.bars(x0 + 8, y0 + 40, [(c, float(q[tok.ids[c]])) for c in names], name_w=42, bar_w=196, step=33, size=19, top=1)
    f.save("16-temperature")
