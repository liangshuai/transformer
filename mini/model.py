"""小模型：一个完整的 Transformer，每个零件对应书里的一章。"""
import base64
import json

import numpy as np

from .autograd import Tensor

CONFIG = {"d": 64, "heads": 4, "layers": 2, "context": 32}


class MiniGPT:
    def __init__(self, vocab_size, d=64, heads=4, layers=2, context=32, seed=0):
        self.config = {"vocab": vocab_size, "d": d, "heads": heads, "layers": layers, "context": context}
        rng = np.random.default_rng(seed)

        def table(rows, cols, scale=0.02):
            return Tensor(rng.normal(0, scale, (rows, cols)))

        p = {"token": table(vocab_size, d), "position": table(context, d)}   # 第 8、11 章
        for i in range(layers):
            p[f"{i}.norm1"] = Tensor(np.ones(d))
            for name in ("q", "k", "v"):                                     # 第 10 章
                p[f"{i}.{name}"] = table(d, d, d ** -0.5)
            p[f"{i}.out"] = table(d, d, 0.02)                                # 第 12 章
            p[f"{i}.norm2"] = Tensor(np.ones(d))
            p[f"{i}.up"] = table(d, 4 * d, d ** -0.5)
            p[f"{i}.bias"] = Tensor(np.zeros(4 * d))
            p[f"{i}.down"] = table(4 * d, d, 0.02)
        p["norm"] = Tensor(np.ones(d))
        self.params = p

    def attention(self, x, i, watch=None):
        p, h = self.params, self.config["heads"]
        B, T, d = x.data.shape
        head = d // h

        def split(t):               # [B, T, d] → [B, h, T, d/h]：切成 h 个头
            return t.reshape(B, T, h, head).swap(1, 2)
        q, k, v = (split(x @ p[f"{i}.{n}"]) for n in ("q", "k", "v"))
        scores = (q @ k.swap(2, 3)) * Tensor(head ** -0.5)
        future = np.triu(np.full((T, T), -1e9, dtype=np.float32), 1)
        weights = (scores + Tensor(future)).softmax()
        if watch is not None:
            watch.append(weights.data)
        mixed = (weights @ v).swap(1, 2).reshape(B, T, d)
        return mixed @ p[f"{i}.out"]

    def feed_forward(self, x, i):
        p = self.params
        return (x @ p[f"{i}.up"] + p[f"{i}.bias"]).relu() @ p[f"{i}.down"]

    def forward(self, ids, watch=None):
        """ids：[B, T] 的编号。返回 [B, T, 词表大小] 的分数。"""
        p = self.params
        ids = np.atleast_2d(ids)
        x = p["token"].pick(ids) + p["position"].pick(np.arange(ids.shape[1]))
        for i in range(self.config["layers"]):
            x = x + self.attention(x.rms_norm() * p[f"{i}.norm1"], i, watch)
            x = x + self.feed_forward(x.rms_norm() * p[f"{i}.norm2"], i)
        x = x.rms_norm() * p["norm"]
        return x @ p["token"].swap(0, 1)

    # ---- 用起来 ----
    def next_probs(self, ids, temperature=1.0):
        """已有这些编号时，下一个 token 的概率。"""
        ids = ids[-self.config["context"]:]
        scores = self.forward(ids).data[0, -1] / temperature
        e = np.exp(scores - scores.max())
        return e / e.sum()

    def count(self):
        return sum(t.data.size for t in self.params.values())

    def save(self, path, vocab, **extra):
        """float16 存成文本，网页里的交互工具读的是同一个文件。"""
        doc = {"config": self.config, "vocab": vocab, **extra, "params": {
            name: {"shape": list(t.data.shape),
                   "data": base64.b64encode(t.data.astype("<f2").tobytes()).decode()}
            for name, t in self.params.items()}}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        c = doc["config"]
        model = cls(c["vocab"], c["d"], c["heads"], c["layers"], c["context"])
        for name, entry in doc["params"].items():
            raw = np.frombuffer(base64.b64decode(entry["data"]), "<f2")
            model.params[name] = Tensor(raw.reshape(entry["shape"]))
        return model, doc["vocab"]
