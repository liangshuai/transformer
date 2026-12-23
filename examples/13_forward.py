"""第 13 章：跟着“法国的首都是”走完小模型的每一步，记下形状；再逐项数清参数。"""
import numpy as np
from common import load, main, top


def walk(model, tok, text):
    """与 MiniGPT.forward 相同的计算，逐步打印形状，并在每一层之后提前读出答案。"""
    p = model.params
    ids = np.array([[0] + tok.encode(text)])

    def peek(x):
        scores = ((x.rms_norm() * p["norm"]) @ p["token"].swap(0, 1)).data[0, -1]
        e = np.exp(scores - scores.max())
        return "  ".join(f"{c} {v:.0%}" for c, v in top(e / e.sum(), tok.vocab, 3))

    print("编号", ids.tolist()[0])
    x = p["token"].pick(ids) + p["position"].pick(np.arange(ids.shape[1]))
    print("查表、加位置       ", x.data.shape[1:], "  此刻最看好：", peek(x))
    for i in range(model.config["layers"]):
        x = x + model.attention(x.rms_norm() * p[f"{i}.norm1"], i)
        print(f"第 {i + 1} 层注意力之后 ", x.data.shape[1:], "  此刻最看好：", peek(x))
        x = x + model.feed_forward(x.rms_norm() * p[f"{i}.norm2"], i)
        print(f"第 {i + 1} 层前馈之后   ", x.data.shape[1:], "  此刻最看好：", peek(x))
    scores = (x.rms_norm() * p["norm"]) @ p["token"].swap(0, 1)
    print("与每个字的向量做点积", scores.data.shape[1:])
    print("只用最后一行，softmax 之后得到", scores.data.shape[-1], "个概率")
    return scores.data[0, -1]


def count(model):
    p = {k: v.data.size for k, v in model.params.items()}
    parts = [("嵌入表", "153 × 64", p["token"]), ("位置表", "32 × 64", p["position"])]
    q = sum(p[f"0.{n}"] for n in ("q", "k", "v", "out"))
    f = sum(p[f"0.{n}"] for n in ("up", "bias", "down"))
    parts += [("注意力", "2 层 × 4 × 64 × 64", 2 * q), ("前馈网络", "2 层 × (2 × 64 × 256 + 256)", 2 * f),
              ("归一化", "5 处 × 64", sum(v for k, v in p.items() if "norm" in k))]
    return parts


def report():
    model, tok = load()
    walk(model, tok, "法国的首都是")
    print("参数")
    for name, how, size in count(model):
        print(f"    {name}  {how} = {size}")
    print("    合计", sum(size for *_, size in count(model)))


def self_test():
    model, tok = load()
    scores = walk(model, tok, "法国的首都是")
    assert np.allclose(scores, model.forward([0] + tok.encode("法国的首都是")).data[0, -1], atol=1e-4)
    assert sum(size for *_, size in count(model)) == model.count() == 110976
    print("OK: 13 forward")


if __name__ == "__main__":
    main(report, self_test)
