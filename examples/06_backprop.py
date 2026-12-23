"""第 6 章：几十行的自动求导。每个数记住自己是怎么算出来的，再倒着走一遍，一次得到所有坡度。"""
import importlib

from common import main

line = importlib.import_module("04_fit_line")


class Value:
    def __init__(self, data, inputs=(), local=()):
        self.data = data          # 算出来的数
        self.inputs = inputs      # 由哪些 Value 算出来
        self.local = local        # 每个输入挪动 1，自己变多少
        self.grad = 0.0           # 自己挪动 1，最终结果变多少

    def __add__(self, other):
        return Value(self.data + other.data, (self, other), (1, 1))

    def __mul__(self, other):
        return Value(self.data * other.data, (self, other), (other.data, self.data))

    def backward(self):
        order, seen = [], set()

        def visit(v):
            if v not in seen:
                seen.add(v)
                for i in v.inputs:
                    visit(i)
                order.append(v)
        visit(self)               # 输入总排在用到它的结果前面
        self.grad = 1.0
        for v in reversed(order):
            for i, d in zip(v.inputs, v.local):
                i.grad += v.grad * d


def one_point(w, b, x, y):
    """(w·x + b − y)²，只有一个数据点的损失。"""
    product = w * x
    error = product + b + Value(-y)
    return product, error, error * error


def report():
    w, b, x = Value(0.5), Value(1.0), Value(2.0)
    product, error, result = one_point(w, b, x, 2.1)
    result.backward()
    print(f"往前算：w·x = {product.data}  误差 = {error.data:.2f}  损失 = {result.data:.4f}")
    print(f"往回算：误差 {error.grad:+.2f}  w·x {product.grad:+.2f}  w {w.grad:+.2f}  b {b.grad:+.2f}")
    nudge = 1e-4
    up = one_point(Value(0.5 + nudge), Value(1.0), Value(2.0), 2.1)[2].data
    down = one_point(Value(0.5 - nudge), Value(1.0), Value(2.0), 2.1)[2].data
    print(f"挪一点核对 w 的坡度：{(up - down) / (2 * nudge):+.2f}")
    a = Value(3.0)
    twice = a * a + a
    twice.backward()
    print(f"a = 3 时，a·a + a = {twice.data}，a 的坡度 {a.grad}；挪一点核对：{((3 + nudge) ** 2 + (3 + nudge) - (3 - nudge) ** 2 - (3 - nudge)) / (2 * nudge):.4f}")
    w, b = Value(0.0), Value(0.0)
    for step in range(501):
        total = Value(0.0)
        for px, py in zip(line.X, line.Y):
            total = total + one_point(w, b, Value(px), py)[2]
        total = total * Value(1 / len(line.X))
        w.grad = b.grad = 0.0
        total.backward()
        if step in (0, 10, 500):
            print(f"第 {step:3d} 步  w={w.data:.3f}  b={b.data:.3f}  损失 {total.data:.4f}  坡度 {w.grad:+.4f} {b.grad:+.4f}")
        w, b = Value(w.data - 0.1 * w.grad), Value(b.data - 0.1 * b.grad)


def self_test():
    a = Value(3.0)
    r = a * a + a                 # 同一个数用了三次，坡度要累加：2a + 1 = 7
    r.backward()
    assert r.data == 12 and a.grad == 7
    w, b = Value(0.5), Value(1.0)
    one_point(w, b, Value(2.0), 2.1)[2].backward()
    assert abs(w.grad - (-0.4)) < 1e-9 and abs(b.grad - (-0.2)) < 1e-9
    print("OK: 06 backprop")


if __name__ == "__main__":
    main(report, self_test)
