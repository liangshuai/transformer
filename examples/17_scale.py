"""第 17 章：用几个数估算任何一个模型的参数、显存和训练计算量；再在小模型上看规模与数据的影响。"""
import numpy as np
from common import main

from mini.corpus import make_lines
from mini.model import CONFIG, MiniGPT
from mini.train import BATCH, Adam, Data, build, learning_rate

# 词表、每个 token 的维数、层数、位置表行数。来源见正文。
MODELS = {"小模型": (153, 64, 2, 32), "GPT-2（最小的一款）": (50257, 768, 12, 1024), "GPT-3": (50257, 12288, 96, 2048)}


def count(vocab, d, layers, context):
    """嵌入表 + 位置表 + 每层的注意力 4d² 和前馈网络 8d²；归一化和偏置很少，略去。"""
    return vocab * d + context * d + layers * 12 * d * d


def train_flops(params, tokens):
    """往前算一次，每个参数约一次乘法、一次加法；往回算约是往前的两倍。"""
    return 6 * params * tokens


def short_run(d, lines, steps=400):
    tok, _, exam_data = build()
    model = MiniGPT(len(tok.vocab), **{**CONFIG, "d": d})
    data = Data(make_lines()[600:600 + lines], tok, CONFIG["context"])
    adam, rng = Adam(model.params), np.random.default_rng(1)
    for step in range(1, steps + 1):
        x, y = data.batch(rng, BATCH)
        model.forward(x).cross_entropy(y).backward()
        adam.step(learning_rate(step, steps))
    x, y = exam_data.batch(np.random.default_rng(2), 128)
    return model.count(), float(model.forward(x).cross_entropy(y).data)


def report():
    for name, shape in MODELS.items():
        n = count(*shape)
        print(f"{name}：约 {n:.3g} 个参数，每个 2 字节，共 {n * 2 / 1e9:.3g} GB")
    gpt3 = train_flops(175e9, 300e9)
    print(f"训练 GPT-3：6 × 1750 亿 × 3000 亿 = {gpt3:.2e} 次运算")
    print(f"训练小模型：6 × 110976 × 3072000 = {train_flops(110976, 3072000):.2e} 次运算，相差 {gpt3 / train_flops(110976, 3072000):.0e} 倍")
    speed = 4e14
    print(f"假设一块卡每秒有效完成 {speed:.0e} 次：1 块卡 {gpt3 / speed / 86400 / 365:.0f} 年，1000 块卡 {gpt3 / speed / 1000 / 86400:.0f} 天")
    print("都用 11400 句训练 400 步，改变模型大小：")
    for d in (8, 16, 32, 64):
        n, loss = short_run(d, 11400)
        print(f"    每字 {d:2d} 个数，{n:6d} 个参数：考试损失 {loss:.3f}")
    print("都用每字 64 个数的模型，改变训练文字：")
    for lines in (50, 200, 800, 11400):
        print(f"    {lines:5d} 句：考试损失 {short_run(64, lines)[1]:.3f}")


def self_test():
    assert abs(count(*MODELS["小模型"]) / 110976 - 1) < 0.01
    assert abs(count(*MODELS["GPT-3"]) / 175e9 - 1) < 0.01
    assert 3.1e23 < train_flops(175e9, 300e9) < 3.2e23
    print("OK: 17 scale")


if __name__ == "__main__":
    main(report, self_test)
