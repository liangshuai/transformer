from draw import BLUE, CARD, GREEN, HOT, INK, LINE, ORANGE, SOFT, Fig


def fig_sft():
    f = Fig(720, 300, "只有回答部分计入损失")
    pieces = ["〈问〉", *"法国的首都是哪里？", "〈答〉", *"巴黎。", "〈结束〉"]
    widths = [58 if len(p) > 1 and p != "〈结束〉" else 72 if len(p) > 1 else 37 for p in pieces]
    x, starts = 22, []
    for i, (p, w) in enumerate(zip(pieces, widths)):
        answer = i > 10
        f.rect(x, 96, w - 3, 58, ORANGE if answer else CARD, HOT if answer else LINE, 5)
        f.mid(x + w / 2 - 1.5, 125, p, 21 if len(p) == 1 else 18, bold=answer)
        starts.append(x)
        x += w
    cut = starts[11]
    f.line((24, 172), (24, 184), (cut - 6, 184), (cut - 6, 172), stroke=SOFT)
    f.mid((24 + cut) / 2, 208, "提问：送进模型，但不计损失", 19, SOFT)
    f.line((cut + 1, 172), (cut + 1, 184), (x - 4, 184), (x - 4, 172), stroke=HOT)
    f.mid((cut + x) / 2, 208, "回答：计入损失", 19, HOT, bold=True)
    f.text(28, 264, "整段仍然是一行文字，模型做的仍然是往下接。", 19, SOFT)
    f.save("18-sft")


def fig_reward():
    f = Fig(720, 560, "只给好坏，不给答案")
    f.card(200, 74, 320, 62, "〈问〉泰国的首都是哪里？〈答〉", size=19)
    f.arrow((360, 136), (360, 168))
    f.card(200, 170, 320, 58, "模型抽签，写 8 个回答", fill=BLUE)
    f.arrow((360, 228), (360, 262))
    said = [("曼谷。", 1), ("北京。", 0), ("曼谷。", 1), ("开罗。", 0), ("…", None)]
    for i, (text, ok) in enumerate(said):
        x = 116 + i * 100
        f.rect(x, 264, 90, 52, CARD if ok is None else GREEN if ok else ORANGE)
        f.mid(x + 45, 290, text, 20, bold=bool(ok))
        if ok is not None:
            f.mid(x + 45, 336, "对" if ok else "错", 19, "#1c835f" if ok else HOT, bold=True)
    f.arrow((360, 354), (360, 384))
    f.card(160, 386, 400, 62, "比平均好的加强，比平均差的减弱", fill=GREEN, size=20)
    f.arrow((160, 417), (56, 417), (56, 199), (198, 199), stroke=HOT, width=2.5)
    f.text(28, 494, "偶尔能答对的，越答越对。", 19)
    f.text(28, 524, "从来抽不到的（意大利→罗马），永远得不到奖励，也就学不会。", 19, SOFT)
    f.save("18-reward")
