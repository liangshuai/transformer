"""第 18 章：在训练好的小模型上继续训练，教它按“问—答”的格式说话。

只用一半国家和一部分动物的问答做教材，另一半国家的首都从不以问答形式出现，留作考题。
用法：python3 -m mini.finetune   （约十几秒，写出 mini/weights/finetuned.json）
"""
import numpy as np

from .corpus import CAPITALS, FOODS
from .model import MiniGPT
from .tokenizer import CharTokenizer
from .train import WEIGHTS, Adam, generate

TAUGHT = list(CAPITALS)[::2]            # 12 个国家写进教材
TESTED = list(CAPITALS)[1::2]           # 另外 12 个只用来考试
STEPS = 200


def ask(country):
    return f"<问>{country}的首都是哪里？<答>"


def examples():
    """返回 (提问, 回答) 对。"""
    pairs = [(ask(c), CAPITALS[c] + "。") for c in TAUGHT]
    pairs += [(f"<问>{a}喜欢吃什么？<答>", max(f, key=f.get) + "。") for a, f in FOODS.items()]
    return pairs


def make_batch(pairs, tok):
    """补齐到同样的长度；提问部分和补齐部分的答案记为 -1，不计入损失。"""
    rows, size = [], 0
    for q, a in pairs:
        prompt, reply = [0] + tok.encode(q), tok.encode(a) + [0]
        rows.append((prompt + reply, len(prompt)))
        size = max(size, len(prompt + reply))
    x = np.zeros((len(rows), size - 1), dtype=int)
    y = np.full((len(rows), size - 1), -1)
    for r, (ids, asked) in enumerate(rows):
        x[r, :len(ids) - 1] = ids[:-1]
        y[r, asked - 1:len(ids) - 1] = ids[asked:]
    return x, y


def finetune(model, tok, steps=STEPS, lr=3e-4):
    x, y = make_batch(examples(), tok)
    rows, cols = np.nonzero(y >= 0)                       # 只留回答部分的位置
    adam, losses = Adam(model.params), []
    for step in range(1, steps + 1):
        loss = model.forward(x).pick((rows, cols)).cross_entropy(y[rows, cols])
        loss.backward()
        adam.step(lr)
        losses.append(float(loss.data))
    return losses


def score(model, tok, countries):
    return sum(generate(model, tok, ask(c)) == CAPITALS[c] + "。<结束>" for c in countries)


if __name__ == "__main__":
    model, vocab = MiniGPT.load(WEIGHTS / "pretrained.json")
    tok = CharTokenizer(vocab)
    show = [ask("德国"), ask("日本"), ask("法国"), "<问>小狗喜欢吃什么？<答>"]
    before = [generate(model, tok, q) for q in show]
    print(f"微调前：教过的国家答对 {score(model, tok, TAUGHT)}/12，没教过的答对 {score(model, tok, TESTED)}/12")
    losses = finetune(model, tok)
    print(f"{len(examples())} 条问答，{STEPS} 步，损失 {losses[0]:.3f} → {losses[-1]:.4f}")
    print(f"微调后：教过的国家答对 {score(model, tok, TAUGHT)}/12，没教过的答对 {score(model, tok, TESTED)}/12")
    for q, was in zip(show, before):
        print(f"{q}\n    微调前：{was}\n    微调后：{generate(model, tok, q)}")
    model.save(WEIGHTS / "finetuned.json", vocab)
