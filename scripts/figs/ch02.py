import importlib

from draw import BLUE, CARD, HOT, ORANGE, SOFT, Fig, mix, BG

ngram = importlib.import_module("02_ngram")


def fig_window():
    f = Fig(720, 560, "往前看几个字，决定了能分清什么")
    text = "下雨了，出门要"
    for k, n in enumerate((3, 7)):
        y = 78 + k * 242
        f.text(28, y + 22, f"看前 {n} 个字", 20, bold=True)
        for i, ch in enumerate(text):
            visible = i >= len(text) - n
            f.rect(28 + i * 56, y + 38, 50, 54, ORANGE if visible else mix(BLUE, BG, 0.3), HOT if visible else "#d3d5da", 6)
            f.mid(53 + i * 56, y + 65, ch, 25, "#1d1d1f" if visible else "#a7a7ae", bold=visible)
        f.arrow((430, y + 65), (470, y + 65))
        f.mid(505, y + 65, "？", 30, HOT, bold=True)
        rows = list(ngram.next_probs(ngram.count(ngram.TRAIN, n), text[-n:]).items())
        f.bars(28, y + 106, rows, name_w=46, bar_w=430, step=34, size=20, top=1)
    f.save("02-window")
