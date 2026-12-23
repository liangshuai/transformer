import importlib

from common import load
from draw import ARROW, BG, CARD, HOT, LINE, SOFT, Fig, mix

from mini.model import CONFIG, MiniGPT

v8 = importlib.import_module("08_vectors")


def tone(v, top=0.5):
    share = min(1, abs(v) / top)
    return mix("#f05a23" if v > 0 else "#6d839c", "#ffffff", share * 0.9)


def fig_lookup():
    model, tok = load()
    table = model.params["token"].data
    f = Fig(720, 470, "编号只用来找到那一行")
    f.text(196, 100, "嵌入表：153 行 × 64 列，都是可以训练的参数", 18, SOFT)
    rows = [("国", 40), ("…", None), ("法", 84), ("…", None), ("的", 96)]
    ys = {}
    for i, (ch, idx) in enumerate(rows):
        y = 122 + i * 48
        if idx is None:
            f.text(444, y + 28, "⋯", 24, SOFT, "middle")
            continue
        ys[ch] = y
        f.text(236, y + 28, f"第 {idx} 行", 17, SOFT, "end")
        for j in range(26):
            f.rect(248 + j * 16.6, y + 2, 15.2, 38, tone(table[idx][j]), "none", 2)
        f.text(692, y + 28, "…", 20, SOFT, "end")
    for i, ch in enumerate("法国的"):
        y = 122 + i * 96
        f.card(28, y, 48, 44, ch, size=23)
        f.card(92, y, 50, 44, tok.ids[ch], fill="#d5dee8", size=19)
        f.arrow((142, y + 22), (172, ys[ch] + 22), stroke=ARROW)
    f.rect(28, 384, 664, 62, CARD)
    f.mid(360, 415, "取出的三行拼成 3 行 64 列的数组，交给后面的计算", 20)
    f.save("08-lookup")


def fig_similar():
    model, tok = load()
    blank = MiniGPT(len(tok.vocab), **CONFIG)
    chars = "".join(c for _, c in v8.GROUPS)
    f = Fig(720, 452, "用法相同的字，数字会靠到一起")
    for k, (name, m) in enumerate((("训练前", blank), ("训练后", model))):
        x0, y0, s = 58 + k * 346, 128, 18.2
        table = m.params["token"].data
        f.text(x0, 88, name, 21, bold=True)
        for i, a in enumerate(chars):
            f.mid(x0 - 13, y0 + (i + .5) * s, a, 16, SOFT)
            f.mid(x0 + (i + .5) * s, y0 - 13, a, 16, SOFT)
            for j, b in enumerate(chars):
                sim = v8.cosine(table[tok.ids[a]], table[tok.ids[b]])
                f.rect(x0 + j * s, y0 + i * s, s - 1.4, s - 1.4, mix("#f05a23", "#ffffff", max(0, min(1, sim)) * 0.92), "none", 2)
    f.save("08-similar")
