import importlib
import math

from draw import HOT, INK, SOFT, Fig

s9 = importlib.import_module("09_softmax")


def fig_loss():
    f = Fig(720, 480, "越是笃定地答错，罚得越重")
    x0, y0, pw, ph = 66, 412, 620, 330
    X, Y = lambda p: x0 + p * pw, lambda v: y0 - v / 5.2 * ph
    for t in (1, 2, 3, 4, 5):
        f.line((x0, Y(t)), (x0 + pw, Y(t)), stroke="#dfe1e5", width=1)
        f.text(x0 - 10, Y(t) + 6, t, 17, SOFT, "end")
    f.line((x0, y0 - ph), (x0, y0), (x0 + pw, y0), width=1.5)
    for t in (0, .25, .5, .75, 1):
        f.mid(X(t), y0 + 20, f"{t:.0%}", 17, SOFT)
    f.text(x0 + pw, y0 + 52, "正确答案得到的概率", 18, SOFT, "end")
    f.text(x0 + 10, y0 - ph + 8, "损失", 18, SOFT)
    pts = [0.0056 * (1 / 0.0056) ** (i / 120) for i in range(121)]
    f.path("M" + "L".join(f"{X(p):.1f} {Y(-math.log(p)):.1f}" for p in pts), INK, 3)
    scores = [3.0, 1.0, 0.0, -1.0]
    for i, (name, dx, dy) in enumerate((("鱼", 30, -48), ("肉", 16, 0), ("虾", 16, 2), ("伞", 16, 2))):
        p = s9.softmax(scores)[i]
        f.dot(X(p), Y(-math.log(p)), 7)
        f.text(X(p) + dx, Y(-math.log(p)) + dy + 5, f"{name}　概率 {p:.1%}，损失 {-math.log(p):.3f}", 19, INK, "end" if name == "鱼" else "start")
    f.save("09-loss")
