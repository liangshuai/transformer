"""把小模型从随机数训练到会说话。

用法：
    python3 -m mini.train              # 训练，约两分钟，写出 mini/weights/ 下的文件
    python3 -m mini.train --one-layer  # 只用一层，训练记录写到 history-one-layer.json，第 12 章拿来对照
    python3 -m mini.train --self-test  # 只核对梯度和前几十步，约十秒
"""
import argparse
import json
import pathlib
import random
import time
from collections import Counter

import numpy as np

from .autograd import Tensor
from .corpus import fruit_line, make_lines
from .model import CONFIG, MiniGPT
from .tokenizer import CharTokenizer

WEIGHTS = pathlib.Path(__file__).resolve().parent / "weights"
STEPS, BATCH, PEAK_LR = 3000, 32, 3e-3
SNAPSHOTS = [0, 10, 50, 100, 200, 300, 500, 1000, 2000, 3000]
PROMPTS = ["法国的首都是", "巴黎是", "小猫喜欢吃", "下雨了，出门要", "小明有苹果，小红有香蕉。小红吃了"]


class Data:
    """把所有句子的编号首尾相接，句与句之间放一个<结束>；取样时从某个句首开始截一段。"""

    def __init__(self, lines, tok, context):
        stream, self.starts = [0], []
        for line in lines:
            self.starts.append(len(stream) - 1)
            stream += tok.encode(line) + [0]
        self.stream, self.window = np.array(stream), context + 1
        self.starts = np.array([s for s in self.starts if s + self.window <= len(stream)])

    def batch(self, rng, size):
        at = self.starts[rng.integers(len(self.starts), size=size)]
        chunk = self.stream[at[:, None] + np.arange(self.window)]
        return chunk[:, :-1], chunk[:, 1:]          # 输入，以及往后错一位的答案


class Adam:
    """第 14 章：每个参数按自己最近的坡度大小调节步长。"""

    def __init__(self, params):
        self.params, self.t = params, 0
        self.m = {k: np.zeros_like(p.data) for k, p in params.items()}
        self.v = {k: np.zeros_like(p.data) for k, p in params.items()}

    def step(self, lr, b1=0.9, b2=0.99):
        self.t += 1
        for k, p in self.params.items():
            self.m[k] = b1 * self.m[k] + (1 - b1) * p.grad
            self.v[k] = b2 * self.v[k] + (1 - b2) * p.grad ** 2
            m, v = self.m[k] / (1 - b1 ** self.t), self.v[k] / (1 - b2 ** self.t)
            p.data = (p.data - lr * m / (np.sqrt(v) + 1e-8)).astype(np.float32)


def learning_rate(step, steps, peak=PEAK_LR):
    """前 100 步从小到大热身，之后沿余弦曲线慢慢降到峰值的二十分之一。"""
    if step < 100:
        return peak * step / 100
    return peak * (0.05 + 0.95 * 0.5 * (1 + np.cos(np.pi * step / steps)))


def generate(model, tok, prompt, limit=16):
    """每次选概率最大的字，直到写出<结束>。"""
    ids = [0] + tok.encode(prompt)
    start = len(ids)
    while len(ids) - start < limit:
        ids.append(int(model.next_probs(ids).argmax()))
        if ids[-1] == 0:
            break
    return tok.decode(ids[start:])


def fruit_score(model, tok, n=200):
    """“……小红吃了”之后，第一个字答对的比例。答案只能从上文里找。"""
    rng = random.Random(5)
    lines = [fruit_line(rng) for _ in range(n)]
    right = 0
    for size in {line.index("吃了") for line in lines}:          # 长度相同的放在一起算
        group = [line for line in lines if line.index("吃了") == size]
        ids = np.array([[0] + tok.encode(line[:size + 2]) for line in group])
        best = model.forward(ids).data[:, -1].argmax(axis=1)
        right += sum(tok.vocab[b] == line[size + 2] for b, line in zip(best, group))
    return right / n


def build():
    lines = make_lines()
    tok = CharTokenizer.from_text("".join(lines) + "什么")
    held = len(lines) // 20                          # 留出 5% 不参加训练，用来考试
    context = CONFIG["context"]
    return tok, Data(lines[held:], tok, context), Data(lines[:held], tok, context)


