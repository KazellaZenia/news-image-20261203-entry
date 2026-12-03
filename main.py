#!/usr/bin/env python3
"""news-image-20261203: draw Thursday 3 December 2026's world news as one
1024x1024 PNG front page. Pure stdlib, deterministic, no network.

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default ./output/entry.png).
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# --- palette (warm newsprint) ---
PAPER = (247, 240, 221)
INK = (26, 26, 26)
RED = (178, 38, 30)
DARKRED = (140, 28, 22)
NAVY = (31, 58, 95)
BLUE = (52, 98, 150)
TEAL = (18, 110, 105)
GREEN = (46, 125, 50)
GOLD = (201, 149, 40)
CREAM = (255, 250, 235)
WHITE = (255, 255, 255)
GREY = (110, 105, 90)
LIGHT = (232, 222, 198)
SKY = (178, 214, 235)
SEA = (46, 110, 160)
SAND = (226, 205, 160)
ORANGE = (214, 110, 40)

# --- 5x7 vector font (uppercase only; text is uppercased before drawing) ---
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '\u2013': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u00b7': ("00000", "00000", "00000", "01100", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '\u00b0': ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
    '\u2713': ("00000", "00001", "00010", "10100", "01000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(i + (x1 - x0) * 3)] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            d = abs(yy - cy)
            if d > r:
                continue
            dx = int((r * r - d * d) ** 0.5)
            ri = max(0, r - t)
            if d <= ri:
                dxi = int((ri * ri - d * d) ** 0.5)
                self.rect(cx - dx, yy, dx - dxi, 1, c)
                self.rect(cx + dxi + 1, yy, dx - dxi, 1, c)
            else:
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        # scanline fill, pts = [(x,y), ...]
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)

    def tri(self, a, b, c_, col):
        self.poly([a, b, c_], col)

    # --- text ---
    def glyph(self, ch, x, y, s, c):
        g = _G.get(ch)
        if g is None:
            return
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col * s, y + r * s, s, s, c)

    def text(self, s, x, y, sc, c):
        s = s.upper()
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, sc, c)
            cx += 6 * sc
        return cx

    def text_w(self, s, sc):
        return len(s.upper()) * 6 * sc - sc

    def text_c(self, s, cx, y, sc, c):
        self.text(s, cx - self.text_w(s, sc) // 2, y, sc, c)

    def wrap(self, s, sc, width):
        s = s.upper()
        words = s.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_w(trial, sc) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, s, x, y, sc, c, width, lh=None):
        lh = lh or (7 * sc + sc)
        lines = self.wrap(s, sc, width)
        for i, ln in enumerate(lines):
            self.text(ln, x, y + i * lh, sc, c)
        return y + len(lines) * lh


def png_bytes(cv):
    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        return out + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))


def badge(cv, x, y, s=2):
    # green "✓ 3 DEC" verification badge
    w = cv.text_w('\u2713 3 DEC', s) + 10
    h = 7 * s + 8
    cv.rect(x, y, w, h, GREEN)
    cv.text('\u2713 3 DEC', x + 5, y + 4, s, WHITE)
    return w

# --- flat illustrations, one per story (drawn in the given box) ---

def illo_train(cv, x, y, w, h):
    # Kim in Beijing: armoured train + two flags under a red sun
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w // 2 + 40, y + 18, 12, RED)
    cv.rect(x, y + h - 26, w, 26, (90, 120, 70))
    # flags on poles
    for i, col in enumerate((RED, (200, 40, 40))):
        fx = x + 18 + i * 34
        cv.vline(fx, y + 8, 34, INK, 2)
        cv.rect(fx + 2, y + 8, 24, 15, col)
        cv.disc(fx + 8, y + 15, 3, GOLD)
    # train body
    tx, ty, tw, th = x + 14, y + h - 78, w - 28, 46
    cv.rect(tx, ty, tw, th, (40, 40, 48))
    cv.rect(tx, ty, tw, 8, RED)
    for i in range(5):
        cv.rect(tx + 12 + i * (tw // 5), ty + 14, tw // 6, 16, (200, 225, 240))
    for i in range(4):
        cv.disc(tx + 26 + i * (tw // 4), ty + th + 4, 7, INK)
    cv.rect(x, ty + th + 12, w, 4, INK)


def illo_boat(cv, x, y, w, h):
    # 224 dead off Mauritania: small boat on heavy waves
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h // 2, w, h // 2, SEA)
    for k in range(3):
        yy = y + h // 2 + 8 + k * 14
        for xx in range(0, w, 26):
            cv.line(x + xx, yy, x + xx + 13, yy - 6, WHITE, 2)
            cv.line(x + xx + 13, yy - 6, x + xx + 26, yy, WHITE, 2)
    bx, by = x + w // 2 - 46, y + h // 2 - 26
    cv.poly([(bx, by + 16), (bx + 92, by + 16), (bx + 78, by + 34),
             (bx + 14, by + 34)], (120, 70, 30))
    cv.rect(bx + 30, by - 2, 34, 18, (240, 235, 220))
    cv.line(bx + 46, by - 2, bx + 46, by - 22, INK, 2)
    cv.tri((bx + 46, by - 22), (bx + 46, by - 4), (bx + 66, by - 4), RED)
    cv.disc(x + 24, y + 18, 12, GOLD)


def illo_quake(cv, x, y, w, h):
    # 7.5 quake off Alaska: seismograph zigzag + cracked mountains
    cv.rect(x, y, w, h, (235, 228, 205))
    cv.poly([(x, y + h), (x + w // 4, y + 18), (x + w // 2, y + h),
             (x + 3 * w // 4, y + 26), (x + w, y + h)], (120, 130, 145))
    cv.poly([(x + w // 4, y + 18), (x + w // 3, y + 34), (x + w // 5, y + 40)],
            WHITE)
    # seismograph strip
    sy = y + h - 46
    cv.rect(x + 8, sy, w - 16, 34, WHITE)
    pts = []
    import math
    for i in range(0, w - 16):
        v = int(10 * math.sin(i * 0.28) * (1 if i % 37 else 3))
        pts.append((x + 8 + i, sy + 17 + v))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 2)


def illo_embassy(cv, x, y, w, h):
    # Kyiv: columned embassy + German flag, smoke
    cv.rect(x, y, w, h, (210, 205, 190))
    bx, by, bw, bh = x + w // 2 - 52, y + 22, 104, h - 40
    cv.rect(bx, by, bw, 14, NAVY)
    cv.tri((bx - 6, by), (bx + bw + 6, by), (bx + bw // 2, by - 16), NAVY)
    for i in range(4):
        cv.rect(bx + 10 + i * 24, by + 14, 10, bh - 14, CREAM)
    cv.rect(bx, by + bh - 4, bw, 4, NAVY)
    # German flag: black-red-gold
    fx = x + 16
    cv.vline(fx, y + 12, 44, INK, 2)
    cv.rect(fx + 2, y + 12, 26, 7, INK)
    cv.rect(fx + 2, y + 19, 26, 7, RED)
    cv.rect(fx + 2, y + 26, 26, 7, GOLD)


def illo_un(cv, x, y, w, h):
    # UN report: blue emblem disc
    cv.rect(x, y, w, h, (200, 220, 235))
    cx, cy, r = x + w // 2, y + h // 2 + 2, min(w, h) // 2 - 8
    cv.disc(cx, cy, r, BLUE)
    cv.disc(cx, cy, r - 12, WHITE)
    cv.disc(cx, cy, r - 20, BLUE)
    for k in range(-2, 3):
        cv.line(cx - r + 22, cy + k * 8, cx + r - 22, cy + k * 8, WHITE, 1)
    cv.line(cx, cy - r + 20, cx, cy + r - 20, WHITE, 1)
    cv.ring(cx, cy, r - 4, WHITE, 2)


def illo_clinic(cv, x, y, w, h):
    # Gaza clinic: white clinic + red cross
    cv.rect(x, y, w, h, (225, 215, 195))
    cv.rect(x + 14, y + 30, w - 28, h - 44, WHITE)
    cv.rect(x + 14, y + 30, w - 28, 10, RED)
    ccx = x + w // 2 - 34
    cv.rect(ccx - 16, y + 46, 32, 12, RED)
    cv.rect(ccx - 6, y + 36, 12, 32, RED)
    cv.rect(x + w // 2 - 14, y + h - 22, 28, 8, INK)
    for i in range(3):
        cv.rect(x + 24 + i * ((w - 48) // 3), y + h - 34, 12, 12, SKY)


def illo_parliament(cv, x, y, w, h):
    # India: domed parliament + tricolour stripe
    cv.rect(x, y, w, h, (240, 225, 200))
    cv.rect(x, y + h - 10, w, 10, (150, 100, 60))
    cx = x + w // 2
    cv.disc(cx, y + 26, 22, (200, 90, 40))
    cv.rect(cx - 22, y + 26, 44, 8, (200, 90, 40))
    cv.rect(cx - 52, y + 34, 104, h - 52, (250, 244, 225))
    for i in range(5):
        cv.rect(cx - 46 + i * 20, y + 44, 9, h - 62, (180, 160, 120))
    cv.rect(x + 8, y + 8, w - 16, 6, (230, 120, 40))
    cv.rect(x + 8, y + 14, w - 16, 6, WHITE)
    cv.rect(x + 8, y + 20, w - 16, 6, (30, 130, 60))


def illo_crack(cv, x, y, w, h):
    # Mexico quake: cracked ground, leaning buildings
    cv.rect(x, y, w, h, (235, 220, 190))
    cv.rect(x + 12, y + 26, 34, h - 52, (150, 110, 80))
    cv.rect(x + w - 52, y + 14, 40, h - 40, (170, 120, 85))
    cv.line(x + w - 52, y + 14, x + w - 38, y + h - 26, INK, 2)
    cv.rect(x, y + h - 26, w, 26, (120, 95, 60))
    pts = [(x + 10, y + h - 26), (x + w // 4, y + h - 12),
           (x + w // 2, y + h - 26), (x + 3 * w // 4, y + h - 10),
           (x + w - 8, y + h - 26)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], INK, 3)


def illo_thermo(cv, x, y, w, h):
    # Climate: thermometer past +2C, small sun bottom-left
    cv.rect(x, y, w, h, (250, 235, 205))
    cv.disc(x + 16, y + h - 12, 8, ORANGE)
    cx = x + w // 2
    cv.rect(cx - 9, y + 10, 18, h - 34, WHITE)
    cv.rect(cx - 9, y + 10, 18, h - 34, INK)  # placeholder overwritten below
    cv.rect(cx - 8, y + 11, 16, h - 36, WHITE)
    cv.rect(cx - 5, y + h - 34, 10, 22, RED)
    cv.disc(cx, y + h - 14, 13, RED)
    cv.disc(cx, y + h - 14, 8, (255, 120, 90))
    cv.text('+2C', x + 10, y + 10, 3, RED)


def illo_bridge(cv, x, y, w, h):
    # Ecoduct: green wildlife bridge over a road, deer on top
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 12, w, 12, (70, 70, 70))
    for i in range(6):
        cv.rect(x + 12 + i * (w // 6), y + h - 6, 18, 2, GOLD)
    # bridge deck with grass top
    cv.rect(x, y + 16, w, 10, (60, 120, 50))
    cv.rect(x, y + 14, w, 3, (90, 150, 70))
    # trees at the ends
    for tx in (x + 12, x + w - 18):
        cv.rect(tx, y + 6, 4, 10, (120, 80, 40))
        cv.disc(tx + 2, y + 5, 7, GREEN)
    # deer standing on the bridge
    dx, dy = x + w // 2 - 12, y + 6
    cv.rect(dx, dy, 20, 6, (120, 85, 50))
    cv.rect(dx + 16, dy - 4, 6, 6, (120, 85, 50))
    cv.rect(dx + 2, dy + 6, 3, 3, (120, 85, 50))
    cv.rect(dx + 15, dy + 6, 3, 3, (120, 85, 50))


def illo_elephant(cv, x, y, w, h):
    # Botswana elephants: grey elephant on savanna
    cv.rect(x, y, w, h, (240, 225, 190))
    cv.disc(x + w - 24, y + 18, 12, GOLD)
    cv.rect(x, y + h - 18, w, 18, (200, 170, 110))
    ex, ey = x + w // 2 - 34, y + 8
    cv.disc(ex + 34, ey + 16, 15, (140, 140, 140))   # body
    cv.disc(ex + 48, ey + 12, 9, (140, 140, 140))    # head
    cv.disc(ex + 43, ey + 8, 6, (120, 120, 120))     # ear
    cv.rect(ex + 55, ey + 14, 5, 14, (140, 140, 140))  # trunk
    cv.disc(ex + 50, ey + 10, 1, INK)                 # eye
    for lx in (ex + 22, ex + 30, ex + 40, ex + 46):
        cv.rect(lx, ey + 28, 5, h - ey - 30, (140, 140, 140))
    cv.line(ex + 20, ey + 16, ex + 12, ey + 12, (140, 140, 140), 3)


def illo_book(cv, x, y, w, h):
    # Word of the year: open dictionary
    cv.rect(x, y, w, h, (235, 225, 210))
    cx, cy = x + w // 2, y + h // 2 + 4
    cv.poly([(cx - 52, cy - 26), (cx, cy - 18), (cx, cy + 22), (cx - 52, cy + 14)],
            (250, 244, 225))
    cv.poly([(cx + 52, cy - 26), (cx, cy - 18), (cx, cy + 22), (cx + 52, cy + 14)],
            (240, 232, 210))
    cv.line(cx, cy - 18, cx, cy + 22, INK, 2)
    for k in range(3):
        cv.line(cx - 46, cy - 14 + k * 9, cx - 8, cy - 10 + k * 9, GREY, 1)
        cv.line(cx + 8, cy - 10 + k * 9, cx + 46, cy - 14 + k * 9, GREY, 1)


def illo_capitol(cv, x, y, w, h):
    # US budget: capitol dome + dollar
    cv.rect(x, y, w, h, (215, 225, 238))
    cx = x + w // 2
    cv.disc(cx, y + 24, 20, WHITE)
    cv.rect(cx - 20, y + 24, 40, 8, WHITE)
    cv.rect(cx - 44, y + 32, 88, h - 50, WHITE)
    for i in range(5):
        cv.rect(cx - 38 + i * 17, y + 42, 8, h - 60, (180, 190, 205))
    cv.rect(cx - 48, y + h - 20, 96, 6, NAVY)
    cv.text('$', x + 8, y + 8, 4, GREEN)


ILLOS = [illo_train, illo_boat, illo_quake, illo_embassy, illo_un, illo_clinic,
         illo_parliament, illo_crack, illo_thermo, illo_bridge, illo_elephant,
         illo_book, illo_capitol]

# --- content (all verified 3 Dec 2026; Buffett/Caine died 1 Dec: strip only) ---

BIG = [
    ("KIM IN BEIJING",
     "FIRST STATE VISIT IN 15 YEARS, BY ARMOURED TRAIN.",
     RED),
    ("224 DEAD OFF MAURITANIA",
     "MIGRANT BOAT SINKS; HUNDREDS FEARED DEAD.",
     NAVY),
    ("7.5 QUAKE, TSUNAMI WARNING",
     "STRONG QUAKE STRIKES NEAR ALASKA'S ALEUTIAN ISLANDS.",
     TEAL),
]

SMALL = [
    ("KYIV HIT", "RUSSIAN ATTACKS KILL 24; EMBASSY DAMAGED.", DARKRED),
    ("UN: WAR CRIMES", "UN: WAR CRIMES IN LEBANON, SAYS REPORT.", BLUE),
    ("GAZA CLINIC HIT", "STRIKE KILLS TWO MSF STAFF AT GAZA CLINIC.", RED),
    ("INDIA: 850 SEATS", "DELIMITATION BILL: 850 SEATS, 33% FOR WOMEN.", ORANGE),
    ("MEXICO SHAKEN", "6.8 QUAKE RATTLES SOUTH, FELT IN CAPITAL.", TEAL),
    ("NOVEMBER +2C", "FIRST MONTH 2C ABOVE PRE-INDUSTRIAL.", ORANGE),
    ("WILDLIFE BRIDGE", "WORLD'S LARGEST ECODUCT OPENS IN CALIFORNIA.", GREEN),
    ("ELEPHANTS DIE", "AT LEAST 41 DIE IN BOTSWANA'S KALAHARI.", GREY),
    ("WORD OF THE YEAR", "OXFORD NAMES 'SLOPAGANDA' WORD OF 2026.", NAVY),
    ("US BUDGET $1.5TN", "TRUMP SEEKS $1.5 TRILLION MILITARY BUDGET.", GREEN),
]

TICKER = [
    "BRENT CRUDE ABOVE $96 AMID HORMUZ FEARS",
    "PANTONE NAMES 'AQUA SPLASH' 2027 COLOUR",
    "CALIFORNIA SUES KALSHI OVER SPORTS BETS",
    "DRC HALTS COBALT EXPORTS",
    "NVIDIA 200,000+ GPU BUILDOUT IN ISRAEL",
    "OPENAI COUNTERSUES APPLE",
    "INDIA-NZ TEST ENDS IN A DRAW",
    "TATA SONS APPROVES RS 11,500 CRORE FOR AIR INDIA",
]

NUMBERS = [
    ("224", "DEAD OFF", "MAURITANIA"),
    ("7.5", "QUAKE OFF", "ALASKA"),
    ("24", "KILLED", "IN KYIV"),
    ("2", "MSF STAFF", "IN GAZA"),
    ("850", "SEATS IN", "PARLIAMENT"),
    ("+2\u00b0C", "NOVEMBER", "WARMING"),
]

REGIONS = [
    ("N AMERICA", NAVY), ("LATIN AM.", TEAL), ("EUROPE", RED),
    ("AFRICA", GOLD), ("MID EAST", BLUE), ("ASIA", GREEN),
    ("OCEANIA", DARKRED),
]

STORY_COUNT = len(BIG) + len(SMALL) + len(TICKER)  # 21


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.hline(0, 0, W, RED, 6)
    cv.text_c("THE WORLD IN ONE DAY", W // 2, 16, 8, INK)
    cv.hline(16, 82, W - 32, INK, 2)
    cv.text_c("THURSDAY 3 DECEMBER 2026", W // 2, 92, 5, RED)
    cv.text_c("%d STORIES \u00b7 7 REGIONS \u00b7 ONE DAY" % STORY_COUNT,
              W // 2, 134, 3, INK)
    cv.hline(16, 162, W - 32, INK, 3)
    # 6-number strip
    bw = 162
    for i, (num, l1, l2) in enumerate(NUMBERS):
        x = 16 + i * (bw + 4)
        cv.rect(x, 170, bw, 66, CREAM)
        cv.rect(x, 170, bw, 66, INK)  # border via outline below
        cv.rect(x + 1, 171, bw - 2, 64, CREAM)
        cv.text_c(num, x + bw // 2, 176, 4, RED)
        cv.text_c(l1, x + bw // 2, 206, 2, INK)
        cv.text_c(l2, x + bw // 2, 221, 2, INK)
    # region bar
    rw = 992 // 7
    for i, (name, col) in enumerate(REGIONS):
        x = 16 + i * rw
        wseg = rw if i < 6 else 992 - 6 * rw
        cv.rect(x, 242, wseg, 26, col)
        cv.text_c(name, x + wseg // 2, 249, 2, WHITE)
    # 3 big leads
    for i, (head, brief, col) in enumerate(BIG):
        x = 16 + i * 330
        wcol = 322
        ILLOS[i](cv, x, 274, wcol, 128)
        badge(cv, x + wcol - 98, 280, 2)
        cv.rect(x, 410, wcol, 6, col)
        y = 424
        for ln in cv.wrap(head, 4, wcol):
            cv.text(ln, x, y, 4, INK)
            y += 29
        cv.para(brief, x, 512, 2, INK, wcol, 13)
    # 10 small leads, 2 rows x 5
    for r in range(2):
        for c in range(5):
            k = r * 5 + c
            head, brief, col = SMALL[k]
            x = 16 + c * 199
            y0 = 546 + r * 146
            ILLOS[3 + k](cv, x, y0, 196, 48)
            badge(cv, x + 196 - 98, y0 + 4, 2)
            cv.rect(x, y0 + 52, 196, 4, col)
            y = y0 + 60
            for ln in cv.wrap(head, 3, 196):
                cv.text(ln, x, y, 3, INK)
                y += 22
            cv.para(brief, x, y0 + 106, 2, INK, 196, 13)
    # ticker
    cv.hline(16, 838, W - 32, INK, 2)
    tick = "ALSO TODAY: " + " \u00b7 ".join(TICKER)
    cv.para(tick, 16, 846, 2, INK, 992, 15)
    # date check strip (1 Dec items, explicitly dated)
    cv.rect(16, 908, W - 32, 42, (250, 230, 220))
    cv.rect(16, 908, 6, 42, RED)
    cv.text("DATE CHECK \u2014 1 DEC: BUFFETT, 96, AND CAINE, 93, DIED; TRIBUTES CONTINUE.",
            30, 914, 2, DARKRED)
    cv.text("CHINA SPACE-WEAPON TEST: OCTOBER, REPORTED 1 DEC \u2014 NOT 3 DEC NEWS.",
            30, 931, 2, DARKRED)
    # footer
    cv.hline(16, 958, W - 32, INK, 2)
    cv.text_c("SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 AL JAZEERA \u00b7 UN \u2014 ORIGINAL DRAWINGS",
              W // 2, 966, 2, GREY)
    cv.text_c("ALL STORIES FIRST REPORTED ON THURSDAY 3 DECEMBER 2026",
              W // 2, 986, 2, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    data = png_bytes(build())
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
