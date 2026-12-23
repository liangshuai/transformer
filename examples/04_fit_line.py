"""第 4 章：一条带两个参数的直线。用损失衡量错得多离谱，再靠随机试探找更好的参数。

数据是小模型读一段文字所花的时间，在写书用的机器上测得（400 次取中位数），这里固定下来。
"""
import random

from common import main

X = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]     # 文字长度，单位：十个字
Y = [1.5, 1.8, 2.0, 2.1, 2.3, 2.7]     # 耗时，单位：0.1 毫秒


def predict(x, w, b):
    return w * x + b


def loss(w, b):
    """每个点的误差取平方，再求平均。"""
    total = 0
    for x, y in zip(X, Y):
        total += (predict(x, w, b) - y) ** 2
    return total / len(X)


def random_search(tries, seed=0):
    rng = random.Random(seed)
    best = (9.0, 0, 0)
    for _ in range(tries):
        w, b = rng.uniform(-3, 3), rng.uniform(-3, 3)
        best = min(best, (loss(w, b), w, b))
    return best


def exact():
    """这个小问题有现成的公式可以直接解出最优值，用来核对。"""
    n, mx, my = len(X), sum(X) / len(X), sum(Y) / len(Y)
    w = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / sum((x - mx) ** 2 for x in X)
    return w, my - w * mx, n


def report():
    for w, b in ((0, 0), (1, 1), (0.5, 1), (0.5, 1.2)):
        errors = " ".join(f"{predict(x, w, b) - y:+.2f}" for x, y in zip(X, Y))
        print(f"w={w:<4} b={b:<4} 各点误差 {errors}   损失 {loss(w, b):.4f}")
    for tries in (10, 100, 1000, 10000):
        best, w, b = random_search(tries)
        print(f"随机试 {tries:5d} 次：最好的是 w={w:.3f} b={b:.3f}，损失 {best:.4f}")
    w, b, _ = exact()
    print(f"最优值 w={w:.4f} b={b:.4f} 损失 {loss(w, b):.4f}")


def self_test():
    w, b, _ = exact()
    assert loss(w, b) < loss(w + 0.01, b) and loss(w, b) < loss(w, b - 0.01)
    assert random_search(1000)[0] >= loss(w, b)
    print("OK: 04 line")


if __name__ == "__main__":
    main(report, self_test)
