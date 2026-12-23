from draw import BLUE, CARD, GREEN, HOT, LINE, ORANGE, SOFT, Fig


def fig_bpe():
    f = Fig(720, 610, "BPE：反复合并最常相邻的一对")
    rounds = [
        ("开始：一个字一块", [list("首都在北方"), list("首都的冬天"), list("北方的首都")], None),
        ("第 1 次：首 + 都，出现 3 次", [["首都", "在", "北", "方"], ["首都", "的", "冬", "天"], ["北", "方", "的", "首都"]], "首都"),
        ("第 2 次：北 + 方，出现 2 次", [["首都", "在", "北方"], ["首都", "的", "冬", "天"], ["北方", "的", "首都"]], "北方"),
    ]
    for k, (name, lines, new) in enumerate(rounds):
        y = 72 + k * 142
        f.text(28, y + 22, name, 20, bold=True)
        x = 28
        for line in lines:
            for piece in line:
                w = 36 * len(piece) + 3
                fill = ORANGE if piece == new else GREEN if len(piece) > 1 else CARD
                f.rect(x, y + 40, w, 50, fill, HOT if piece == new else LINE, 6)
                f.mid(x + w / 2, y + 65, piece, 23, bold=len(piece) > 1)
                x += w + 5
            x += 16
        if k < 2:
            f.arrow((360, y + 102), (360, y + 134))
    f.rect(28, 506, 664, 82, CARD)
    f.text(48, 538, "留下来的规则", 19, bold=True)
    f.text(48, 570, "① 首 + 都 → 首都　　② 北 + 方 → 北方", 21)
    f.text(672, 538, "切分新文字时按这个顺序执行", 17, SOFT, "end")
    f.save("03-bpe")
