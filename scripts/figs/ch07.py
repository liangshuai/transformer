import importlib

import numpy as np

from draw import CARD, HOT, INK, LINE, SOFT, Fig

n7 = importlib.import_module("07_neurons")


def fig_fit():
    f = Fig(720, 640, "折点越多，贴得越近")
    cases = [("没有 if", 8, False), ("4 个神经元", 4, True), ("8 个神经元", 8, True), ("16 个神经元", 16, True)]
    for k, (name, n, bend) in enumerate(cases):
        x0, y0 = 28 + (k % 2) * 342, 70 + (k // 2) * 284
        guess, loss = n7.fit(n, bend)
        X, Y = lambda v: x0 + 16 + (v + 3) / 6 * 290, lambda v: y0 + 150 - v / 1.6 * 92
        f.rect(x0, y0, 322, 266, CARD)
        f.text(x0 + 16, y0 + 30, name, 20, bold=True)
        f.text(x0 + 306, y0 + 30, f"损失 {loss:.4f}", 18, SOFT, "end")
        xs = n7.X[:, 0]
        f.path("M" + "L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in zip(xs, n7.Y[:, 0])), "#a7a7ae", 5)
        f.path("M" + "L".join(f"{X(a):.1f} {Y(b):.1f}" for a, b in zip(xs, guess)), HOT, 2.8)
        second = np.abs(np.diff(guess, 2))
        for i in np.nonzero(second > 0.05)[0]:
            if bend and second[i] == second[max(0, i - 1):i + 2].max():
                f.dot(X(xs[i + 1]), Y(guess[i + 1]), 4.5, INK)
    f.save("07-fit")


def fig_hill():
    f = Fig(720, 560, "三条折线，拼出一座小山")
    relu = lambda v: max(0.0, v)  # noqa: E731
    lines = [("relu(x)", lambda x: relu(x), "#1c835f"), ("−2 · relu(x − 1)", lambda x: -2 * relu(x - 1), "#3a6ea5"), ("relu(x − 2)", lambda x: relu(x - 2), "#8a8f98")]
    x0, pw = 60, 620
    X = lambda v: x0 + (v + 1) / 4 * pw  # noqa: E731
    Y = lambda v: 216 - v * 46  # noqa: E731
    f.line((x0, Y(0)), (x0 + pw, Y(0)), stroke="#c5c8ce", width=1.2)
    xs = [-1 + i * .05 for i in range(81)]
    for name, fn, color in lines:
        pts = [(X(x), Y(fn(x))) for x in xs if -3.05 <= fn(x) <= 3.02]
        f.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts), color, 3.2)
    f.text(X(1.9) - 12, Y(2.2), "relu(x)", 19, "#1c835f", "end", bold=True)
    f.text(X(1.75) - 10, Y(-2), "−2 · relu(x − 1)", 19, "#3a6ea5", "end", bold=True)
    f.text(X(2.98), Y(-.45), "relu(x − 2)", 19, "#6c727c", "end", bold=True)
    Y2 = lambda v: 492 - v * 78  # noqa: E731
    f.text(28, 404, "加起来", 20, bold=True)
    f.line((x0, Y2(0)), (x0 + pw, Y2(0)), stroke="#c5c8ce", width=1.2)
    f.path("M" + "L".join(f"{X(x):.1f} {Y2(n7.hill(x)):.1f}" for x in xs), HOT, 4)
    for t in (0, 1, 2):
        f.dot(X(t), Y2(n7.hill(t)), 6, INK)
        f.line((X(t), Y(0) - 5), (X(t), Y2(n7.hill(t)) - 10), stroke="#c5c8ce", width=1.2, dash="4 5")
    for t in (-1, 0, 1, 2, 3):
        f.mid(X(t), 520, t, 17, SOFT)
    f.save("07-hill")
