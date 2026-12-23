"""第 18 章：微调前后的回答；只给对错、不给答案的强化学习；奖励一种回答之后，别处也跟着变。"""
import numpy as np
from common import load, main, top

from mini.autograd import Tensor
from mini.corpus import CAPITALS
from mini.finetune import TAUGHT, TESTED, ask, examples, finetune, score
from mini.train import Adam, generate


def sample(model, tok, prompt, rng, limit=8):
    """按概率抽签写一个回答，返回写出的编号。"""
    ids, start = [0] + tok.encode(prompt), 1 + len(tok.encode(prompt))
    while len(ids) - start < limit:
        p = model.next_probs(ids).astype(np.float64)
        ids.append(int(rng.choice(len(p), p=p / p.sum())))
        if ids[-1] == 0:
            break
    return ids, start


def reinforce(model, tok, tasks, rng, rounds, tries=8, lr=3e-4):
    """tasks 是 [(提问, 判断对错的函数)]。每题答 tries 次，比平均好的答法加强，比平均差的减弱。"""
    adam = Adam(model.params)
    for _ in range(rounds):
        total = Tensor(0.0)
        used = False
        for prompt, judge in tasks:
            answers = [sample(model, tok, prompt, rng) for _ in range(tries)]
            rewards = np.array([float(judge(tok.decode(ids[start:]))) for ids, start in answers])
            for (ids, start), better in zip(answers, rewards - rewards.mean()):
                if better:
                    ids = np.array(ids)
                    spots = np.arange(start - 1, len(ids) - 1)
                    surprise = model.forward(ids[:-1]).pick((np.zeros_like(spots), spots)).cross_entropy(ids[spots + 1])
                    total = total + surprise * Tensor(better * len(spots) / tries / len(tasks))
                    used = True
        if used:
            total.backward()
            adam.step(lr)


def show(model, tok, text, n=4):
    return "  ".join(f"{c} {p:.0%}" for c, p in top(model.next_probs([0] + tok.encode(text)), tok.vocab, n))


def report():
    model, tok = load()
    print("微调之前：")
    for q in ("法国的首都是哪里？", ask("日本")):
        print(f"    {q} → {generate(model, tok, q)}")
    losses = finetune(model, tok)
    print(f"{len(examples())} 条问答，每条看 200 遍，损失 {losses[0]:.3f} → {losses[-1]:.3f}")
    print("微调之后：")
    for q in (ask("法国"), ask("日本"), ask("德国"), ask("巴西"), "<问>小狗喜欢吃什么？<答>"):
        print(f"    {q} → {generate(model, tok, q)}")
    print(f"教过的 12 个国家答对 {score(model, tok, TAUGHT)} 个，没教过的 12 个答对 {score(model, tok, TESTED)} 个")
    print(f"    没教过的里面，答错的：" + "  ".join(f"{c}→{generate(model, tok, ask(c)).split('。')[0]}" for c in TESTED if not generate(model, tok, ask(c)).startswith(CAPITALS[c])))

    rng = np.random.default_rng(0)
    tasks = [(ask(c), lambda said, right=CAPITALS[c]: said == right + "。<结束>") for c in TESTED]
    print("只告诉它对或错：")
    for rounds in (0, 20, 40):
        if rounds:
            reinforce(model, tok, tasks, rng, 20)
        print(f"    {rounds:2d} 轮之后，没教过的答对 {score(model, tok, TESTED)} 个，教过的答对 {score(model, tok, TAUGHT)} 个")
    left = [c for c in TESTED if not generate(model, tok, ask(c)).startswith(CAPITALS[c])]
    for c in left[:3]:
        p = model.next_probs([0] + tok.encode(ask(c)))
        print(f"    仍然答错的{c}：正确答案第一个字“{CAPITALS[c][0]}”的概率只有 {p[tok.ids[CAPITALS[c][0]]]:.1%}")

    model, tok = load()
    print("奖励“小猫喜欢吃虾”：")
    print("    之前  小猫：", show(model, tok, "小猫喜欢吃", 3), "   小狗：", show(model, tok, "小狗喜欢吃", 3))
    reinforce(model, tok, [("小猫喜欢吃", lambda said: said.startswith("虾"))], np.random.default_rng(1), 60, tries=16)
    print("    之后  小猫：", show(model, tok, "小猫喜欢吃", 3), "   小狗：", show(model, tok, "小狗喜欢吃", 3))


def self_test():
    model, tok = load()
    assert score(model, tok, TAUGHT) == 0
    finetune(model, tok)
    assert score(model, tok, TAUGHT) == 12 and 4 <= score(model, tok, TESTED) <= 8
    print("OK: 18 align")


if __name__ == "__main__":
    main(report, self_test)
