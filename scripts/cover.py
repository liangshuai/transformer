#!/usr/bin/env python3
"""画首页背景图，写到 assets/web/cover.svg。

等距视角的一条流水线：文字从左边进来，切成 token；每个 token 查表换成一行数字；
这些数字穿过一层层 Transformer，变成每个候选字的概率；选出的字一路写出去，
一路接回输入，再来一次。颜色全部用 book.scss 里的 --c-* 变量，深浅两套共用一张图。

用法：python3 scripts/cover.py
"""
import math
import pathlib

U = 44  # 一个平面单位对应的像素
CX, CY = math.cos(math.pi / 6), 0.5
out = []
defs = []
shadows = []


def proj(x, y, z=0.0):
    return (x - y) * CX * U, (x + y) * CY * U - z * U


def path(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def rounded(x0, y0, x1, y1, r, steps=5):
    """平面上的圆角矩形，按顺时针返回各点。"""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def hull(points):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in points))

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) <= (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]):
                h.pop()
            h.append(p)
        return h[:-1]

    return half(pts) + half(reversed(pts))


def solid(x0, y0, x1, y1, z, h, r, steps=5):
    """圆角柱体：侧面轮廓和顶面。"""
    plan = rounded(x0, y0, x1, y1, r, steps)
    top = [proj(x, y, z + h) for x, y in plan]
    return hull(top + [proj(x, y, z) for x, y in plan]), top


def slab(x0, y0, x1, y1, z, h, r=0.34, cls="body", shadow=True):
    """模块的机身。侧面用一道横向渐变区分左右两个面，棱角处过渡得柔和。"""
    side, top = solid(x0, y0, x1, y1, z, h, r)
    left, right = min(p[0] for p in side), max(p[0] for p in side)
    corner = (proj(x1, y1)[0] - left) / (right - left)
    soft = r * U * 0.9 / (right - left)
    gid = f"g{len(defs)}"
    defs.append(
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{left:.1f}" x2="{right:.1f}" y1="0" y2="0">'
        f'<stop offset="{max(corner - soft, 0):.3f}" class="{cls}-l"/><stop offset="{min(corner + soft, 1):.3f}" class="{cls}-r"/></linearGradient>'
    )
    if shadow:
        plan = rounded(x0 + 0.1, y0 + 0.1, x1 + 0.35, y1 + 0.35, r)
        shadows.append(path([proj(x, y, 0) for x, y in plan]))
    out.append(f'<path d="{path(side)}" fill="url(#{gid})"/><path d="{path(top)}" class="{cls}-t"/>')


def plate(x0, y0, x1, y1, z, r, cls):
    """贴在某个高度上的平面，例如托盘和传送带。"""
    out.append(f'<path d="{path([proj(x, y, z) for x, y in rounded(x0, y0, x1, y1, r)])}" class="{cls}"/>')


def symbol(name, w, d, h, r):
    side, top = solid(0, 0, w, d, 0, h, r, 2)
    defs.append(f'<g id="{name}"><path d="{path(side)}" style="fill:var(--b)"/><path d="{path(top)}" style="fill:var(--a)"/></g>')


def put(name, x, y, z, cls):
    px, py = proj(x, y, z)
    return f'<use href="#{name}" x="{px:.1f}" y="{py:.1f}" class="{cls}"/>'


def label(text, x, y, z):
    """写在模块左前方的立面上。"""
    px, py = proj(x, y, z)
    out.append(f'<text transform="matrix({CX:.4f} .5 0 1 {px:.1f} {py:.1f})">{text}</text>')


def flow(items, axis, pitch, seconds):
    """一组同类物件沿传送带走一个间距后回到起点，首尾藏在模块下面，看起来是连续的。"""
    dx, dy = proj(*((pitch, 0) if axis == "x" else (0, pitch)))
    out.append(f'<g class="flow" style="--dx:{dx:.2f}px;--dy:{dy:.2f}px;--t:{seconds}s">{"".join(items)}</g>')


def bar(x, y, w, d, z, h, cls):
    """一根柱子，颜色取自 cls 的 --a、--b。"""
    side, top = solid(x, y, x + w, y + d, z, h, 0.1, 2)
    out.append(f'<g class="{cls}"><path d="{path(side)}" style="fill:var(--b)"/><path d="{path(top)}" style="fill:var(--a)"/></g>')


symbol("k", 0.46, 0.46, 0.16, 0.09)   # 一个 token
symbol("c", 0.40, 0.46, 0.10, 0.07)   # 向量里的一个数
symbol("b", 1.9, 0.46, 0.16, 0.14)    # 一段文字
symbol("w", 1.2, 0.46, 0.16, 0.14)
H = 0.78  # 模块高度
TONES = ["in", "soft", "hit", "free", "soft", "in", "on", "hit", "free", "soft", "in", "hit"]

