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
