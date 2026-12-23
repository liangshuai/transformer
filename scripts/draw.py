"""画插图的公共部件：统一的配色、字号和箭头，输出 SVG。全书的图都由 scripts/figures.py 调用它生成。"""
import pathlib
from xml.sax.saxutils import escape

BG, CARD, INK, SOFT, LINE, ARROW = "#f6f7f8", "#ffffff", "#1d1d1f", "#5f5f65", "#a7a7ae", "#3a3a3c"
GREEN, ORANGE, BLUE, HOT = "#cbe5d8", "#ffd2bd", "#d5dee8", "#b83c0a"
SANS = "system-ui,'PingFang SC','Noto Sans CJK SC',sans-serif"
MONO = "ui-monospace,Menlo,'DejaVu Sans Mono','Noto Sans Mono CJK SC',monospace"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "figures"


def mix(color, base, share):
    """把 color 按 share（0–1）调进 base，用来画深浅。"""
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (color, base))
    return "#" + "".join(f"{round(x * share + y * (1 - share)):02x}" for x, y in zip(a, b))


class Fig:
    def __init__(self, w, h, title=None, sub=None):
        self.w, self.h, self.parts = w, h, []
        if title:
            self.text(28, 44, title, 27, bold=True)
        if sub:
            self.text(28, 73, sub, 17, SOFT)

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=20, fill=INK, anchor="start", bold=False, mono=False):
        self.add(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
                 + (' font-weight="700"' if bold else "") + (f' font-family="{MONO}"' if mono else "")
                 + f' xml:space="preserve">{escape(str(s))}</text>')

    def mid(self, x, y, s, size=20, fill=INK, bold=False, mono=False):
        self.text(x, y + size * 0.36, s, size, fill, "middle", bold, mono)

    def rect(self, x, y, w, h, fill=CARD, stroke=LINE, r=8, width=1.5, dash=None):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}" stroke="{stroke}"'
                 f' stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def card(self, x, y, w, h, s, sub=None, fill=CARD, size=20, bold=True, mono=False, stroke=LINE):
        """一个方框，字在正中；sub 是第二行小字。"""
        self.rect(x, y, w, h, fill, stroke)
        if sub:
            self.mid(x + w / 2, y + h / 2 - 13, s, size, bold=bold, mono=mono)
            self.mid(x + w / 2, y + h / 2 + 14, sub, 16.5, SOFT)
        else:
            self.mid(x + w / 2, y + h / 2, s, size, bold=bold, mono=mono)

    def line(self, *pts, stroke=ARROW, width=2, dash=None, arrow=False, back=False):
        d = "M" + "L".join(f"{x:g} {y:g}" for x, y in pts)
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"'
                 + (f' stroke-dasharray="{dash}"' if dash else "")
                 + (f' marker-end="url(#{"h" if stroke == HOT else "a"})"' if arrow else "")
                 + (f' marker-start="url(#a)"' if back else "") + "/>")

    def arrow(self, *pts, **kw):
        self.line(*pts, arrow=True, **kw)

    def path(self, d, stroke=INK, width=2.5, fill="none", dash=None):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"'
                 + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def dot(self, x, y, r=6, fill=HOT, stroke="none"):
        self.add(f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')

    def cells(self, x, y, rows, cw=64, ch=40, fills=None, size=18, mono=False, bold=None):
        """一张数字表。fills(i, j) 返回格子的底色。"""
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                fill = (fills(i, j) if fills else None) or CARD
                self.rect(x + j * cw, y + i * ch, cw, ch, fill, r=0, width=1)
                if v is not None:
                    self.mid(x + (j + 0.5) * cw, y + (i + 0.5) * ch, v, size, bold=bool(bold and bold(i, j)), mono=mono)

    def bars(self, x, y, rows, name_w=70, bar_w=300, step=36, size=19, top=None, fmt="{:.1%}", hot=0):
        """横条图：rows 是 (名字, 数值)。hot 是着色的那一行。"""
        top = top or max(v for _, v in rows)
        for i, (name, v) in enumerate(rows):
            cy = y + (i + 0.5) * step
            self.text(x + name_w - 12, cy + size * 0.36, name, size, anchor="end")
            self.rect(x + name_w, cy - step * 0.3, bar_w, step * 0.6, mix(BLUE, BG, 0.45), "none", 3)
            self.rect(x + name_w, cy - step * 0.3, max(2, bar_w * v / top), step * 0.6, "#f05a23" if i == hot else "#a6b4c4", "none", 3)
            self.text(x + name_w + bar_w + 12, cy + size * 0.33, fmt.format(v), size - 1.5, SOFT)

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="{SANS}">\n<defs>'
                + "".join(f'<marker id="{i}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" '
                          f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
                          for i, c in (("a", ARROW), ("h", HOT)))
                + f'</defs>\n<rect width="{self.w}" height="{self.h}" fill="{BG}"/>\n')
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.svg").write_text(head + "\n".join(self.parts) + "\n</svg>\n", encoding="utf-8")
