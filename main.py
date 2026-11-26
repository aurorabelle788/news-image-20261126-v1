#!/usr/bin/env python3
"""news-image-20261126-v1: The World Today - Thursday 26 November 2026.

Draws a newspaper-style front page summing up the world news of
Thursday 26 November 2026 and writes it to /output/entry.png.

Pure standard library: the image is drawn pixel by pixel with an
embedded 5x7 bitmap font and encoded as PNG with zlib + struct.
No network, no randomness, no timestamps in the output - two runs
produce byte-identical files.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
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
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * char_width(scale) - scale


# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = color * (x1 - x0)
            self.pix[base:base + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch, BLANK)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            self.draw_char(ch, cx, y, scale, color)
            cx += char_width(scale)
        return cx

    def text_centered(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def wrap(self, s, max_width, scale):
        """Greedy word wrap; returns list of lines that fit max_width."""
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return out

# ------------------------------------------------------------- colours
PAPER = bytes((248, 244, 232))
WHITE = bytes((255, 255, 255))
INK = bytes((26, 26, 26))
NAVY = bytes((20, 33, 61))
RED = bytes((185, 28, 28))
GREY = bytes((90, 90, 90))
LIGHTGREY = bytes((210, 205, 190))
GREEN = bytes((22, 101, 52))
AMBER = bytes((146, 64, 14))
LEADBG = bytes((255, 255, 255))

# ------------------------------------------------------------- stories
# Every story happened or was first reported on Thursday 26 Nov 2026.
# Tag: CONFIRMED = reported as established fact; CLAIM = a party's
# claim, reported as such, not yet independently confirmed.
LEAD = {
    "kicker": "TRADE - WASHINGTON",
    "headline": "US UNVEILS SWEEPING NEW TARIFFS ON 14 PARTNERS",
    "summary": (
        "Washington proposes tariffs on 14 economies including China, "
        "the EU, India and Japan. China faces up to 40%, India 25%. "
        "Partners reject the plan."
    ),
    "source": "REUTERS",
    "tag": "CONFIRMED",
}

# (kicker, headline, summary, source, tag)
STORIES = [
    ("GULF - RIYADH", "HOUTHIS HIT SAUDI REFINERY AND PORTS",
     "Houthis claim strikes on Ras Tanura and Red Sea ports. Oil nears "
     "$95.",
     "REUTERS", "CLAIM"),
    ("IRAN - TEHRAN", "US TELLS CITIZENS TO LEAVE IRAN",
     "Washington warns hostilities could escalate fast. Israel can "
     "strike alone.",
     "EURONEWS", "CONFIRMED"),
    ("UKRAINE - KYIV", "UKRAINE HITS AIRBASE; KYIV SHELLED",
     "Kyiv says five jets hit at Savasleyka. Russia hits Kyiv and grain "
     "ships.",
     "REUTERS", "CONFIRMED"),
    ("GAZA", "ISRAELI STRIKES KILL HAMAS OFFICIAL",
     "At least 16 killed in a third straight night of strikes despite "
     "the ceasefire.",
     "AL JAZEERA", "CONFIRMED"),
    ("MARKETS - NEW YORK", "AI SELL-OFF PUSHES NASDAQ TO BEAR EDGE",
     "Nasdaq falls 2% and nears bear territory, down 20% from its peak.",
     "REUTERS", "CONFIRMED"),
    ("TECH - SANTA CLARA", "HUANG BACK AT NVIDIA AMID US SCRUTINY",
     "Huang returns as chief after 11 days out. Nvidia halts shipments.",
     "REUTERS", "CONFIRMED"),
    ("SPACE - WASHINGTON", "FCC CLEARS 1M-SATELLITE SPACEX PLAN",
     "FCC approves one million satellites for data centres. Amazon "
     "opposed.",
     "BBC", "CONFIRMED"),
    ("EUROPE - BRUSSELS", "EU LEADERS CLASH OVER UKRAINE LOAN",
     "Leaders split over a 45bn euro Ukraine loan and a two trillion "
     "euro budget.",
     "THE GUARDIAN", "CONFIRMED"),
    ("ENERGY - LONDON", "UK ENERGY BILLS TO JUMP 26% IN JANUARY",
     "Ofgem raises the cap. A typical bill rises to 2,166 pounds in "
     "January.",
     "BBC", "CONFIRMED"),
    ("TECH - NEW YORK", "HUAWEI GUILTY OF STEALING US SECRETS",
     "Jury convicts Huawei on 10 of 12 counts, including fraud and "
     "theft.",
     "BBC", "CONFIRMED"),
    ("ASIA - PYONGYANG", "KIM VOWS WIDER NUCLEAR DEPLOYMENT",
     "Kim tours nuclear sites and orders tactical weapons spread wider.",
     "CNBC", "CONFIRMED"),
    ("SPACE - TIANGONG", "FIRST PAKISTANI ASTRONAUT IN ORBIT",
     "Muhammad Zeeshan Ali is the first foreigner aboard China's "
     "station.",
     "THE GUARDIAN", "CONFIRMED"),
    ("HEALTH - DR CONGO", "DR CONGO EBOLA CASES PASS 12,000",
     "Cases pass 12,000 in the worst outbreak yet. Fighting displaces "
     "health workers.",
     "AL JAZEERA", "CONFIRMED"),
    ("AFRICA - CAPE TOWN", "COURT THROWS OUT RAMAPHOSA REPORT",
     "Court voids the report behind the bid to impeach Ramaphosa.",
     "AFRICANEWS", "CONFIRMED"),
    ("CONFLICT - SUDAN", "DRONE STRIKES KILL 15 IN SUDAN",
     "Drone attacks kill at least 15 in Blue Nile. War threatens "
     "harvests.",
     "AL JAZEERA", "CONFIRMED"),
]

TIMELINE_HOURS = ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "24:00"]
TIMELINE_ZONES = ["ASIA WAKES", "EUROPE MIDDAY", "AMERICAS EVENING"]


def tag_box(cv, x, y, tag):
    color = GREEN if tag == "CONFIRMED" else AMBER
    w = text_width(tag, 1) + 10
    cv.rect(x, y, w, 13, color)
    cv.text(tag, x + 5, y + 3, 1, WHITE)
    return w


def draw_story(cv, x, y, w, story, scale_head=2):
    kicker, headline, summary, source, tag = story
    cv.text(kicker, x, y, 1, RED)
    tw = tag_box(cv, x + w - (text_width(tag, 1) + 10), y - 1, tag)
    y += 15
    lines = cv.wrap(headline, w, scale_head)
    for ln in lines[:2]:
        cv.text(ln, x, y, scale_head, INK)
        y += 7 * scale_head + 3
    for ln in cv.wrap(summary, w, 2)[:2]:
        cv.text(ln, x, y, 2, INK)
        y += 7 * 2 + 2
    cv.text("SOURCE: " + source, x, y, 1, GREY)
    return y + 11


def main():
    cv = Canvas(W, H, PAPER)
    mx = 28  # page margin
    cw = W - 2 * mx  # content width

    # ---- masthead
    y = 18
    cv.text_centered("THE WORLD TODAY", W // 2, y, 6, NAVY)
    y += 7 * 6 + 8
    cv.hline(mx, y, cw, RED, 4)
    y += 10
    cv.text_centered("THURSDAY 26 NOVEMBER 2026", W // 2, y, 3, RED)
    y += 7 * 3 + 6
    cv.text_centered("THE DAY'S WORLD NEWS - IN ONE PAGE", W // 2, y, 2, GREY)
    y += 7 * 2 + 10

    # ---- UTC timeline strip
    strip_y = y
    cv.rect(mx, strip_y, cw, 46, NAVY)
    cv.text("UTC", mx + 8, strip_y + 6, 2, WHITE)
    for i, hr in enumerate(TIMELINE_HOURS):
        hx = mx + 70 + i * (cw - 90) // 6
        cv.vline(hx, strip_y + 6, 34, WHITE, 1)
        cv.text(hr, hx - text_width(hr, 1) // 2, strip_y + 26, 1, WHITE)
    zone_w = (cw - 70) // 3
    for i, zn in enumerate(TIMELINE_ZONES):
        cv.text(zn, mx + 70 + i * zone_w + 8, strip_y + 6, 1,
                bytes((180, 200, 230)))
    y = strip_y + 46 + 12

    # ---- lead story
    lead_y = y
    cv.rect(mx, lead_y, cw, 122, LEADBG)
    cv.rect(mx, lead_y, cw, 122, INK)  # border: overwritten below
    cv.rect(mx + 1, lead_y + 1, cw - 2, 120, LEADBG)
    lx = mx + 14
    ly = lead_y + 12
    cv.text(LEAD["kicker"], lx, ly, 2, RED)
    tag_box(cv, lx + cw - 28 - (text_width(LEAD["tag"], 1) + 10), ly - 2,
            LEAD["tag"])
    ly += 7 * 2 + 6
    for ln in cv.wrap(LEAD["headline"], cw - 28, 3)[:2]:
        cv.text(ln, lx, ly, 3, NAVY)
        ly += 7 * 3 + 3
    for ln in cv.wrap(LEAD["summary"], cw - 28, 2)[:2]:
        cv.text(ln, lx, ly, 2, INK)
        ly += 7 * 2 + 2
    cv.text("SOURCE: " + LEAD["source"], lx, ly + 2, 2, GREY)
    y = lead_y + 122 + 12

    # ---- story grid: 2 columns, 8 rows left / 7 right
    col_w = (cw - 16) // 2
    left = STORIES[:8]
    right = STORIES[8:]
    row_h = (H - 34 - y) // 8
    for col_x, col in ((mx, left), (mx + col_w + 16, right)):
        slot_y = y
        for st in col:
            draw_story(cv, col_x, slot_y, col_w, st)
            slot_y += row_h

    # ---- footer
    fy = H - 26
    cv.hline(mx, fy, cw, NAVY, 2)
    cv.text("ALL STORIES REPORTED ON THURSDAY 26 NOVEMBER 2026 - "
            "SOURCES AS SHOWN", mx, fy + 7, 1, GREY)
    cv.text("MAKE.FUN NEWS-IMAGE-20261126", mx + cw -
            text_width("MAKE.FUN NEWS-IMAGE-20261126", 1), fy + 7, 1, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
