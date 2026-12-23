"""自动求导：每个 Tensor 记住自己是由谁、用什么运算算出来的，
backward() 沿着这份记录倒着走一遍，算出每个参数的坡度（梯度）。

原理与第 6 章的单个数字版本相同，这里把数字换成 NumPy 数组。
"""
import numpy as np


def fit_shape(grad, shape):
    """NumPy 会把小数组自动复制成大数组再相加；倒着走时，把复制出来的份数加回去。"""
    while grad.ndim > len(shape):
        grad = grad.sum(axis=0)
    for axis, size in enumerate(shape):
        if size == 1 and grad.shape[axis] != 1:
            grad = grad.sum(axis=axis, keepdims=True)
    return grad


class Tensor:
    def __init__(self, data, parents=(), push=None):
        self.data = np.asarray(data, dtype=np.float32)
        self.parents = parents      # 由哪些 Tensor 算出来
        self.push = push            # 已知自己的梯度时，怎样算出各个 parent 的梯度
        self.grad = None

    # ---- 基本运算：每个运算写两件事，往前怎么算，往回怎么传 ----
    def __add__(self, other):
        return Tensor(self.data + other.data, (self, other), lambda g: (g, g))

    def __mul__(self, other):
        return Tensor(self.data * other.data, (self, other),
                      lambda g: (g * other.data, g * self.data))

    def __matmul__(self, other):
        return Tensor(self.data @ other.data, (self, other),
                      lambda g: (g @ other.data.swapaxes(-1, -2), self.data.swapaxes(-1, -2) @ g))

    def relu(self):
        return Tensor(np.maximum(self.data, 0), (self,), lambda g: (g * (self.data > 0),))

    def pick(self, ids):
        """按编号取行：第 8 章的“查表”。"""
        def push(g):
            full = np.zeros_like(self.data)
            np.add.at(full, ids, g)
            return (full,)
        return Tensor(self.data[ids], (self,), push)

    def reshape(self, *shape):
        return Tensor(self.data.reshape(shape), (self,), lambda g: (g.reshape(self.data.shape),))

    def swap(self, a, b):
        return Tensor(self.data.swapaxes(a, b), (self,), lambda g: (g.swapaxes(a, b),))

    def softmax(self):
        """对最后一维做 softmax。"""
        e = np.exp(self.data - self.data.max(axis=-1, keepdims=True))
        p = e / e.sum(axis=-1, keepdims=True)
        return Tensor(p, (self,), lambda g: (p * (g - (g * p).sum(axis=-1, keepdims=True)),))

    def rms_norm(self, eps=1e-5):
        """每一行除以自己的均方根，第 12 章。"""
        scale = np.sqrt((self.data ** 2).mean(axis=-1, keepdims=True) + eps)
        y = self.data / scale
        return Tensor(y, (self,), lambda g: ((g - y * (g * y).mean(axis=-1, keepdims=True)) / scale,))

    def cross_entropy(self, targets):
        """每一行是一组分数，targets 是正确答案的编号；返回平均损失，第 9 章。"""
        n = targets.size
        rows = self.data.reshape(n, -1)
        e = np.exp(rows - rows.max(axis=1, keepdims=True))
        p = e / e.sum(axis=1, keepdims=True)
        loss = -np.log(p[np.arange(n), targets.reshape(-1)] + 1e-12).mean()

        def push(g):
            d = p.copy()
            d[np.arange(n), targets.reshape(-1)] -= 1
            return ((g * d / n).reshape(self.data.shape),)
        return Tensor(loss, (self,), push)

    # ---- 倒着走一遍 ----
    def backward(self):
        order, seen = [], set()

        def visit(t):                       # 先排好顺序：parent 总在前面
            if id(t) not in seen:
                seen.add(id(t))
                for p in t.parents:
                    visit(p)
                order.append(t)
        visit(self)
        for t in order:
            t.grad = np.zeros_like(t.data)
        self.grad = np.ones_like(self.data)
        for t in reversed(order):
            if t.push:
                for parent, g in zip(t.parents, t.push(t.grad)):
                    parent.grad += fit_shape(g, parent.data.shape)
