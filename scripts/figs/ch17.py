import math

from draw import BG, BLUE, HOT, INK, SOFT, Fig, mix


def fig_scale():
    f = Fig(720, 400, "参数量：每一格是十倍")
    rows = [("小模型", 110976, "11 万"), ("GPT-2（最小一款）", 1.24e8, "1.24 亿"), ("Qwen3.5-0.8B", 8e8, "约 8 亿"),
            ("GPT-3", 1.75e11, "1750 亿"), ("DeepSeek-V4-Pro", 1.6e12, "1.6 万亿")]
    x0, unit = 206, 54
    X = lambda n: x0 + (math.log10(n) - 4.5) * unit  # noqa: E731
    for k in range(5, 13):
        f.line((X(10 ** k), 78), (X(10 ** k), 350), stroke="#d8dade", width=1)
    for k, name in ((6, "百万"), (8, "一亿"), (10, "百亿"), (12, "万亿")):
        f.mid(X(10 ** k), 370, name, 17, SOFT)
    for i, (name, n, text) in enumerate(rows):
        y = 88 + i * 53
        f.text(x0 - 14, y + 27, name, 19, INK, "end", bold=i == 0)
        f.rect(x0, y + 4, X(n) - x0, 34, "#f05a23" if i == 0 else "#a6b4c4", "none", 4)
        inside = i > 2
        f.text(X(n) + (-10 if inside else 10), y + 28, text, 19, INK, "end" if inside else "start", bold=True)
    f.save("17-scale")
