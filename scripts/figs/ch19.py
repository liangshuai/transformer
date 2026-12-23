import random

from draw import BG, BLUE, CARD, GREEN, HOT, INK, LINE, ORANGE, SOFT, Fig


def fig_kv():
    f = Fig(720, 440, "算过的不再算")
    n, s = 8, 34
    for k, (name, note) in enumerate((("每次从头算", f"共 {n * (n + 1) // 2} 格"), ("留下键和值", f"共 {n} 格"))):
        x0, y0 = 62 + k * 350, 126
        f.text(x0, 96, name, 21, bold=True)
        f.text(x0 + n * s, 96, note, 20, HOT, "end", bold=True)
        for i in range(n):
            f.mid(x0 - 18, y0 + (i + .5) * s, i + 1, 17, SOFT)
            for j in range(i + 1):
                fresh = k == 0 or j == i
                f.rect(x0 + j * s, y0 + i * s, s - 3, s - 3, "#f7a07f" if fresh else "#dfe3e8", "none", 4)
    f.text(44, 424, "纵向：第几步　横向：第几个字　橙色：这一步要算　灰色：直接取用", 17.5, SOFT)
    f.save("19-kv")


def fig_moe():
    f = Fig(720, 520, "混合专家：每个 token 只用其中几个")
    f.card(28, 74, 260, 56, "一个 token 的向量", size=20)
    f.arrow((288, 102), (396, 102))
    f.card(400, 74, 292, 56, "派工：选出 6 个专家", fill=BLUE, size=20)
    f.arrow((546, 130), (546, 164))
    rng = random.Random(6)
    chosen = set(rng.sample(range(384), 6))
    cols, s = 32, 20.6
    f.rect(28, 166, 664, 268, CARD)
    for i in range(384):
        x, y = 31 + (i % cols) * s, 176 + (i // cols) * 21
        f.rect(x, y, s - 4, 17, "#f05a23" if i in chosen else "#e3e6ea", "none", 3)
    f.text(28, 470, "384 个专家，橙色是这一次用到的 6 个", 19)
    f.card(440, 446, 252, 50, "＋ 1 个公共专家，结果相加", fill=GREEN, size=18, bold=False)
    f.save("19-moe")
