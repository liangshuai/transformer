"""第 3 章：BPE——反复把最常相邻出现的一对合并成一个新 token。"""
from collections import Counter

from common import main

from mini.corpus import make_lines
from mini.tokenizer import CharTokenizer


def merge(pieces, pair):
    """把序列里每一处相邻的 pair 合成一块。"""
    out, i = [], 0
    while i < len(pieces):
        if i + 1 < len(pieces) and (pieces[i], pieces[i + 1]) == pair:
            out.append(pieces[i] + pieces[i + 1])
            i += 2
        else:
            out.append(pieces[i])
            i += 1
    return out


def train(lines, rounds):
    """返回合并规则，按学到的先后排列。"""
    texts = Counter(lines)                       # 相同的句子只处理一遍
    pieces = {line: list(line) for line in texts}
    rules = []
    for _ in range(rounds):
        pairs = Counter()
        for line, times in texts.items():
            for pair in zip(pieces[line], pieces[line][1:]):
                pairs[pair] += times
        best, times = pairs.most_common(1)[0]
        rules.append((best, times))
        for line in pieces:
            pieces[line] = merge(pieces[line], best)
    return rules


def encode(text, rules):
    """按学到的先后顺序，把规则逐条用在新文字上。"""
    pieces = list(text)
    for pair, _ in rules:
        pieces = merge(pieces, pair)
    return pieces


def report():
    hand = ["首都在北方", "首都的冬天", "北方的首都"]
    print("手算用的三句话：", " / ".join(hand))
    for i, (pair, times) in enumerate(train(hand, 2), 1):
        print(f"第 {i} 次合并：{pair[0]} + {pair[1]} → {pair[0] + pair[1]}，出现 {times} 次")
    print("切分“去北方的首都”：", " | ".join(encode("去北方的首都", train(hand, 2))))
    rules = train(make_lines(), 40)
    print("用小模型的训练文字学 40 条规则，前 12 条：")
    print("   ", "  ".join(a + b for (a, b), _ in rules[:12]))
    print("切分“法国的首都是巴黎。”：", " | ".join(encode("法国的首都是巴黎。", rules)))
    tok = CharTokenizer.from_text("".join(make_lines()) + "什么")
    ids = tok.encode("法国的首都是")
    print("小模型的编号：", " ".join(f"{ch}→{i}" for ch, i in zip("法国的首都是", ids)), "，换回文字：", tok.decode(ids))
    print("“都”的 UTF-8 字节：", " ".join(f"{b:02X}" for b in "都".encode("utf-8")))


def self_test():
    assert merge(list("首都首都"), ("首", "都")) == ["首都", "首都"]
    rules = train(["首都在北方", "首都的冬天", "北方的首都"], 2)
    assert [a + b for (a, b), _ in rules] == ["首都", "北方"]
    assert encode("北方首都", rules) == ["北方", "首都"]
    assert "".join(encode("任何文字都能还原", rules)) == "任何文字都能还原"
    print("OK: 03 BPE")


if __name__ == "__main__":
    main(report, self_test)
