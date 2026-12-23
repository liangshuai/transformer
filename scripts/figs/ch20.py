from draw import BLUE, CARD, GREEN, HOT, INK, LINE, ORANGE, SOFT, Fig


def fig_loop():
    f = Fig(720, 620, "智能体：只有一步是模型做的")
    f.card(190, 74, 340, 54, "任务", fill=CARD)
    f.arrow((360, 128), (360, 160))
    f.card(190, 162, 340, 66, "上下文", "任务、工具说明、历次结果", BLUE, 21)
    f.arrow((360, 228), (360, 262))
    f.card(190, 264, 340, 66, "模型写出下一步", "一段文字", ORANGE, 21, stroke=HOT)
    f.arrow((360, 330), (360, 366))
    f.card(190, 368, 340, 54, "程序解析：是工具请求吗？", fill=CARD, size=20)
    f.arrow((530, 395), (606, 395), (606, 460))
    f.text(566, 386, "不是", 18, SOFT, "middle")
    f.card(530, 462, 162, 58, "最终回答", fill=GREEN, size=20)
    f.arrow((360, 422), (360, 460))
    f.text(374, 448, "是", 18, SOFT)
    f.card(190, 462, 300, 66, "检查权限，执行工具", "普通程序", CARD, 20)
    f.arrow((190, 495), (70, 495), (70, 195), (188, 195), stroke=HOT, width=2.5)
    f.text(82, 344, "把结果", 18, HOT)
    f.text(82, 368, "写回去", 18, HOT)
    f.text(28, 584, "橙色之外的部分，都是写惯了的那种程序。", 19, SOFT)
    f.save("20-loop")
