"""第 16 章：从概率表里选一个字。温度、top-k、top-p，以及它们写出来的句子。"""
import random
from collections import Counter

import numpy as np
from common import load, main, top


def reshape(probs, temperature=1.0, top_k=0, top_p=1.0):
    """按温度调整概率，再去掉排在后面的候选，剩下的重新凑成 1。"""
    scores = np.log(np.maximum(probs, 1e-12)) / temperature
    p = np.exp(scores - scores.max())
    p /= p.sum()
    order = np.argsort(-p)
    if top_k:
        p[order[top_k:]] = 0
    before = np.cumsum(p[order]) - p[order]      # 排在自己前面的概率之和
    p[order[before >= top_p]] = 0
    return p / p.sum()


def write(model, tok, prompt, rng, limit=30, **how):
    ids = [0] + tok.encode(prompt)
    while len(ids) < limit:
        p = reshape(model.next_probs(ids), **how)
        ids.append(rng.choices(range(len(p)), p)[0])
        if ids[-1] == 0:
            break
    return tok.decode(ids[1:]).replace("<结束>", "｜")


def report():
    model, tok = load()
    p = model.next_probs([0] + tok.encode("小猫喜欢吃"))
    line = lambda q, n=4: "  ".join(f"{c} {v:.1%}" for c, v in top(q, tok.vocab, n) if v > 0)  # noqa: E731
    print("“小猫喜欢吃”之后")
    for t in (0.2, 0.5, 1.0, 2.0):
        print(f"    温度 {t}：", line(reshape(p, t)))
    print("    top-k = 2：", line(reshape(p, top_k=2)))
    print("    top-p = 0.9：", line(reshape(p, top_p=0.9)))
    q = model.next_probs([0] + tok.encode("法国的首都是"))
    print("    “法国的首都是”之后 top-p = 0.9：", line(reshape(q, top_p=0.9)))
    rng = random.Random(1)
    counts = Counter(tok.vocab[rng.choices(range(len(p)), p)[0]] for _ in range(1000))
    print("按原来的概率抽 1000 次：", dict(counts.most_common(4)))
    for t in (0.2, 1.0, 2.0, 3.0):
        rng = random.Random(4)
        print(f"温度 {t} 写三句：", " ".join(write(model, tok, "", rng, temperature=t) for _ in range(3)))
    rest = 1 - sum(v for _, v in top(p, tok.vocab, 3))
    print(f"前三名之外的 150 个字合计 {rest:.2%}；写 100 个字，一次都不抽到这种字的机会约 {(1 - rest) ** 100:.0%}")


def self_test():
    p = np.array([0.5, 0.3, 0.15, 0.05])
    assert np.allclose(reshape(p), p) and reshape(p, top_k=1)[0] == 1
    assert np.allclose(reshape(p, top_p=0.75), [0.625, 0.375, 0, 0])
    assert reshape(p, 0.1)[0] > 0.99 and reshape(p, 100)[0] < 0.27
    print("OK: 16 sampling")


if __name__ == "__main__":
    main(report, self_test)
