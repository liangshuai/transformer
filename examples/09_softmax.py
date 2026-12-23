"""第 9 章：分数 → 概率 → 损失。再用最小的模型把第 2 章的统计表重新训练出来。"""
import importlib
import math

import numpy as np
from common import main

from mini.autograd import Tensor
from mini.corpus import FOODS
from mini.train import Adam, build

ngram = importlib.import_module("02_ngram")


def softmax(scores):
    powers = [math.exp(s) for s in scores]
    total = sum(powers)
    return [p / total for p in powers]


def cross_entropy(scores, answer):
    """答案的概率取对数，再取负。"""
    return -math.log(softmax(scores)[answer])


def neural_bigram(steps=1500):
    """只看前一个字：查一行数字，乘一个矩阵，得到每个字的分数。"""
    tok, data, _ = build()
    v, rng = len(tok.vocab), np.random.default_rng(0)
    p = {"look": Tensor(rng.normal(0, 0.1, (v, 32))), "score": Tensor(rng.normal(0, 0.1, (32, v)))}
    adam, losses = Adam(p), []
    for step in range(steps):
        x, y = data.batch(rng, 32)
        loss = (p["look"].pick(x) @ p["score"]).cross_entropy(y)
        loss.backward()
        adam.step(0.02 * (1 - step / steps) + 1e-4)
        losses.append(float(loss.data))

    def probs(char):
        row = p["look"].data[tok.ids[char]] @ p["score"].data
        return softmax([float(s) for s in row]), tok
    return probs, losses


def report():
    scores = [3.0, 1.0, 0.0, -1.0]
    names = ["鱼", "肉", "虾", "伞"]
    print("分数", scores)
    print("取指数", [round(math.exp(s), 2) for s in scores], "合计", round(sum(map(math.exp, scores)), 2))
    print("概率", [round(p, 3) for p in softmax(scores)])
    print("分数全部加 10 之后", [round(p, 3) for p in softmax([s + 10 for s in scores])])
    for i, name in enumerate(names):
        print(f"正确答案是“{name}”：概率 {softmax(scores)[i]:.3f}，损失 {cross_entropy(scores, i):.3f}")
    moved = scores
    for step in range(3):
        p = softmax(moved)
        print(f"正确答案是“肉”，第 {step} 步：分数", " ".join(f"{s:.2f}" for s in moved), f" 概率 {p[1]:.3f}  损失 {-math.log(p[1]):.3f}")
        moved = [s - (q - (i == 1)) for i, (s, q) in enumerate(zip(moved, p))]
    print("完全瞎猜，153 选 1：损失", f"{math.log(153):.3f}")
    times = FOODS["小猫"].values()
    best = sum(-t / 10 * math.log(t / 10) for t in times)
    print("“小猫喜欢吃”之后按 7:2:1 出现，最好的预测损失", f"{best:.3f}")
    table = ngram.count(ngram.TRAIN, 1)
    probs, losses = neural_bigram()
    print(f"最小的模型：损失 {losses[0]:.2f} → {np.mean(losses[-100:]):.2f}")
    for char, nexts in (("首", "都尔"), ("巴", "黎的托"), ("欢", "吃")):
        got, tok = probs(char)
        counted = ngram.next_probs(table, char)
        print(f"    “{char}”后面  " + "  ".join(f"{c}：数出来 {counted[c]:.1%}，训练出来 {got[tok.ids[c]]:.1%}" for c in nexts))


def self_test():
    p = softmax([1.0, 1.0])
    assert p == [0.5, 0.5] and abs(cross_entropy([0.0, 0.0], 0) - math.log(2)) < 1e-12
    probs, losses = neural_bigram(300)
    got, tok = probs("首")
    assert got[tok.ids["都"]] > 0.9 and losses[-1] < losses[0] - 2
    print("OK: 09 softmax")


if __name__ == "__main__":
    main(report, self_test)