def train(steps=STEPS, log=print, **config):
    tok, train_data, exam_data = build()
    model = MiniGPT(len(tok.vocab), **{**CONFIG, **config})
    adam, rng = Adam(model.params), np.random.default_rng(1)
    exam = exam_data.batch(np.random.default_rng(2), 128)
    curve, snapshots, fruit, began = [], [], [], time.time()

    def snapshot(step):
        exam_loss = float(model.forward(exam[0]).cross_entropy(exam[1]).data)
        p = model.next_probs([0] + tok.encode("法国的首都是"))
        top = [[tok.vocab[i], round(float(p[i]), 4)] for i in np.argsort(-p)[:6]]
        written = {q: generate(model, tok, q) for q in PROMPTS}
        snapshots.append({"step": step, "exam_loss": round(exam_loss, 4), "top": top, "text": written})
        log(f"第 {step:4d} 步  考试损失 {exam_loss:.3f}  {time.time() - began:5.0f} 秒  "
            f"法国的首都是→{written['法国的首都是']}")

    snapshot(0)
    for step in range(1, steps + 1):
        x, y = train_data.batch(rng, BATCH)          # 1. 取一批文字
        loss = model.forward(x).cross_entropy(y)     # 2. 往前算，得到损失
        loss.backward()                              # 3. 往回算，得到每个参数的坡度
        adam.step(learning_rate(step, steps))        # 4. 每个参数沿下坡方向挪一小步
        if step <= 20 or step % 10 == 0:
            curve.append([step, round(float(loss.data), 4)])
        if step % 50 == 0:
            fruit.append([step, fruit_score(model, tok)])
        if step in SNAPSHOTS:
            snapshot(step)
    return model, tok, {"curve": curve, "fruit": fruit, "snapshots": snapshots}


def self_test():
    # 用“挪一点看变化”的办法核对自动求导，每种参数抽几个数。
    rng = np.random.default_rng(0)
    model = MiniGPT(11, d=16, heads=4, layers=2, context=6)
    ids, answers = rng.integers(11, size=(3, 6)), rng.integers(11, size=(3, 6))
    model.forward(ids).cross_entropy(answers).backward()
    worst = 0.0
    for p in model.params.values():
        where = np.unravel_index(np.abs(p.grad).argmax(), p.data.shape)
        keep, nudge = p.data.copy(), 3e-3
        sides = []
        for sign in (1, -1):
            p.data = keep.copy()
            p.data[where] += sign * nudge
            sides.append(float(model.forward(ids).cross_entropy(answers).data))
        p.data = keep
        numeric = (sides[0] - sides[1]) / (2 * nudge)
        worst = max(worst, abs(numeric - p.grad[where]) / (abs(numeric) + 1e-3))
    assert worst < 0.05, worst
    tok, data, _ = build()
    model = MiniGPT(len(tok.vocab), **CONFIG)
    adam, rng, losses = Adam(model.params), np.random.default_rng(1), []
    for step in range(1, 61):
        x, y = data.batch(rng, 16)
        loss = model.forward(x).cross_entropy(y)
        loss.backward()
        adam.step(PEAK_LR * step / 100)
        losses.append(float(loss.data))
    assert losses[0] > 4.5 and np.mean(losses[-5:]) < 3.2, losses
    print(f"OK: gradients match nudging (worst {worst:.4f}), loss {losses[0]:.2f} -> {losses[-1]:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--one-layer", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.one_layer:
        history = train(layers=1)[2]
        with open(WEIGHTS / "history-one-layer.json", "w", encoding="utf-8") as f:
            json.dump({k: history[k] for k in ("fruit", "curve")}, f, separators=(",", ":"))
    else:
        model, tok, history = train()
        WEIGHTS.mkdir(exist_ok=True)
        model.save(WEIGHTS / "pretrained.json", tok.vocab)
        with open(WEIGHTS / "history.json", "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, separators=(",", ":"))
        lines = make_lines()                        # 去重后的训练文字，第 2 章的网页工具用它现场计数
        with open(WEIGHTS / "corpus.json", "w", encoding="utf-8") as f:
            json.dump(Counter(lines[len(lines) // 20:]), f, ensure_ascii=False, separators=(",", ":"))
        print("参数个数", model.count(), "，权重写到", WEIGHTS)
