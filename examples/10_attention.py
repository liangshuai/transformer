"""第 10 章：从字典取值到注意力。先用两维的数字手算，再看小模型里真实的一行注意力。"""
import random

import numpy as np
from common import load, main

from mini.corpus import fruit_line

PEOPLE = {"小明": [1.0, 0.0], "小红": [0.0, 1.0], "小刚": [-1.0, 0.0]}   # 键
FRUITS = {"小明": [10.0, 0.0], "小红": [0.0, 10.0], "小刚": [5.0, 5.0]}   # 值：（苹果味，香蕉味）


def softmax(scores):
    e = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)


def look_up(query):
    """按相似程度取值：打分 → 变成权重 → 加权求和。"""
    keys, values = np.array(list(PEOPLE.values())), np.array(list(FRUITS.values()))
    scores = keys @ np.array(query)
    weights = softmax(scores)
    return scores, weights, weights @ values


def attention(x, Q, K, V):
    """x 的每一行是一个字。返回同样行数的结果，以及每个字看各处的权重。"""
    T = len(x)
    q, k, v = x @ Q, x @ K, x @ V
    scores = q @ k.T / np.sqrt(k.shape[1])
    future = np.triu(np.ones((T, T), dtype=bool), 1)
    scores[future] = -1e9
    weights = softmax(scores)
    return weights @ v, weights


def report():
    def fmt(a, n=3):
        return "[" + " ".join(f"{v:.{n}f}" for v in a) + "]"
    for query in ([0, 1], [0, 4]):
        scores, weights, out = look_up(query)
        print(f"查询 {query}：分数 {fmt(scores, 1)}  权重 {fmt(weights)}  结果 {fmt(out, 2)}")
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4, 8))
    Q, K, V = (rng.normal(size=(8, 8)) for _ in range(3))
    out, weights = attention(x, Q, K, V)
    print("4 个字、每字 8 个数：输入", x.shape, " 权重", weights.shape, " 输出", out.shape)
    print("遮住后面之后的权重：")
    for row in weights:
        print("   ", " ".join(f"{w:.2f}" for w in row))
    for d in (4, 64, 1024):
        dots = (rng.normal(size=(4000, d)) * rng.normal(size=(4000, d))).sum(axis=1)
        print(f"{d:4d} 维随机向量的点积，常见大小约 {dots.std():5.1f}，除以根号 {d} 之后 {dots.std() / d ** 0.5:.1f}")
    model, tok = load()
    text = "小明有苹果，小红有香蕉。小明吃了"
    watch = []
    model.forward([0] + tok.encode(text), watch)
    row = watch[1][0, 2, -1]
    order = np.argsort(-row)[:3]
    print(f"小模型第 2 层第 3 个头，在“{text}”的最后一个字上：")
    print("   ", "  ".join(f"看第 {i} 个字“{text[i - 1]}” {row[i]:.1%}" for i in order))
    rng, right, wrong = random.Random(5), 0, 0
    for _ in range(300):
        line = fruit_line(rng)
        watch = []
        model.forward([0] + tok.encode(line[:16]), watch)
        first = line[12:14] == line[:2]             # 后半句问的是前一个人还是后一个人
        row = watch[1][0, 2, -1]
        right, wrong = right + row[4 if first else 10], wrong + row[10 if first else 4]
    print(f"300 道同类题目平均：看正确的水果 {right / 300:.0%}，看另一个水果 {wrong / 300:.0%}")


def self_test():
    _, weights, out = look_up([0, 4])
    assert abs(weights.sum() - 1) < 1e-12 and weights.argmax() == 1
    rng = np.random.default_rng(0)
    x = rng.normal(size=(5, 8))
    Q, K, V = (rng.normal(size=(8, 8)) for _ in range(3))
    before, weights = attention(x, Q, K, V)
    assert np.allclose(np.triu(weights, 1), 0) and np.allclose(weights.sum(axis=1), 1)
    x[4] += 1                      # 改动最后一个字，前面的结果不受影响
    after, _ = attention(x, Q, K, V)
    assert np.allclose(before[:4], after[:4]) and not np.allclose(before[4], after[4])
    print("OK: 10 attention")


if __name__ == "__main__":
    main(report, self_test)
