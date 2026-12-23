"""第 8 章：每个字对应一行 64 个数。看训练前后，哪些字的数字彼此接近。"""
import numpy as np
from common import load, main

from mini.model import CONFIG, MiniGPT

GROUPS = [("国名第一个字", "法德英韩泰"), ("水果第一个字", "苹香葡桃草"), ("人名第二个字", "明红刚丽华军")]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cosine(a, b):
    """点积除以两者的长度：只看方向，不看大小。1 是同向，0 是互不相干，-1 是反向。"""
    return dot(a, b) / (dot(a, a) ** 0.5 * dot(b, b) ** 0.5)


def nearest(model, tok, char, n=5):
    table = model.params["token"].data
    me = tok.ids[char]
    scores = [(cosine(table[me], table[i]), tok.vocab[i]) for i in range(3, len(tok.vocab)) if i != me]
    return sorted(scores, reverse=True)[:n]


def inside_outside(model, tok):
    """同组的字两两相似度的平均，与不同组之间的平均。"""
    table = model.params["token"].data
    groups = [[table[tok.ids[c]] for c in chars] for _, chars in GROUPS]
    same = [cosine(a, b) for g in groups for i, a in enumerate(g) for b in g[i + 1:]]
    cross = [cosine(a, b) for i, g in enumerate(groups) for h in groups[i + 1:] for a in g for b in h]
    return float(np.mean(same)), float(np.mean(cross))


def report():
    model, tok = load()
    blank = MiniGPT(len(tok.vocab), **CONFIG)
    print("“法”的编号", tok.ids["法"], "，表的形状", model.params["token"].data.shape)
    print("“法”那一行的前 6 个数：", " ".join(f"{v:.2f}" for v in model.params["token"].data[tok.ids["法"]][:6]))
    print("手算：(3, 1)·(2, 2) =", dot((3, 1), (2, 2)), "  (3, 1)·(-1, 3) =", dot((3, 1), (-1, 3)),
          "  (3, 1)·(-3, -1) =", dot((3, 1), (-3, -1)))
    print("余弦：", f"{cosine((3, 1), (2, 2)):.2f}", f"{cosine((3, 1), (-1, 3)):.2f}", f"{cosine((3, 1), (-3, -1)):.2f}")
    print("训练之后，与它方向最接近的字：")
    for char in "法明苹雨":
        print(f"    {char}：", "  ".join(f"{c} {s:.2f}" for s, c in nearest(model, tok, char)))
    for name, m in (("训练前", blank), ("训练后", model)):
        same, cross = inside_outside(m, tok)
        print(f"{name}：同组平均 {same:+.2f}，不同组平均 {cross:+.2f}")


def self_test():
    assert dot((3, 1), (-1, 3)) == 0 and abs(cosine((3, 1), (6, 2)) - 1) < 1e-9
    model, tok = load()
    same, cross = inside_outside(model, tok)
    assert same > cross + 0.1
    print("OK: 08 vectors")


if __name__ == "__main__":
    main(report, self_test)
