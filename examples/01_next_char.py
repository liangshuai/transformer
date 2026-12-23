"""第 1 章：调用小模型一次，看它给每个字的概率；反复调用，写出一句话；换成随机参数再试一遍。"""
from common import load, main, top

from mini.model import CONFIG, MiniGPT


def show(model, tok, text, n=4):
    probs = model.next_probs([0] + tok.encode(text))
    print(f"{text}  →  " + "  ".join(f"{ch} {p:.1%}" for ch, p in top(probs, tok.vocab, n)))


def write(model, tok, text, limit=12):
    """反复调用同一个函数，每次把概率最大的字接到后面。"""
    while limit > 0:
        probs = model.next_probs([0] + tok.encode(text))
        char = tok.vocab[probs.argmax()]
        if char == "<结束>":
            break
        text, limit = text + char, limit - 1
        print("   ", text)
    return text


def report():
    model, tok = load()
    print("一、问一次")
    show(model, tok, "法国的首都是")
    show(model, tok, "小猫喜欢吃")
    print("二、反复问")
    write(model, tok, "法国的首都是")
    print("三、同样的代码，换成随机参数")
    blank = MiniGPT(len(tok.vocab), **CONFIG)
    show(blank, tok, "法国的首都是")
    write(blank, tok, "法国的首都是", limit=6)
    print("四、一个训练文字里没有的国家")
    show(model, tok, "巴西的首都是")
    print("参数个数", model.count())


def self_test():
    model, tok = load()
    assert write(model, tok, "法国的首都是") == "法国的首都是巴黎。"
    probs = model.next_probs([0] + tok.encode("小猫喜欢吃"))
    assert abs(probs.sum() - 1) < 1e-5 and top(probs, tok.vocab, 1)[0][0] == "鱼"
    assert model.count() == 110976
    print("OK: 01 next char")


if __name__ == "__main__":
    main(report, self_test)
