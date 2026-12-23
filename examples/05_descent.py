"""第 5 章：挪一点点看坡度，沿下坡方向走。学习率太小、合适、太大各走一遍；再估算逐个试探的代价。"""
import importlib
import time

import numpy as np
from common import load, main

from mini.train import build

line = importlib.import_module("04_fit_line")
loss = line.loss


def slope(f, x, nudge=1e-4):
    """x 挪动一点点，f 变化多少倍。"""
    return (f(x + nudge) - f(x - nudge)) / (2 * nudge)


def descend(w, b, rate, steps):
    """每一步都朝两个坡度的反方向挪。返回走过的路。"""
    path = [(w, b, loss(w, b))]
    for _ in range(steps):
        dw = slope(lambda v: loss(v, b), w)
        db = slope(lambda v: loss(w, v), b)
        w, b = w - rate * dw, b - rate * db
        path.append((w, b, loss(w, b)))
    return path


def cost_of_nudging():
    """小模型算一次损失要多久；若每个参数都试一次，走一步、走完 3000 步各要多久。"""
    model, _ = load()
    _, data, _ = build()
    x, y = data.batch(np.random.default_rng(0), 32)
    times = []
    for _ in range(9):
        began = time.perf_counter()
        model.forward(x).cross_entropy(y)
        times.append(time.perf_counter() - began)
    return sorted(times)[4], model.count()


def report():
    f = lambda w: loss(w, 1.0)  # noqa: E731
    print("固定 b=1，只看 w：")
    for w in (0, 0.5, 1, 2):
        print(f"  w={w:<4} 损失 {f(w):.4f}  坡度 {slope(f, w):+.3f}")
    print("从 w=0 b=0 出发，学习率 0.1：")
    path = descend(0.0, 0.0, 0.1, 500)
    for step in (0, 1, 2, 5, 10, 50, 200, 500):
        w, b, value = path[step]
        print(f"  第 {step:3d} 步  w={w:.3f}  b={b:.3f}  损失 {value:.4f}")
    print("走 20 步之后的损失：")
    for rate in (0.001, 0.01, 0.1, 0.2, 0.25):
        print(f"  学习率 {rate:<5}  {descend(0.0, 0.0, rate, 20)[-1][2]:.4f}")


def self_test():
    assert abs(slope(lambda x: x * x, 3.0) - 6) < 1e-6
    w, b, value = descend(0.0, 0.0, 0.1, 2000)[-1]
    ew, eb, _ = line.exact()
    assert abs(w - ew) < 1e-3 and abs(b - eb) < 1e-3
    assert descend(0.0, 0.0, 0.25, 20)[-1][2] > 5
    seconds, params = cost_of_nudging()
    assert params == 110976 and seconds < 1
    print("OK: 05 descent")


if __name__ == "__main__":
    main(report, self_test)
