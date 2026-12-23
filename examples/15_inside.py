"""第 15 章：逐个关掉注意力头，看哪种能力受损；再看没见过的搭配错在哪里。"""
import random
from collections import Counter

import numpy as np
from common import load, main, top

from mini.corpus import CAPITALS, HELD_OUT, WEATHER, fruit_line, make_lines
from mini.train import fruit_score, generate


def silence(model, layer, head):
    """关掉一个头：它交上来的 16 个数一律当作 0。返回恢复用的副本。"""
    out, size = model.params[f"{layer}.out"].data, model.config["d"] // model.config["heads"]
    keep = out.copy()
    out[head * size:(head + 1) * size] = 0
    return keep


def abilities(model, tok):
    def right(prompt, answer):
        ids = [0] + tok.encode(prompt)
        for ch in answer:
            if tok.vocab[model.next_probs(ids).argmax()] != ch:
                return False
            ids.append(tok.ids[ch])
        return True
    capital = np.mean([right(f"{c}的首都是", a) for c, a in CAPITALS.items()])
    reverse = np.mean([right(f"{a}是", c) for c, a in CAPITALS.items()])
    weather = np.mean([right(f"{w}，出门要", a) for w, a in WEATHER.items()])
    return capital, reverse, weather, fruit_score(model, tok)


def unseen(model, tok, pair, n=200):
    rng, kinds = random.Random(9), Counter()
    for _ in range(n):
        line = fruit_line(rng, pair)
        at = line.rindex("了") + 1
        said = generate(model, tok, line[:at]).split("。")[0]
        kinds["对" if said == pair[1] else "说成另一个人的" if said in line[:12] else "说了上文没有的"] += 1
    return {k: v / n for k, v in kinds.items()}


def report():
    model, tok = load()
    print("                   国→都    都→国    天气    水果")
    line = lambda name, a: print(f"{name}  " + "  ".join(f"{v:6.0%}" for v in a))  # noqa: E731
    line("全部打开    　　", abilities(model, tok))
    for layer in range(2):
        for head in range(4):
            keep = silence(model, layer, head)
            line(f"关掉第 {layer + 1} 层第 {head + 1} 个头", abilities(model, tok))
            model.params[f"{layer}.out"].data[:] = keep
    keeps = [silence(model, 1, head) for head in range(4)]
    line("第 2 层的头全部关掉  ", abilities(model, tok))
    model.params["1.out"].data[:] = keeps[0]

    def look(text, layer, head, at=-1):
        watch = []
        model.forward([0] + tok.encode(text), watch)
        row = watch[layer][0, head, at]
        return f"“{text[row.argmax() - 1]}” {row.max():.1%}"
    print("第 1 层第 3 个头，读完“法国的首都是”，最关注", look("法国的首都是", 0, 2))
    story = "小明有苹果，小红有香蕉。小红吃了"
    print("第 1 层第 1 个头，在最后一个字上最关注", look(story, 0, 0), "；在“香”那个位置上最关注", look(story, 0, 0, 10))
    for who in ("小红", "小明"):
        print(f"第 2 层第 2 个头，读完“……{who}吃了”，最关注", look(f"小明有苹果，小红有香蕉。{who}吃了", 1, 1))
    text = make_lines()[600:]
    print("训练文字里提到小丽的有", sum("小丽" in t for t in text), "句，提到西瓜的有", sum("西瓜" in t for t in text), "句")
    print("没见过的搭配")
    for pair in sorted(HELD_OUT):
        got = unseen(model, tok, pair)
        print(f"    {pair[0]}和{pair[1]}：" + "  ".join(f"{k} {got.get(k, 0):.0%}" for k in ("对", "说成另一个人的", "说了上文没有的")))
    for text in ("巴西的首都是", "法国的首都是", "小猪喜欢吃"):
        try:
            print(f"{text} → " + "  ".join(f"{c} {p:.1%}" for c, p in top(model.next_probs([0] + tok.encode(text)), tok.vocab, 5)))
        except KeyError as unknown:
            print(f"{text} → 词表里没有 {unknown}")


def self_test():
    model, tok = load()
    before = abilities(model, tok)
    keep = silence(model, 0, 0)
    after = abilities(model, tok)
    model.params["0.out"].data[:] = keep
    assert before[0] == 1 and before[3] > 0.95 and after[3] < before[3]
    print("OK: 15 inside")


if __name__ == "__main__":
    main(report, self_test)
