"""Write one 1024x1024 PNG newspaper front page summing up Sunday 6 December 2026.

Pure standard library: no network, no third-party packages, deterministic output.
"""
import os
import struct
import zlib

W = H = 1024
BG = (255, 255, 255)
INK = (17, 17, 17)
GREY = (110, 110, 110)

FONT_SPEC = """
A 01110 10001 10001 11111 10001 10001 10001
B 11110 10001 10001 11110 10001 10001 11110
C 01110 10001 10000 10000 10000 10001 01110
D 11110 10001 10001 10001 10001 10001 11110
E 11111 10000 10000 11110 10000 10000 11111
F 11111 10000 10000 11110 10000 10000 10000
G 01110 10001 10000 10111 10001 10001 01111
H 10001 10001 10001 11111 10001 10001 10001
I 11111 00100 00100 00100 00100 00100 11111
J 00111 00010 00010 00010 00010 10010 01100
K 10001 10010 10100 11000 10100 10010 10001
L 10000 10000 10000 10000 10000 10000 11111
M 10001 11011 10101 10101 10001 10001 10001
N 10001 11001 10101 10011 10001 10001 10001
O 01110 10001 10001 10001 10001 10001 01110
P 11110 10001 10001 11110 10000 10000 10000
Q 01110 10001 10001 10001 10101 10010 01101
R 11110 10001 10001 11110 10100 10010 10001
S 01111 10000 10000 01110 00001 00001 11110
T 11111 00100 00100 00100 00100 00100 00100
U 10001 10001 10001 10001 10001 10001 01110
V 10001 10001 10001 10001 10001 01010 00100
W 10001 10001 10001 10101 10101 11011 10001
X 10001 10001 01010 00100 01010 10001 10001
Y 10001 10001 01010 00100 00100 00100 00100
Z 11111 00001 00010 00100 01000 10000 11111
0 01110 10001 10011 10101 11001 10001 01110
1 00100 01100 00100 00100 00100 00100 01110
2 01110 10001 00001 00010 00100 01000 11111
3 11111 00010 00100 00010 00001 10001 01110
4 00010 00110 01010 10010 11111 00010 00010
5 11111 10000 11110 00001 00001 10001 01110
6 00110 01000 10000 11110 10001 10001 01110
7 11111 00001 00010 00100 01000 01000 01000
8 01110 10001 10001 01110 10001 10001 01110
9 01110 10001 10001 01111 00001 00010 01100
. 00000 00000 00000 00000 00000 01100 01100
, 00000 00000 00000 00000 01100 00100 01000
- 00000 00000 00000 11111 00000 00000 00000
: 00000 01100 01100 00000 01100 01100 00000
' 00100 00100 00000 00000 00000 00000 00000
( 00010 00100 01000 01000 01000 00100 00010
) 01000 00100 00010 00010 00010 00100 01000
/ 00001 00010 00010 00100 01000 01000 10000
! 00100 00100 00100 00100 00100 00000 00100
? 01110 10001 00001 00110 00100 00000 00100
% 11001 11010 00010 00100 01000 01011 10011
& 01100 10010 10100 01000 10101 10010 01101
"""

FONT = {}
for _line in FONT_SPEC.strip().splitlines():
    _p = _line.split()
    FONT[_p[0]] = [int(r, 2) for r in _p[1:]]
FONT[" "] = [0] * 7

LEAD = {
    "kicker": "LEAD STORY",
    "head": "SURFER KILLED IN SHARK ATTACK OFF AUSTRALIA",
    "body": "A man in his 20s died on Sunday morning after being bitten by a shark while surfing off Narooma, 290 km south of Sydney. Police found human remains and part of his surfboard, and closed beaches in the area.",
    "src": "REUTERS VIA U.S. NEWS - 6 DEC 2026",
    "color": (17, 87, 137),
    "icon": "wave",
}

