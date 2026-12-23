"""第 19 章：KV Cache 省掉重复计算；用更少的位数存参数；几个大模型每个 token 的缓存有多大。"""
import time

import numpy as np
from common import load, main

from mini.train import build, fruit_score


def norm(x, gain):
    return x / np.sqrt((x ** 2).mean(axis=-1, keepdims=True) + 1e-5) * gain


class Cached:
    """逐字计算的小模型：每层把算过的键和值留下来，新来的字只算自己。"""

    def __init__(self, model):
        self.p = {k: t.data for k, t in model.params.items()}
        self.h, self.layers = model.config["heads"], model.config["layers"]
        self.keys = [[] for _ in range(self.layers)]
        self.values = [[] for _ in range(self.layers)]
        self.rows = 0                       # 一共算过多少个字的向量

    def step(self, token):
        """读入一个 token，返回下一个字的分数。"""
        p, h = self.p, self.h
        x = p["token"][token] + p["position"][len(self.keys[0])]
        self.rows += 1
        for i in range(self.layers):
            y = norm(x, p[f"{i}.norm1"])
            q, k, v = (np.reshape(y @ p[f"{i}.{n}"], (h, -1)) for n in ("q", "k", "v"))
            self.keys[i].append(k)
            self.values[i].append(v)
            K, V = np.stack(self.keys[i], 1), np.stack(self.values[i], 1)      # [头, 已有的字数, 16]
            s = np.einsum("hd,htd->ht", q, K) / np.sqrt(q.shape[1])
            w = np.exp(s - s.max(axis=1, keepdims=True))
            w /= w.sum(axis=1, keepdims=True)
            x = x + np.einsum("ht,htd->hd", w, V).reshape(-1) @ p[f"{i}.out"]
            y = norm(x, p[f"{i}.norm2"])
            x = x + np.maximum(y @ p[f"{i}.up"] + p[f"{i}.bias"], 0) @ p[f"{i}.down"]
        return norm(x, p["norm"]) @ p["token"].T


def squeeze(model, bits):
    """每个矩阵的每一行共用一个比例，数值取整到 2^(bits-1)-1 档以内。返回存下来需要的字节数。"""
    top, size = 2 ** (bits - 1) - 1, 0
    for name, t in model.params.items():
        if t.data.ndim == 1:                # 归一化和偏置很少，保持 16 位
            size += t.data.size * 2
            continue
        scale = np.abs(t.data).max(axis=1, keepdims=True) / top
        t.data = (np.round(t.data / scale) * scale).astype(np.float32)
        size += t.data.size * bits / 8 + len(scale) * 2
    return size


def report():
    model, tok = load()
    ids = [0] + tok.encode("小明有苹果，小红有香蕉。小红吃了香蕉。小")
    ids = (ids * 2)[:32]
    cached = Cached(model)
    worst, again = 0.0, 0
    for n in range(1, len(ids) + 1):
        a, b = model.forward(ids[:n]).data[0, -1], cached.step(ids[n - 1])
        worst, again = max(worst, float(np.abs(a - b).max())), again + n
    print(f"逐字读完 {len(ids)} 个字：每次从头算，共算 {again} 个字的向量；留下键和值，只算 {cached.rows} 个")
    print(f"两种算法的分数最多相差 {worst:.5f}")
    print(f"按同样的方法写 1000 个字：{1000 * 1001 // 2} 对 1000")
    _, _, exam_data = build()
    x, y = exam_data.batch(np.random.default_rng(2), 128)
    print("用更少的位数存参数")
    for bits in (16, 8, 6, 4, 3, 2):
        model, tok = load()
        size = model.count() * 2 if bits == 16 else squeeze(model, bits)
        loss = float(model.forward(x).cross_entropy(y).data)
        print(f"    {bits:2d} 位：{size / 1024:6.1f} KB，考试损失 {loss:.3f}，“谁吃了什么”答对 {fruit_score(model, tok):.0%}")
    print("每个 token 要留下多少键和值（每个数 2 字节）")
    for name, layers, heads, dim in (("小模型", 2, 4, 16), ("GPT-3", 96, 96, 128), ("Qwen3.5-0.8B 的全注意力层", 6, 2, 256)):
        size = layers * heads * dim * 2 * 2
        print(f"    {name}：{layers} 层 × {heads} 头 × {dim} × 2 份 × 2 字节 = {size:,} 字节")
    print(f"    GPT-3 写满 2048 个 token：{96 * 96 * 128 * 4 * 2048 / 1e9:.1f} GB")


def self_test():
    model, tok = load()
    ids, cached = [0] + tok.encode("法国的首都是"), None
    cached = Cached(model)
    for t in ids:
        last = cached.step(t)
    assert np.allclose(last, model.forward(ids).data[0, -1], atol=1e-3)
    size = squeeze(model, 8)
    assert size < 120_000 and fruit_score(model, tok) > 0.95
    print("OK: 19 faster")


if __name__ == "__main__":
    main(report, self_test)
