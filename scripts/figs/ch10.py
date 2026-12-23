import importlib

from draw import BG, BLUE, CARD, GREEN, HOT, ORANGE, SOFT, Fig, mix

a10 = importlib.import_module("10_attention")


def fig_lookup():
    scores, weights, out = a10.look_up([0, 4])
    f = Fig(720, 470, "软的字典：按相似程度混合取值")
    f.card(28, 76, 150, 58, "查询 (0, 4)", fill=ORANGE, size=20)
    heads = [("键", 103), ("点积", 262), ("softmax 权重", 408), ("值", 612)]
    for name, x in heads:
        f.text(x, 172, name, 18, SOFT, "middle", bold=True)
    fmt = lambda v: "(" + ", ".join(f"{x:g}".replace("-", "−") for x in v) + ")"  # noqa: E731
    for i, who in enumerate(a10.PEOPLE):
        y = 186 + i * 62
        on = weights[i] > .5
        f.card(28, y, 150, 50, f"{who} {fmt(a10.PEOPLE[who])}", size=18, bold=on)
        f.arrow((178, y + 25), (224, y + 25))
        f.mid(262, y + 25, f"{scores[i]:g}", 22, HOT if on else SOFT, bold=on)
        f.arrow((296, y + 25), (330, y + 25))
        f.rect(338, y + 12, 140, 26, mix(BLUE, BG, .45), "none", 3)
        f.rect(338, y + 12, max(3, 140 * weights[i]), 26, "#f05a23" if on else "#a6b4c4", "none", 3)
        f.text(488, y + 32, f"{weights[i]:.3f}", 18, SOFT)
        f.card(552, y, 140, 50, fmt(a10.FRUITS[who]), fill=GREEN if on else CARD, size=19, bold=on)
    f.line((622, 366), (622, 384), (360, 384))
    f.line((408, 366), (408, 384))
    f.arrow((360, 384), (360, 402))
    f.card(150, 404, 420, 50, f"加权求和 = ({out[0]:.2f}, {out[1]:.2f})，几乎全是香蕉", fill=GREEN, size=20)
    f.save("10-lookup")
