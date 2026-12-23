import importlib

from draw import HOT, INK, SOFT, Fig

line = importlib.import_module("04_fit_line")


def fig_loss():
    f = Fig(720, 484, "损失把六根误差线变成一个数", "绿点是实测值，橙色竖线是误差")
    for k, (w, b) in enumerate(((1, 1), (0.5, 1.2))):
        x0, y0, pw, ph = 62 + k * 345, 396, 270, 250
        X, Y = lambda v: x0 + v / 3.3 * pw, lambda v: y0 - v / 4.3 * ph
        f.text(x0 - 30, 118, f"w = {w}，b = {b}", 21, bold=True)
        for t in (1, 2, 3, 4):
            f.line((x0, Y(t)), (x0 + pw, Y(t)), stroke="#dfe1e5", width=1)
            f.text(x0 - 9, Y(t) + 6, t, 16, SOFT, "end")
        f.line((x0, y0 - ph), (x0, y0), (x0 + pw, y0), width=1.5)
        f.line((X(0), Y(b)), (X(3.2), Y(line.predict(3.2, w, b))), stroke=INK, width=2.5)
        for x, y in zip(line.X, line.Y):
            f.line((X(x), Y(y)), (X(x), Y(line.predict(x, w, b))), stroke=HOT, width=4)
            f.dot(X(x), Y(y), 6.5, "#1c835f")
        for t in (1, 2, 3):
            f.mid(X(t), y0 + 18, t, 16, SOFT)
        f.text(x0 - 30, 458, f"损失 {line.loss(w, b):.4f}", 23, HOT, bold=True)
    f.save("04-loss")
