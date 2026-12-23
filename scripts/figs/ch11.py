import importlib
import math

import numpy as np

from draw import BG, CARD, HOT, INK, LINE, SOFT, Fig

p11 = importlib.import_module("11_position")


def fig_rope():
    q, k = np.array([2.0, 1.0]), np.array([1.0, 1.5])
    f = Fig(720, 440, "一起转动，夹角不变，点积就不变")
    for i, (a, b) in enumerate(((3, 1), (7, 5))):
        cx, cy, r = 190 + i * 340, 232, 128
        f.dot(cx, cy, r, CARD, LINE)
        f.text(cx, 88, f"查询在第 {a} 位，键在第 {b} 位", 19, INK, "middle", bold=True)
        ends = []
        for v, pos, color, name in ((q, a, HOT, "查询"), (k, b, INK, "键")):
            w = p11.rotate(v, pos)
            L = np.linalg.norm(w) / 2.4 * r
            ang = math.atan2(w[1], w[0])
            x, y = cx + L * math.cos(ang), cy - L * math.sin(ang)
            f.arrow((cx, cy), (x, y), stroke=color, width=3.5)
            f.mid(cx + (L + 26) * math.cos(ang), cy - (L + 20) * math.sin(ang), name, 18, color, bold=True)
            ends.append(ang)
        a0, a1 = ends[1], ends[0]
        while a1 - a0 > math.pi:
            a1 -= 2 * math.pi
        while a1 - a0 < -math.pi:
            a1 += 2 * math.pi
        pts = [(cx + 36 * math.cos(a0 + (a1 - a0) * t / 20), cy - 36 * math.sin(a0 + (a1 - a0) * t / 20)) for t in range(21)]
        f.path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts), "#1c835f", 3)
        value = p11.rotate(q, a) @ p11.rotate(k, b)
        f.mid(cx, 392, f"相距 {a - b}，点积 {value:.3f}", 21, "#1c835f", bold=True)
    f.save("11-rope")
