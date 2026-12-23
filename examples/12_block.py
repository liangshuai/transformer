"""第 12 章：一层里的其他零件各有什么用。去掉一个零件，用同样的步数重新训练，比较考试损失。"""
import json

import numpy as np
from common import WEIGHTS, load, main

from mini.autograd import Tensor
from mini.model import CONFIG, MiniGPT
from mini.train import Adam, build, learning_rate


class Variant(MiniGPT):
    """和小模型相同，但可以去掉某个零件。"""
    without = None

    def forward(self, ids, watch=None):
        p, off = self.params, self.without
        ids = np.atleast_2d(ids)
        x = p["token"].pick(ids) + p["position"].pick(np.arange(ids.shape[1]))

        def norm(x, name):
            return x if off == "归一化" else x.rms_norm() * p[name]

        for i in range(self.config["layers"]):
            y = self.attention(norm(x, f"{i}.norm1"), i, watch)
            x = y if off == "残差连接" else x + y
            if off != "前馈网络":
                y = self.feed_forward(norm(x, f"{i}.norm2"), i)
                x = y if off == "残差连接" else x + y
        return (x.rms_norm() * p["norm"]) @ p["token"].swap(0, 1)


def train_without(part, steps=300, **config):
    tok, data, exam_data = build()
    model = Variant(len(tok.vocab), **{**CONFIG, **config})
    model.without = part
    for name in list(model.params):               # 去掉的零件，参数也一起去掉
        if part == "前馈网络" and name[2:] in ("norm2", "up", "bias", "down") or part == "归一化" and ".norm" in name:
            del model.params[name]
    adam, rng = Adam(model.params), np.random.default_rng(1)
    for step in range(1, steps + 1):
        x, y = data.batch(rng, 32)
        model.forward(x).cross_entropy(y).backward()
        adam.step(learning_rate(step, steps))
    x, y = exam_data.batch(np.random.default_rng(2), 128)
    return float(model.forward(x).cross_entropy(y).data)


def report():
    model, tok = load()
    x = np.array([[3.0, -4.0, 0.0, 5.0]])
    print("归一化之前", x[0], "均方根", round(float(np.sqrt((x ** 2).mean())), 3))
    print("归一化之后", np.round(Tensor(x).rms_norm().data[0], 3), "，全部乘 100 再归一化", np.round(Tensor(x * 100).rms_norm().data[0], 3))
    print("relu(是小红 + 香蕉 − 1)：", "  ".join(f"{a}{b}→{max(0, a + b - 1)}" for a in (0, 1) for b in (0, 1)))
    d, h = CONFIG["d"], CONFIG["heads"]
    print(f"{d} 个数切成 {h} 个头，每个头 {d // h} 个")
    one_layer = {k[2:]: v.data.size for k, v in model.params.items() if k.startswith("0.")}
    print("一层的参数：注意力", sum(one_layer[k] for k in ("q", "k", "v", "out")),
          " 前馈网络", sum(one_layer[k] for k in ("up", "bias", "down")), " 归一化", one_layer["norm1"] + one_layer["norm2"])
    print("各训练 300 步之后的考试损失：")
    for name, part, config in (("完整的两层", None, {}), ("去掉前馈网络", "前馈网络", {}), ("去掉归一化", "归一化", {}),
                               ("去掉残差连接", "残差连接", {})):
        print(f"    {name}  {train_without(part, **config):.3f}")
    print("“……小红吃了”之后答对的比例（训练 3000 步的记录）")
    records = [dict(json.loads((WEIGHTS / f).read_text(encoding="utf-8"))["fruit"]) for f in ("history-one-layer.json", "history.json")]
    print("    步数  一层的模型  两层的模型")
    for step in (50, 500, 1000, 1500, 2000, 2200, 2500, 3000):
        print(f"    {step:4d}  {records[0][step]:9.1%}  {records[1][step]:9.1%}")


def self_test():
    x = Tensor(np.array([[3.0, -4.0, 0.0, 5.0]])).rms_norm().data
    assert abs((x ** 2).mean() - 1) < 1e-4
    ids = np.arange(8)[None]
    a, b = MiniGPT(20, d=16, heads=2, context=8), Variant(20, d=16, heads=2, context=8)
    assert np.allclose(a.forward(ids).data, b.forward(ids).data)
    print("OK: 12 block")


if __name__ == "__main__":
    main(report, self_test)
