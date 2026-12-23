import importlib

from draw import ARROW, HOT, INK, SOFT, Fig

d = importlib.import_module("05_descent")


def fig_slope():
    f = Fig(720, 520, "坡越缓，步子越小", "固定 b = 1，学习率 0.1，从 w = 2 出发")
    x0, y0, pw, ph = 70, 455, 610, 350
    X, Y = lambda v: x0 + (v + 0.25) / 2.45 * pw, lambda v: y0 - v / 8.2 * ph
    loss = lambda w: d.loss(w, 1.0)  # noqa: E731
    for t in (2, 4, 6, 8):
        f.line((x0, Y(t)), (x0 + pw, Y(t)), stroke="#dfe1e5", width=1)
        f.text(x0 - 10, Y(t) + 6, t, 17, SOFT, "end")
    f.line((x0, y0 - ph), (x0, y0), (x0 + pw, y0), width=1.5)
    for t in (0, 0.5, 1, 1.5, 2):
        f.mid(X(t), y0 + 20, t, 17, SOFT)
    f.text(x0 + pw, y0 + 48, "w", 19, SOFT, "end")
    f.text(x0 + 10, y0 - ph + 16, "损失", 18, SOFT)
    pts = [-0.25 + i * 2.35 / 80 for i in range(81)]
    f.path("M" + "L".join(f"{X(w):.1f} {Y(loss(w)):.1f}" for w in pts), INK, 3)
    w, path = 2.0, [2.0]
    for _ in range(4):
        w -= 0.1 * d.slope(loss, w)
        path.append(w)
    for a, b in zip(path, path[1:]):
        f.arrow((X(a), Y(loss(a))), (X(b), Y(loss(b)) - 5), stroke=HOT, width=2.5)
    for i, w in enumerate(path):
        f.dot(X(w), Y(loss(w)), 8 if i == 0 else 6)
    s = d.slope(loss, 2.0)
    f.text(X(2) - 60, Y(loss(2)) + 4, f"w = 2，坡度 +{s:.1f}", 20, INK, "end", bold=True)
    f.text(X(2) - 60, Y(loss(2)) + 31, f"退 0.1 × {s:.1f} = {0.1 * s:.2f}", 18, SOFT, "end")
    f.text(X(path[1]) - 14, Y(loss(path[1])) - 46, f"w = {path[1]:.2f}，坡度 +{d.slope(loss, path[1]):.2f}", 18, SOFT, "end")
    f.save("05-slope")
