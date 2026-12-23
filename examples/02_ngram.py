"""第 2 章：只用计数写一个语言模型。看前面 n 个字，查“后面跟过什么”的统计表。"""
import random
from collections import Counter, defaultdict

from common import main

from mini.corpus import HELD_OUT, fruit_line, make_lines

LINES = make_lines()
HELD = len(LINES) // 20
EXAM, TRAIN = LINES[:HELD], LINES[HELD:]      # 与训练小模型时相同的划分


def count(lines, n):
    """table[前面 n 个字][下一个字] = 出现次数。句子前面补 n 个 ^，末尾用 $ 表示结束。"""
    table = defaultdict(Counter)
    for line in lines:
        text = "^" * n + line + "$"
        for i in range(n, len(text)):
            table[text[i - n:i]][text[i]] += 1
    return table


def next_probs(table, context):
    seen = table[context]
    total = sum(seen.values())
    return {ch: times / total for ch, times in seen.most_common()}


def write(table, n, rng, limit=30):
    text = "^" * n
    while len(text) - n < limit:
        probs = next_probs(table, text[-n:])
        char = rng.choices(list(probs), list(probs.values()))[0]
        if char == "$":
            break
        text += char
    return text[n:]


def show(probs, n=5):
    return "  ".join(f"{ch} {p:.1%}" for ch, p in list(probs.items())[:n])


def accuracy(table, n, lines):
    """“……吃了”之后，查表得到的第一个字答对的比例；查不到算错。"""
    right = 0
    for line in lines:
        text = "^" * n + line
        at = text.index("吃了") + 2
        probs = next_probs(table, text[at - n:at])
        right += bool(probs) and next(iter(probs)) == text[at]
    return right / len(lines)


def report():
    one = count(TRAIN, 1)
    print("“首”出现次数", sum(one["首"].values()), "，后面跟着", dict(one["首"]))
    print("“是”后面：", show(next_probs(one, "是")))
    print("“猫”后面：", show(next_probs(one, "猫")))
    rng = random.Random(3)
    for n in (1, 2, 4):
        table = count(TRAIN, n)
        print(f"看前 {n} 个字写出的句子：")
        for _ in range(3):
            print("   ", write(table, n, rng))
    print("“小猫喜欢吃”之后，按前 5 个字统计：", show(next_probs(count(TRAIN, 5), "小猫喜欢吃")))
    print("“下雨了，出门要”之后")
    for n in (3, 4, 7):
        print(f"    看前 {n} 个字：", show(next_probs(count(TRAIN, n), "下雨了，出门要"[-n:])))
    print("看几个字    表里的行数    见过的搭配    没见过的搭配")
    seen = [line for line in EXAM if "吃了" in line]
    rng = random.Random(0)
    unseen = [fruit_line(rng, pair) for pair in sorted(HELD_OUT) for _ in range(100)]
    for n in (1, 2, 4, 8, 12, 16):
        table = count(TRAIN, n)
        rows = len(table)
        print(f"{n:4d} {rows:14d} {accuracy(table, n, seen):15.1%} {accuracy(table, n, unseen):14.1%}")
    print("词表有 248320 项、看前 3 个 token 时，可能的上文有", f"{248320 ** 3:.1e}", "种")


def self_test():
    table = count(["首都是", "首都的"], 1)
    assert next_probs(table, "都") == {"是": 0.5, "的": 0.5}
    assert set(count(TRAIN, 7)["下雨了，出门要"]) == {"带"}
    assert set(count(TRAIN, 3)["出门要"]) == {"带", "穿", "戴"}
    print("OK: 02 n-gram")


if __name__ == "__main__":
    main(report, self_test)
