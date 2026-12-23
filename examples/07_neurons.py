"""第 7 章：直线叠直线还是直线；中间加一个 if，折线就能贴近弯曲的形状。"""
import numpy as np
from common import main

from mini.autograd import Tensor
from mini.train import Adam


def target(x):
    """要模仿的形状：一条起伏的曲线（演示用）。"""
    return np.sin(2 * x) + 0.3 * x


X = np.linspace(-3, 3, 61).reshape(-1, 1)
Y = target(X)


def fit(neurons, bend=True, steps=3000, seed=1):
    """一层神经元：x → 乘加 → （bend 时）负数归零 → 乘加 → 预测。返回预测和损失。"""
    rng = np.random.default_rng(seed)
    tilt = rng.choice([-1, 1], neurons) * rng.uniform(0.5, 1.5, neurons)
    p = {"w1": Tensor(tilt[None]), "b1": Tensor(-tilt * np.linspace(-3, 2.5, neurons)),   # 折点先均匀铺开
         "w2": Tensor(rng.normal(0, 0.5, (neurons, 1))), "b2": Tensor(np.zeros(1))}
    adam, x = Adam(p), Tensor(X)
    for step in range(steps):
        hidden = x @ p["w1"] + p["b1"]
        if bend:
            hidden = hidden.relu()
        guess = hidden @ p["w2"] + p["b2"]
        error = guess + Tensor(-Y)
        loss = Tensor(np.ones((1, len(X))) / len(X)) @ (error * error)
        loss.backward()
        adam.step(0.02 * (1 - step / steps))
    return guess.data[:, 0], float(loss.data[0, 0])


def hill(x):
    """三个神经元手工拼出的一座小山：0 处开始上坡，1 处折返，2 处回到地面。"""
    relu = lambda v: max(0.0, v)  # noqa: E731
    return relu(x) - 2 * relu(x - 1) + relu(x - 2)


def report():
    points = (-1, 0, 0.5, 1, 1.5, 2, 3)
    print("x              ", "  ".join(f"{x:4}" for x in points))
    print("relu(x)        ", "  ".join(f"{max(0, x):4}" for x in points))
    print("−2·relu(x − 1) ", "  ".join(f"{-2 * max(0, x - 1) or 0:4}" for x in points))
    print("relu(x − 2)    ", "  ".join(f"{max(0, x - 2):4}" for x in points))
    print("三者相加       ", "  ".join(f"{hill(x):4}" for x in points))
    x = np.array([2.0, 1.0])
    A = np.array([[1.0, 0.5, -1.0], [2.0, -1.0, 0.0]])
    B = np.array([[1.0], [2.0], [0.5]])
    print("x @ A =", x @ A)
    print("(x @ A) @ B =", (x @ A) @ B, "；  先合并 A @ B =", (A @ B).tolist(), "，x @ (A @ B) =", x @ (A @ B))
    bent = np.maximum(x @ A, 0)
    print("负数归零之后再乘 B =", bent @ B)
    print("一条直线能做到的最小损失", f"{fit(8, bend=False)[1]:.4f}", "（8 个神经元，但没有 if）")
    for n in (4, 8, 16, 32):
        print(f"{n:3d} 个神经元，{3 * n + 1:3d} 个参数：损失 {fit(n)[1]:.4f}")


def self_test():
    rng = np.random.default_rng(0)
    x, A, B = rng.normal(size=5), rng.normal(size=(5, 4)), rng.normal(size=(4, 3))
    assert np.allclose((x @ A) @ B, x @ (A @ B))
    assert fit(16, steps=1500)[1] < 0.03 < fit(8, bend=False, steps=300)[1]
    print("OK: 07 neurons")


if __name__ == "__main__":
    main(report, self_test)
