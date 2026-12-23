from common import load, top
from draw import ARROW, BLUE, CARD, GREEN, HOT, ORANGE, SOFT, Fig


def fig_loop():
    model, tok = load()
    rows = top(model.next_probs([0] + tok.encode("法国的首都是")), tok.vocab, 4)
    f = Fig(720, 640, "函数只管打分，循环负责写字")
    f.card(190, 78, 340, 58, "法国的首都是", fill=CARD, size=23)
    f.text(28, 113, "输入的文字", 18, SOFT)
    f.arrow((360, 136), (360, 176))
    f.rect(110, 178, 500, 150, "#ffffff")
    f.text(130, 208, "next_probs", 19, bold=True, mono=True)
    f.text(590, 208, "函数", 18, SOFT, "end")
    f.card(130, 224, 220, 84, "代码", "几百行，写好就不变", BLUE)
    f.card(370, 224, 220, 84, "参数", "110976 个数字", GREEN)
    f.arrow((360, 328), (360, 368))
    f.rect(110, 370, 500, 168, "#ffffff")
    f.text(28, 400, "输出的表", 18, SOFT)
    f.bars(120, 380, rows, name_w=64, bar_w=310, step=37, size=21)
    f.card(190, 570, 340, 48, "选出“巴”，接到末尾", fill=ORANGE, size=20)
    f.arrow((360, 538), (360, 568))
    f.arrow((530, 594), (672, 594), (672, 107), (532, 107), stroke=HOT, width=2.5)
    f.text(662, 356, "再问一次", 18, HOT, "end", bold=True)
    f.save("01-loop")
