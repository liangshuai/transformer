"""第 14 章：一批文字是什么样子；训练记录；Adam 与普通梯度下降的对照；只给 40 句话会怎样。"""
import json

import numpy as np
from common import WEIGHTS, main

from mini.corpus import make_lines
from mini.model import CONFIG, MiniGPT
from mini.train import BATCH, STEPS, Adam, Data, build, learning_rate


class Plain:
    """第 5 章的梯度下降：所有参数用同一个学习率。"""

    def __init__(self, params):
        self.params = params

    def step(self, lr):
        for p in self.params.values():
            p.data = p.data - np.float32(lr) * p.grad


def run(tok, data, exam, optimizer, steps, lr, seed=1):
    model = MiniGPT(len(tok.vocab), **CONFIG)
    opt, rng = optimizer(model.params), np.random.default_rng(seed)
    for step in range(1, steps + 1):
        x, y = data.batch(rng, BATCH)
        loss = model.forward(x).cross_entropy(y)
        loss.backward()
        opt.step(lr(step))
    return float(loss.data), float(model.forward(exam[0]).cross_entropy(exam[1]).data)


def faulty(tok, data, exam, fault, steps=300):
    """故意弄错一处，看损失会怎样。返回第 1 步、最后一步的训练损失，以及正常考试时的损失。"""
    model = MiniGPT(len(tok.vocab), **CONFIG)
    adam, rng, losses = Adam(model.params), np.random.default_rng(1), []
    triu = np.triu
    for step in range(1, steps + 1):
        x, y = data.batch(rng, BATCH)
        if fault == "忘了错开一位":
            y = x
        if fault == "忘了挡住后面":
            np.triu = lambda a, k=0: np.zeros_like(a)
        try:
            loss = model.forward(x).cross_entropy(y)
        finally:
            np.triu = triu
        loss.backward()
        adam.step(0.3 if fault == "学习率 0.3" else learning_rate(step, steps))
        losses.append(float(loss.data))
    return losses[0], losses[-1], float(model.forward(exam[0]).cross_entropy(exam[1]).data)


def report():
    tok, data, exam_data = build()
    exam = exam_data.batch(np.random.default_rng(2), 128)
    x, y = data.batch(np.random.default_rng(1), BATCH)
    show = lambda ids: tok.decode(ids).replace("<结束>", "｜")  # noqa: E731
    print("输入", show(x[0][:14]), "……")
    print("答案", show(y[0][:14]), "……")
    chars = len(data.stream)
    print(f"一批 {x.size} 道题，{STEPS} 步共 {x.size * STEPS} 道；训练文字 {chars} 个 token，平均每个字读了 {x.size * STEPS / chars:.0f} 遍")
    history = json.loads((WEIGHTS / "history.json").read_text(encoding="utf-8"))
    print("步数  考试损失  “法国的首都是”之后")
    for s in history["snapshots"]:
        print(f"{s['step']:4d}  {s['exam_loss']:8.3f}  {s['text']['法国的首都是'].replace('<结束>', '｜')}")
    print("学习率：", "  ".join(f"第 {s} 步 {learning_rate(s, STEPS):.5f}" for s in (1, 50, 100, 1500, 3000)))
    print("各训练 300 步，考试损失：")
    for name, opt, lr in (("普通梯度下降，学习率 0.1", Plain, lambda s: 0.1), ("普通梯度下降，学习率 0.5", Plain, lambda s: 0.5),
                          ("Adam", Adam, lambda s: learning_rate(s, 300))):
        print(f"    {name}  {run(tok, data, exam, opt, 300, lr)[1]:.3f}")
    print("故意弄错一处，训练 300 步：")
    for fault in ("忘了错开一位", "忘了挡住后面", "学习率 0.3"):
        first, last, exam_loss = faulty(tok, data, exam, fault)
        print(f"    {fault}：训练损失 {first:.2f} → {last:.3f}，正常考试 {exam_loss:.2f}")
    few = Data(make_lines()[600:640], tok, CONFIG["context"])
    for steps in (100, 400):
        own, other = run(tok, few, exam, Adam, steps, lambda s: learning_rate(s, 400))
        print(f"只给 40 句话，训练 {steps} 步：训练损失 {own:.3f}，考试损失 {other:.3f}")


def self_test():
    tok, data, _ = build()
    x, y = data.batch(np.random.default_rng(1), 4)
    assert (x[:, 1:] == y[:, :-1]).all() and x.shape == (4, 32)
    assert learning_rate(1, 3000) < learning_rate(100, 3000) > learning_rate(3000, 3000)
    history = json.loads((WEIGHTS / "history.json").read_text(encoding="utf-8"))
    assert history["snapshots"][0]["exam_loss"] > 4.9 and history["snapshots"][-1]["exam_loss"] < 0.5
    print("OK: 14 training")


if __name__ == "__main__":
    main(report, self_test)