# ---- 传送带 ----
plate(-15, 0.95, -5, 2.15, 0, 0.3, "belt")           # 文字进来
flow([put("b", -15.4 + i * 2.6, 1.32, 0, "in") for i in range(5)], "x", 2.6, 7)
plate(-4.4, 0.95, 0, 2.15, 0, 0.3, "belt")           # 编号去查表
flow([put("k", -5.2 + i * 0.62, 1.32, 0, "in") for i in range(9)], "x", 0.62, 1.7)
plate(4.6, -0.55, 10, 4.15, 0, 0.3, "belt")          # 一行行向量进入 Transformer
flow([put("c", 2.6 + i * 0.5, -0.25 + row * 0.9, 0, TONES[(i % 4 + row * 3) % 12]) for row in range(5) for i in range(18)], "x", 2.0, 5.5)
plate(11.2, 5, 12.6, 9.4, 0, 0.3, "belt")            # 分数去算概率
flow([put("k", 11.67, 3.9 + i * 0.62, 0, "soft") for i in range(9)], "y", 0.62, 2.0)
plate(-14, 10.6, 9.6, 11.8, 0, 0.3, "belt")          # 选中的字：一路写出去
flow([put("k", 9.9 - i * 1.55, 10.97, 0, "on") for i in range(17)], "x", -1.55, 3.4)
plate(1.3, 4.9, 2.5, 10.6, 0, 0.3, "belt")           # 一路接回输入，再来一次
flow([put("k", 1.67, 10.6 - i * 1.24, 0, "on") for i in range(6)], "y", -1.24, 3.2)

# ---- 分词 ----
slab(-7.6, -0.2, -4.2, 3.3, 0, H)
for row in (0.35, 1.35, 2.35):
    out.append(put("w", -7.2, row, H, "in"))
    for i in range(2):
        out.append(put("k", -5.75 + i * 0.6, row, H, "in"))
label("分词", -7.28, 3.3, 0.2)

# ---- 查表：每个编号换成一行数字 ----
slab(-0.6, -1.0, 4.9, 4.9, 0, H)
for row in range(6):
    y = -0.62 + row * 0.9
    out.append(put("k", -0.2, y, H, "on" if row == 5 else "in"))
    for col in range(7):
        out.append(put("c", 0.85 + col * 0.52, y, H, TONES[(row * 5 + col * 3 + row * col) % 12]))
label("一字一行数", -0.3, 4.9, 0.2)

# ---- Transformer：一层一层往上 ----
slab(9.6, -1.2, 14.8, 5.0, 0, H)
for i in range(5):
    slab(9.95, -0.8, 14.45, 4.6, H + 0.3 + i * 0.66, 0.3, 0.3, f"layer{i}", shadow=False)
top = H + 0.3 + 4 * 0.66 + 0.3
for row in range(5):
    for col in range(5):
        out.append(put("c", 10.9 + col * 0.52, -0.45 + row * 0.95, top, "on" if row == 4 else "soft"))
label("Transformer", 9.9, 5.0, 0.2)

# ---- 概率：每个候选一根柱子 ----
slab(9.2, 8.9, 14.6, 13.2, 0, H)
for i, h in enumerate((0.25, 0.4, 2.3, 0.9, 0.3, 0.2)):
    bar(9.7 + i * 0.78, 10.6, 0.5, 0.5, H, h, "on" if i == 2 else ("soft" if i == 3 else "in"))
label("概率", 9.5, 13.2, 0.2)

xs = (-560, 620)
ys = (-300, 628)
svg = (
    f'<svg class="cover-art" viewBox="{xs[0]} {ys[0]} {xs[1] - xs[0]} {ys[1] - ys[0]}" xmlns="http://www.w3.org/2000/svg" role="img" '
    'aria-label="语言模型怎样写字：文字切成 token，每个 token 换成一行数字，穿过一层层 Transformer，变成每个候选字的概率；'
    '选出的字写到末尾，再接回输入，重新算一次。">\n<defs>'
    + "".join(defs)
    + '<filter id="blur" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="9"/></filter></defs>\n'
    + f'<g class="shadow" filter="url(#blur)"><path d="{"".join(shadows)}"/></g>\n'
    + "\n".join(o for o in out if o)
    + "\n</svg>\n"
)
target = pathlib.Path(__file__).resolve().parent.parent / "assets" / "web" / "cover.svg"
target.write_text(svg, encoding="utf-8")
print(f"{target.name}: {len(svg) / 1024:.0f} KB")
