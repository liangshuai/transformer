from draw import ARROW, BLUE, CARD, GREEN, HOT, ORANGE, SOFT, Fig


def fig_graph():
    f = Fig(720, 620, "往前算值，往回算坡度", "x = 2，y = 2.1，w = 0.5，b = 1")
    steps = [("w × x", "1.0", "−0.2", "× x，即 × 2"), ("+ b", "2.0", "−0.2", "× 1"), ("− y", "−0.1", "−0.2", "× 1"), ("平方", "0.01", "1", "× 2e，即 × (−0.2)")]
    f.text(300, 112, "值", 18, SOFT, "middle", bold=True)
    f.text(455, 112, "坡度", 18, HOT, "middle", bold=True)
    for i, (name, value, grad, factor) in enumerate(steps):
        y = 128 + i * 118
        f.card(190, y, 160, 66, name, "= " + value, BLUE if i < 3 else GREEN, 21)
        f.card(410, y, 92, 66, grad, fill=ORANGE, size=22)
        if i < 3:
            f.arrow((270, y + 66), (270, y + 116))
            f.arrow((456, y + 118), (456, y + 69), stroke=HOT, width=2.5)
            f.text(470, y + 99, steps[i + 1][3], 18, HOT)
    f.card(36, 128, 96, 66, "w", "0.5", CARD, 21)
    f.arrow((132, 161), (188, 161))
    f.card(36, 246, 96, 66, "b", "1", CARD, 21)
    f.arrow((132, 279), (188, 279))
    f.card(600, 128, 92, 66, "−0.4", fill=ORANGE, size=22)
    f.arrow((502, 161), (597, 161), stroke=HOT, width=2.5)
    f.text(549, 150, "× 2", 18, HOT, "middle")
    f.text(646, 214, "w 的坡度", 17, SOFT, "middle")
    f.card(600, 246, 92, 66, "−0.2", fill=ORANGE, size=22)
    f.arrow((502, 279), (597, 279), stroke=HOT, width=2.5)
    f.text(549, 268, "× 1", 18, HOT, "middle")
    f.text(646, 332, "b 的坡度", 17, SOFT, "middle")
    f.text(270, 586, "往前：从上到下", 18, SOFT, "middle")
    f.text(456, 586, "往回：从下到上", 18, HOT, "middle")
    f.save("06-graph")
