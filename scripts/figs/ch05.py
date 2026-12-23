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


def fig_path():
    import math

    from draw import BG, mix
    f = Fig(720, 560, "走过的路", "从 w = 0、b = 0 出发，学习率 0.1，共 200 步")
    x0, y0, pw, ph = 70, 490, 610, 380
    lo_w, hi_w, lo_b, hi_b = -0.15, 1.05, -0.15, 1.6
    X, Y = lambda w: x0 + (w - lo_w) / (hi_w - lo_w) * pw, lambda b: y0 - (b - lo_b) / (hi_b - lo_b) * ph
    n, m = 48, 30
    for i in range(n):
        for j in range(m):
            w, b = lo_w + (i + .5) * (hi_w - lo_w) / n, lo_b + (j + .5) * (hi_b - lo_b) / m
            deep = max(0, 1 - math.log10(d.loss(w, b) / 0.0047) / 3)
            f.rect(x0 + i * pw / n, y0 - (j + 1) * ph / m, pw / n + .6, ph / m + .6, mix("#f0834f", "#ffffff", deep * .95), "none", 0)
    path = d.descend(0.0, 0.0, 0.1, 200)
    f.path("M" + "L".join(f"{X(w):.1f} {Y(b):.1f}" for w, b, _ in path), INK, 2.6)
    for step in (0, 1, 2, 5, 10, 20, 50, 200):
        w, b, _ = path[step]
        f.dot(X(w), Y(b), 5.5, INK)
    for step, dx, dy, anchor in ((0, 10, 24, "start"), (1, 12, 22, "start"), (10, 14, -8, "start"), (50, 14, -6, "start"), (200, -12, -14, "end")):
        w, b, _ = path[step]
        f.text(X(w) + dx, Y(b) + dy, f"第 {step} 步", 18, INK, anchor, bold=True)
    for t in (0, .25, .5, .75, 1):
        f.mid(X(t), y0 + 20, f"{t:g}", 17, SOFT)
    for t in (0, .5, 1, 1.5):
        f.text(x0 - 10, Y(t) + 6, f"{t:g}", 17, SOFT, "end")
    f.text(x0 + pw, y0 + 48, "w", 19, SOFT, "end")
    f.text(x0 - 30, y0 - ph - 8, "b", 19, SOFT)
    f.save("05-path")
