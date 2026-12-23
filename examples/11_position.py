"""第 11 章：注意力本身不分先后；加上位置向量之后才分得清；旋转位置编码只看相对距离。"""
import importlib
import random

import numpy as np
from common import load, main

from mini.corpus import fruit_line

attention = importlib.import_module("10_attention").attention


def rotate(v, position, step=0.5):
    """把二维向量转动 position × step 弧度。"""
    a = position * step
    return np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)])


def fruit_score(model, tok, n=200):
    rng, right = random.Random(5), 0
    for _ in range(n):
        line = fruit_line(rng)
        at = line.index("吃了") + 2
        right += tok.vocab[model.next_probs([0] + tok.encode(line[:at])).argmax()] == line[at]
    return right / n


def report():
    model, tok = load()
    table = model.params["token"].data
    rng = np.random.default_rng(0)
    Q, K, V = (rng.normal(0, 0.3, (64, 64)) for _ in range(3))
    for text in ("小明有苹果，小红有香蕉。小红吃了", "小红有苹果，小明有香蕉。小红吃了"):
        out, _ = attention(table[tok.encode(text)], Q, K, V)
        print(f"{text}  →  最后一个字的结果 " + " ".join(f"{v:+.3f}" for v in out[-1][:4]))
    place = model.params["position"].data
    print("位置表的形状", place.shape)
    print(f"小模型在“谁吃了什么”上答对 {fruit_score(model, tok):.1%}")
    keep = place.copy()
    text = "小明有苹果，小红有香蕉。小红吃了"

    def looking_at():
        watch = []
        model.forward([0] + tok.encode(text), watch)
        row = watch[0][0, 0, -1]
        return "  ".join(f"第 {i} 个字“{text[i - 1]}” {row[i]:.1%}" for i in np.argsort(-row)[:3])
    before = looking_at()
    place[:] = 0
    print(f"把位置表清零之后，答对 {fruit_score(model, tok):.1%}")
    print("第 1 层第 1 个头在最后一个字上看哪里")
    print("    有位置：", before)
    print("    无位置：", looking_at())
    place[:] = keep
    q, k = np.array([2.0, 1.0]), np.array([1.0, 1.5])
    print("旋转之后的点积：")
    for a, b in ((3, 1), (7, 5), (30, 28), (3, 2), (3, 0)):
        print(f"    查询在第 {a:2d} 位，键在第 {b:2d} 位，相距 {a - b}：{rotate(q, a) @ rotate(k, b):+.3f}")


def self_test():
    q, k = np.array([2.0, 1.0]), np.array([1.0, 1.5])
    assert abs(rotate(q, 9) @ rotate(k, 4) - rotate(q, 105) @ rotate(k, 100)) < 1e-9
    assert abs(np.linalg.norm(rotate(q, 7)) - np.linalg.norm(q)) < 1e-12
    rng = np.random.default_rng(0)
    x = rng.normal(size=(5, 8))
    Q, K, V = (rng.normal(size=(8, 8)) for _ in range(3))
    a, _ = attention(x, Q, K, V)
    b, _ = attention(x[[2, 0, 3, 1, 4]], Q, K, V)
    assert np.allclose(a[-1], b[-1])
    print("OK: 11 position")


if __name__ == "__main__":
    main(report, self_test)
