#!/usr/bin/env python3
"""World News - 27 November 2026.

Renders one 1024x1024 news summary image (entry.png) from six real
headlines of Friday 27 November 2026. Python 3.13 stdlib only: the
5x7 pixel font and the PNG encoder are both hand-written here.
Deterministic: same input -> byte-identical output.
"""

import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG = (13, 21, 36)
PANEL = (19, 30, 50)
PANEL_LINE = (47, 64, 94)
WHITE = (242, 245, 249)
MUTED = (138, 151, 168)
ACCENT = (56, 189, 248)
CHIP = (24, 38, 62)
CHIP_LINE = (64, 86, 120)

ACCENTS = [
    (56, 189, 248),   # sky blue   - SpaceX
    (251, 191, 36),   # amber      - storm
    (248, 113, 113),  # red        - Kuwait
    (74, 222, 128),   # green      - Trump/Putin
    (167, 139, 250),  # violet     - UK migration
    (45, 212, 191),   # teal       - New Zealand
]

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, top row first, bit 4 = leftmost column.
_G = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}
FONT = {ch: tuple(int(r, 2) for r in rows) for ch, rows in _G.items()}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw text at pixel coords; returns width drawn."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    for dy in range(scale):
                        for dx in range(scale):
                            px[cx + col * scale + dx, y + row * scale + dy] = color
        cx += 6 * scale
    return cx - x - scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w px."""
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = {}
        for yy in range(h):
            for xx in range(w):
                self.px[xx, yy] = bg

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if 0 <= xx < self.w and 0 <= yy < self.h:
                    self.px[xx, yy] = color

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            self.rect(x, y, thick, thick, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    if 0 <= xx < self.w and 0 <= yy < self.h:
                        self.px[xx, yy] = color

    def text(self, x, y, s, scale, color):
        return draw_text(self.px, x, y, s, scale, color)

    def text_center(self, y, s, scale, color):
        w = text_width(s, scale)
        self.text((self.w - w) // 2, y, s, scale, color)


# ---------------------------------------------------------------- icons
def icon_satellite(c, x, y, color):
    # body + two solar panels + dish arm
    c.rect(x + 24, y + 22, 16, 20, color)
    c.rect(x + 2, y + 26, 20, 10, color)
    c.rect(x + 42, y + 26, 20, 10, color)
    c.line(x + 32, y + 42, x + 24, y + 56, color, 3)
    c.circle(x + 22, y + 58, 5, color)


def icon_storm(c, x, y, color):
    # cloud + lightning bolt
    c.rect(x + 12, y + 20, 40, 16, color)
    c.circle(x + 22, y + 24, 10, color)
    c.circle(x + 42, y + 22, 12, color)
    c.line(x + 34, y + 38, x + 26, y + 54, color, 4)
    c.line(x + 26, y + 54, x + 34, y + 54, color, 4)
    c.line(x + 34, y + 54, x + 28, y + 64, color, 4)


def icon_drone(c, x, y, color):
    # body + 4 arms + 4 rotors
    c.rect(x + 26, y + 26, 12, 12, color)
    c.line(x + 14, y + 16, x + 26, y + 28, color, 3)
    c.line(x + 50, y + 16, x + 38, y + 28, color, 3)
    c.line(x + 14, y + 48, x + 26, y + 36, color, 3)
    c.line(x + 50, y + 48, x + 38, y + 36, color, 3)
    for rx, ry in ((12, 12), (52, 12), (12, 52), (52, 52)):
        c.circle(x + rx, y + ry, 5, color)


def icon_deal(c, x, y, color):
    # document with folded corner + text lines
    c.rect(x + 16, y + 10, 32, 44, color)
    c.rect(x + 40, y + 10, 8, 8, BG)
    c.rect(x + 22, y + 20, 20, 3, BG)
    c.rect(x + 22, y + 28, 20, 3, BG)
    c.rect(x + 22, y + 36, 14, 3, BG)


def icon_chart_down(c, x, y, color):
    # axes + descending trend line + arrowhead
    c.vline(x + 12, y + 10, 46, color)
    c.hline(x + 12, y + 54, 44, color)
    c.line(x + 16, y + 18, x + 28, y + 28, color, 3)
    c.line(x + 28, y + 28, x + 40, y + 38, color, 3)
    c.line(x + 40, y + 38, x + 52, y + 50, color, 3)
    c.line(x + 52, y + 50, x + 44, y + 50, color, 3)
    c.line(x + 52, y + 50, x + 52, y + 42, color, 3)


def icon_ballot(c, x, y, color):
    # ballot box + slot + checkmark (check in BG so it reads on the box)
    c.rect(x + 14, y + 26, 36, 30, color)
    c.rect(x + 24, y + 20, 16, 6, BG)
    c.line(x + 22, y + 40, x + 28, y + 48, BG, 4)
    c.line(x + 28, y + 48, x + 44, y + 30, BG, 4)
    c.rect(x + 30, y + 8, 6, 10, color)


ICONS = [icon_satellite, icon_storm, icon_drone,
         icon_deal, icon_chart_down, icon_ballot]

# ---------------------------------------------------------------- stories
# Six real headlines from Friday 27 November 2026, verified by web search.
STORIES = [
    ("FCC CLEARS SPACEX TO LAUNCH 1 MILLION ORBITAL DATA-CENTER SATELLITES",
     "FCC - GIZMODO - NPR"),
    ("THANKSGIVING STORM BATTERS EASTERN US; 900,000+ WITHOUT POWER",
     "THE TIMES OF INDIA"),
    ("TWO ITALIANS KILLED IN IRANIAN DRONE ATTACK ON KUWAIT",
     "THE HINDU"),
    ('TRUMP: PUTIN "WOULD LIKE TO MAKE A DEAL" TO END UKRAINE WAR',
     "ANI - GLOBAL JOURNAL"),
    ("UK NET MIGRATION FALLS TO LOWEST SINCE 1997",
     "THE NEW YORK TIMES"),
    ("NEW ZEALAND: OFFICIAL COUNT PUTS LABOUR AT 29.88%, NATIONAL ON 40 SEATS",
     "APPISTOS"),
]


def render():
    c = Canvas(W, H, BG)

    # header
    c.text_center(34, "WORLD NEWS", 5, WHITE)
    c.text_center(88, "FRIDAY, 27 NOVEMBER 2026", 2, MUTED)
    c.rect(0, 118, W, 4, ACCENT)

    # six story rows
    y = 140
    for i, (headline, source) in enumerate(STORIES):
        accent = ACCENTS[i]
        # panel
        c.rect(16, y, W - 32, 120, PANEL)
        c.rect(16, y, 6, 120, accent)
        # icon chip (96x96, text starts at x=152 -> 24px gap to chip edge)
        c.rect(32, y + 12, 96, 96, CHIP)
        c.rect(32, y + 12, 96, 2, CHIP_LINE)
        c.rect(32, y + 106, 96, 2, CHIP_LINE)
        c.rect(32, y + 12, 2, 96, CHIP_LINE)
        c.rect(126, y + 12, 2, 96, CHIP_LINE)
        ICONS[i](c, 32 + 16, y + 12 + 16, accent)
        # headline, wrapped to at most 2 lines at scale 3
        lines = wrap_text(headline, 3, 840)[:2]
        ty = y + 18
        for ln in lines:
            c.text(152, ty, ln, 3, WHITE)
            ty += 28
        # source tag
        c.text(152, y + 88, source, 2, MUTED)
        y += 128

    # footer
    c.text_center(968, "SOURCES: FCC - GIZMODO - NPR - THE HINDU - TIMES OF INDIA - ANI - NYT - APPISTOS",
                  1, MUTED)
    return c


# ---------------------------------------------------------------- PNG writer
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, c):
    raw = bytearray()
    for yy in range(c.h):
        raw.append(0)
        for xx in range(c.w):
            r, g, b = c.px[xx, yy]
            raw += bytes((r, g, b))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    canvas = render()
    write_png("entry.png", canvas)
    print("wrote entry.png 1024x1024")


if __name__ == "__main__":
    main()