CARDS = [
    {"head": "TRUMP NAMES MIKE WALTZ AS PRESS SECRETARY",
     "body": "The next White House press secretary was named on Sunday, the day's most followed political story. Source and date are printed with every story on this page.",
     "src": "GROUND NEWS - 6 DEC 2026", "color": (150, 30, 30), "icon": "flag"},
    {"head": "FORT HOOD SHOOTER EXECUTED BY FIRING SQUAD",
     "body": "The man who killed 13 people at the Texas base was executed, the U.S. Army's first firing-squad execution since World War II.",
     "src": "STRAITS TIMES - 6 DEC 2026", "color": (60, 60, 60), "icon": "gavel"},
    {"head": "ERROL MUSK HOSPITALISED IN ROME",
     "body": "Elon Musk's 80-year-old father was admitted to neurological intensive care after a suspected mini-stroke; doctors said his life was not in danger.",
     "src": "REUTERS/STRAITS TIMES - 5 DEC (BG)", "color": (28, 120, 90), "icon": "cross"},
    {"head": "FRANCE TO HALVE RUSSIAN TOURIST VISAS",
     "body": "France will halve the tourist visas it issues to Russians in 2027, its foreign minister said, the latest measure over the war in Ukraine.",
     "src": "AFP/STRAITS TIMES - 5 DEC (BG)", "color": (34, 66, 150), "icon": "drop"},
    {"head": "OPENAI AND ANTHROPIC SHORE UP CRYPTO DEFENCES",
     "body": "Both labs said they are speeding up safeguards after finding weaknesses in the cryptography that protects the internet.",
     "src": "REUTERS/STRAITS TIMES - 5 DEC (BG)", "color": (120, 60, 160), "icon": "key"},
    {"head": "MI6 CHIEF: 600,000 RUSSIAN TROOPS KILLED",
     "body": "Britain's MI6 chief told the Doha Forum that Russia has lost more than 600,000 troops killed and 1.6 million casualties in Ukraine.",
     "src": "TIMES OF ISRAEL - 5 DEC (BG)", "color": (140, 90, 20), "icon": "bars"},
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                base = (yy * self.w) * 3
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        i = base + xx * 3
                        self.buf[i:i + 3] = bytes(color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            span = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - span, yy, 2 * span + 1, 1, color)

    def tri(self, x, y, w, h, color):
        for i in range(h):
            half = int(w * i / max(1, h - 1) / 2)
            self.rect(x + w // 2 - half, y + i, 2 * half + 1, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row, bits in enumerate(glyph):
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale


def wrap(canvas, s, scale, max_px):
    words = s.split()
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if canvas.text_w(trial, scale) <= max_px:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_icon(c, x, y, size, color, kind):
    if kind == "wave":
        for k in range(3):
            yy = y + int(size * 0.25) + k * int(size * 0.22)
            c.rect(x, yy, size, 5, color)
            c.circle(x + size // 4, yy + 2, 4, color)
            c.circle(x + size // 2, yy + 2, 4, color)
            c.circle(x + 3 * size // 4, yy + 2, 4, color)
    elif kind == "flag":
        c.rect(x, y, size, size, color)
        for k in range(0, size, 10):
            c.rect(x, y + k, size, 5, BG)
    elif kind == "gavel":
        c.rect(x, y + size // 2, size, 8, color)
        c.rect(x + size // 2 - 6, y, 12, int(size * 0.6), color)
    elif kind == "cross":
        c.rect(x + size // 2 - 6, y, 12, size, color)
        c.rect(x, y + size // 2 - 6, size, 12, color)
    elif kind == "drop":
        c.tri(x, y, size, int(size * 0.6), color)
        c.circle(x + size // 2, y + int(size * 0.6), size // 3, color)
    elif kind == "key":
        c.circle(x + size // 4, y + size // 3, size // 4, color)
        c.rect(x + size // 4, y + size // 3, int(size * 0.7), 7, color)
    elif kind == "bars":
        for k, hh in enumerate((0.4, 0.7, 1.0)):
            c.rect(x + k * (size // 3), y + int(size * (1 - hh)), size // 4, int(size * hh), color)


def write_png(path, w, h, buf):
    rows = []
    stride = w * 3
    for y in range(h):
        rows.append(b"\x00" + bytes(buf[y * stride:(y + 1) * stride]))
    raw = b"".join(rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    c = Canvas(W, H, BG)
    m = 28
    c.rect(0, 0, W, 8, (17, 17, 17))

    title = "THE DAILY BRIEF"
    c.text((W - c.text_w(title, 5)) // 2, 24, title, 5, INK)
    sub = "SUNDAY 6 DECEMBER 2026 - WORLD NEWS IN ONE PAGE"
    c.text((W - c.text_w(sub, 2)) // 2, 68, sub, 2, GREY)
    c.rect(m, 96, W - 2 * m, 3, INK)

    inner = W - 2 * m
    # lead story
    y = 112
    c.rect(m, y, 10, 250, LEAD["color"])
    x = m + 26
    c.text(x, y, LEAD["kicker"], 2, LEAD["color"])
    y += 24
    for line in wrap(c, LEAD["head"], 4, inner - 40)[:2]:
        c.text(x, y, line, 4, INK)
        y += 34
    draw_icon(c, W - m - 150, 112, 140, LEAD["color"], LEAD["icon"])
    y += 10
    for line in wrap(c, LEAD["body"], 2, inner - 200)[:4]:
        c.text(x, y, line, 2, INK)
        y += 20
    c.text(x, y + 6, LEAD["src"], 2, GREY)
    c.rect(m, 388, inner, 2, (200, 200, 200))

    # six cards, two columns, three rows
    cw = (inner - 20) // 2
    ch = 186
    top = 402
    for i, card in enumerate(CARDS):
        col = i % 2
        row = i // 2
        cx = m + col * (cw + 20)
        cy = top + row * ch
        c.rect(cx, cy, 8, ch - 22, card["color"])
        tx = cx + 20
        yy = cy
        draw_icon(c, cx + cw - 56, cy, 48, card["color"], card["icon"])
        for line in wrap(c, card["head"], 3, cw - 90)[:2]:
            c.text(tx, yy, line, 3, INK)
            yy += 26
        yy += 6
        for line in wrap(c, card["body"], 2, cw - 24)[:3]:
            c.text(tx, yy, line, 2, INK)
            yy += 19
        c.text(tx, cy + ch - 42, card["src"][: (cw - 24) // 12], 2, GREY)

    c.rect(m, H - 42, inner, 2, INK)
    c.text(m, H - 34, "EVERY STORY CARRIES ITS SOURCE AND DATE. (BG) MARKS AN EARLIER DAY.", 2, GREY)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    size = write_png(os.path.join(out, "entry.png"), W, H, c.buf)
    print("wrote entry.png: %d x %d, %d bytes" % (W, H, size))


if __name__ == "__main__":
    main()
