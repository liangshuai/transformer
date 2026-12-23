import numpy as np

from common import load, top
from draw import BG, BLUE, CARD, GREEN, HOT, ORANGE, SOFT, Fig, mix


def fig_pipeline():
    model, tok = load()
    p, text = model.params, "法国的首都是"
    ids = np.array([[0] + tok.encode(text)])

    def peek(x):
        s = ((x.rms_norm() * p["norm"]) @ p["token"].swap(0, 1)).data[0, -1]
        e = np.exp(s - s.max())
        return top(e / e.sum(), tok.vocab, 2)
    x = p["token"].pick(ids) + p["position"].pick(np.arange(7))
    steps = [("查表，加上位置", CARD, peek(x))]
    for i in range(2):
        x = x + model.attention(x.rms_norm() * p[f"{i}.norm1"], i)
        steps.append((f"第 {i + 1} 层　注意力", BLUE, peek(x)))
        x = x + model.feed_forward(x.rms_norm() * p[f"{i}.norm2"], i)
        steps.append((f"第 {i + 1} 层　前馈网络", GREEN, peek(x)))
    f = Fig(720, 740, "“法国的首都是”走过小模型")
    f.card(28, 76, 290, 52, "0  84  40  96  141  129  70", fill=CARD, size=19)
    f.text(330, 109, "七个编号", 18, SOFT)
    f.text(692, 150, "如果到此为止，最看好的两个字", 17, SOFT, "end")
    for i, (name, fill, best) in enumerate(steps):
        y = 164 + i * 94
        f.arrow((173, y - (36 if i == 0 else 34)), (173, y - 2))
        f.card(28, y, 290, 58, name, fill=fill, size=20)
        for j, (ch, v) in enumerate(best):
            yy = y + 4 + j * 27
            f.text(392, yy + 18, ch, 20, HOT if j == 0 else SOFT, "middle", bold=j == 0)
            f.rect(412, yy + 3, 210, 18, mix(BLUE, BG, .45), "none", 3)
            f.rect(412, yy + 3, max(2, 210 * v), 18, "#f05a23" if j == 0 else "#a6b4c4", "none", 3)
            f.text(632, yy + 18, f"{v:.0%}", 17, SOFT)
    f.arrow((173, 598), (173, 640))
    f.card(28, 642, 664, 66, "归一化，与 153 个字的向量做点积，softmax", "下一个字：巴 73%，哪 27%", ORANGE, 20)
    f.save("13-pipeline")
