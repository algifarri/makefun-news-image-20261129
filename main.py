# SPDX-License-Identifier: MIT
# makefun-news-image-20261129: a one-page newspaper front page summing up
# Sunday 29 November 2026 in one image.
#
# Deterministic, standard-library-only Python 3.13 program. It draws the
# whole 1024x1024 image by hand into an RGB buffer (a hand-rolled 5x7
# bitmap font, integer bitmasks, no fonts on disk) and encodes it as PNG
# with zlib. No network, no timestamps, no randomness, no files read:
# running it twice writes byte-identical bytes.
#
# Stories (all verified as reported on Sunday 29 November 2026):
#   HERO   Spain votes in a snap general election (polls 9am-8pm, 38.7m
#          voters, 350 Congress seats; PP leads final polls).
#   TAIWAN Results announced 29 Nov: KMT wins 11 of 22 mayoral posts to
#          the DPP's 10; nuclear referendum passes, 62% yes.
#   ISRAEL Netanyahu offers ex-general Eisenkot first turn as PM in a
#          rotation unity government; talks due 29 Nov.
#   SAUDI  Riyadh says it intercepted Houthi missiles aimed at the
#          airport and energy sites; Houthis claim the attacks.
#   BRIEF  Davis Cup (Spain reach the final), the 100th Macy's parade a
#          day late after its first-ever postponement, the Kunar school
#          blast, and the World Chess Championship level at 2-2.
#
# Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (178, 28, 28)
NAVY = (30, 58, 95)
GOLD = (201, 162, 39)
GREY = (110, 108, 96)
BLUE = (30, 80, 160)
GREEN = (20, 140, 90)
WHITE = (255, 255, 255)
YELLOW = (252, 209, 22)

# ---- 5x7 bitmap font: each glyph is 7 rows of 5 pixels, '#' on, '.' off ----
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}


def text_width(text, scale):
    """Pixel width of text drawn at the given integer scale."""
    return len(text) * 6 * scale - scale


def draw_text(buf, x, y, text, scale, color, bold=False):
    """Draw uppercase ASCII text; returns the x just past the last glyph."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    px = cx + col * scale
                    py = y + row * scale
                    fill_rect(buf, px, py, scale, scale, color)
                    if bold:
                        fill_rect(buf, px + 1, py, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(buf, x, y, text, scale, max_width, color, line_gap=4, bold=False):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    line_h = 7 * scale + line_gap
    for line in wrap_text(text, scale, max_width):
        draw_text(buf, x, y, line, scale, color, bold=bold)
        y += line_h
    return y


# ---- canvas primitives (buf is a bytearray of WIDTH*HEIGHT*3 RGB) ----

def new_canvas():
    buf = bytearray(WIDTH * HEIGHT * 3)
    r, g, b = PAPER
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    return buf


def set_px(buf, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        i = (y * WIDTH + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(buf, x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * WIDTH + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


def hline(buf, x, y, w, color, thick=1):
    fill_rect(buf, x, y, w, thick, color)


def vline(buf, x, y, h, color, thick=1):
    fill_rect(buf, x, y, thick, h, color)


def draw_rect(buf, x, y, w, h, color, thick=1):
    hline(buf, x, y, w, color, thick)
    hline(buf, x, y + h - thick, w, color, thick)
    vline(buf, x, y, h, color, thick)
    vline(buf, x + w - thick, y, h, color, thick)


def draw_line(buf, x0, y0, x1, y1, color, thick=1):
    """Bresenham line, square caps via a thick dot at each step."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        fill_rect(buf, x - thick // 2, y - thick // 2, thick, thick, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(buf, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
        fill_rect(buf, cx - dx, yy, 2 * dx + 1, 1, color)


def draw_circle(buf, cx, cy, r, color, thick=2):
    steps = max(24, int(2 * 3.141592653589793 * r))
    prev = None
    for s in range(steps + 1):
        a = 2 * 3.141592653589793 * s / steps
        px = int(cx + r * _cos(a))
        py = int(cy + r * _sin(a))
        if prev is not None:
            draw_line(buf, prev[0], prev[1], px, py, color, thick)
        prev = (px, py)


def _sin(a):
    # Taylor series, good enough for icon arcs (|a| <= 2*pi after reduction).
    while a > 3.141592653589793:
        a -= 2 * 3.141592653589793
    while a < -3.141592653589793:
        a += 2 * 3.141592653589793
    x = a
    term = a
    n = 1
    s = a
    while n < 9:
        term = -term * a * a / ((2 * n) * (2 * n + 1))
        s += term
        n += 1
    return s


def _cos(a):
    return _sin(a + 1.5707963267948966)


def draw_arc(buf, cx, cy, r, a0, a1, color, thick=3):
    """Arc from angle a0 to a1 (radians, 0 = east, positive = clockwise/down)."""
    steps = max(8, int(abs(a1 - a0) * r / 4))
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        px = int(cx + r * _cos(a))
        py = int(cy + r * _sin(a))
        if prev is not None:
            draw_line(buf, prev[0], prev[1], px, py, color, thick)
        prev = (px, py)


def arrowhead(buf, x, y, angle, color, size=10):
    """Small filled triangle pointing along angle (radians)."""
    tip = (x, y)
    left = (int(x - size * _cos(angle - 0.45)), int(y - size * _sin(angle - 0.45)))
    right = (int(x - size * _cos(angle + 0.45)), int(y - size * _sin(angle + 0.45)))
    # Fill the triangle by scanlines between its edges.
    pts = [tip, left, right]
    ys = sorted(p[1] for p in pts)
    for yy in range(ys[0], ys[2] + 1):
        xs = []
        for i in range(3):
            p0 = pts[i]
            p1 = pts[(i + 1) % 3]
            if p0[1] == p1[1]:
                continue
            if (p0[1] <= yy < p1[1]) or (p1[1] <= yy < p0[1]):
                t = (yy - p0[1]) / (p1[1] - p0[1])
                xs.append(int(p0[0] + t * (p1[0] - p0[0])))
        if len(xs) >= 2:
            fill_rect(buf, min(xs), yy, max(xs) - min(xs) + 1, 1, color)


# ---- PNG encoding (deterministic: fixed zlib level, fixed chunk order) ----

def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(buf):
    raw = bytearray()
    stride = WIDTH * 3
    for y in range(HEIGHT):
        raw.append(0)  # filter: none
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    return png


# ---- page layout ----

def draw_ballot_box(buf, cx, top, scale):
    """A ballot box with a ballot paper and a small Spanish flag above it."""
    # Spanish flag: red-yellow-red horizontal stripes.
    fw, fh = 150, 34
    fx = cx - fw // 2
    fy = top
    fill_rect(buf, fx, fy, fw, 12, RED)
    fill_rect(buf, fx, fy + 12, fw, 10, YELLOW)
    fill_rect(buf, fx, fy + 22, fw, 12, RED)
    draw_rect(buf, fx, fy, fw, fh, INK, 2)
    # Ballot paper sticking out of the slot, with a red X.
    px, py = cx - 26, top + 52
    fill_rect(buf, px, py, 52, 66, WHITE)
    draw_rect(buf, px, py, 52, 66, INK, 2)
    draw_line(buf, px + 12, py + 16, px + 40, py + 50, RED, 5)
    draw_line(buf, px + 40, py + 16, px + 12, py + 50, RED, 5)
    # The box.
    bx, by = cx - 95, top + 118
    fill_rect(buf, bx, by, 190, 96, NAVY)
    draw_rect(buf, bx, by, 190, 96, INK, 3)
    fill_rect(buf, bx + 55, by - 8, 80, 16, INK)  # slot
    draw_text(buf, bx + 52, by + 38, "VOTA", 3, WHITE, bold=True)


def draw_tally_bars(buf, x, y, w):
    """KMT 11 vs DPP 10 seat bars, with labels."""
    draw_text(buf, x, y, "KMT 11", 2, BLUE, bold=True)
    fill_rect(buf, x, y + 24, int(w * 11 / 21), 16, BLUE)
    draw_text(buf, x, y + 48, "DPP 10", 2, GREEN, bold=True)
    fill_rect(buf, x, y + 72, int(w * 10 / 21), 16, GREEN)
    # Nuclear atom mark on the right.
    ax, ay = x + w - 52, y + 44
    draw_circle(buf, ax, ay, 26, RED, 3)
    draw_circle(buf, ax, ay, 10, RED, 3)
    fill_circle(buf, ax, ay, 5, RED)


def draw_rotation(buf, cx, cy, r):
    """Two circular arrows: a rotation / handover."""
    draw_arc(buf, cx, cy, r, -2.4, 0.6, NAVY, 4)
    draw_arc(buf, cx, cy, r, 0.74, 3.74, RED, 4)
    # Arrowheads at the ends of the arcs.
    ex = int(cx + r * _cos(0.6))
    ey = int(cy + r * _sin(0.6))
    arrowhead(buf, ex, ey, 0.6 + 1.5707963267948966, NAVY)
    ex2 = int(cx + r * _cos(3.74))
    ey2 = int(cy + r * _sin(3.74))
    arrowhead(buf, ex2, ey2, 3.74 + 1.5707963267948966, RED)
    draw_text(buf, cx - 24, cy - 12, "PM", 3, INK, bold=True)


def draw_shield(buf, cx, cy):
    """A shield with a burst: interception."""
    pts_top = (cx, cy - 46)
    # Shield outline: flat top, curved sides to a bottom point.
    draw_line(buf, cx - 44, cy - 38, cx + 44, cy - 38, NAVY, 4)
    draw_line(buf, cx - 44, cy - 38, cx - 44, cy + 6, NAVY, 4)
    draw_line(buf, cx + 44, cy - 38, cx + 44, cy + 6, NAVY, 4)
    draw_line(buf, cx - 44, cy + 6, cx, cy + 48, NAVY, 4)
    draw_line(buf, cx + 44, cy + 6, cx, cy + 48, NAVY, 4)
    # Burst inside.
    for k in range(8):
        a = k * 3.141592653589793 / 4
        x1 = int(cx + 12 * _cos(a))
        y1 = int(cy - 4 + 12 * _sin(a))
        x2 = int(cx + 30 * _cos(a))
        y2 = int(cy - 4 + 30 * _sin(a))
        draw_line(buf, x1, y1, x2, y2, RED, 4)
    fill_circle(buf, cx, cy - 4, 7, GOLD)


def draw_page():
    buf = new_canvas()
    # Masthead.
    hline(buf, 28, 10, 968, INK, 4)
    title = "THE WORLD IN ONE PAGE"
    draw_text(buf, (WIDTH - text_width(title, 4)) // 2, 26, title, 4, INK, bold=True)
    date = "SUNDAY, 29 NOVEMBER 2026"
    draw_text(buf, (WIDTH - text_width(date, 3)) // 2, 72, date, 3, RED, bold=True)
    sub = "THE DAY'S WORLD NEWS IN ONE IMAGE"
    draw_text(buf, (WIDTH - text_width(sub, 2)) // 2, 104, sub, 2, GREY)
    hline(buf, 28, 128, 968, INK, 3)

    # ---- Hero: Spain votes ----
    draw_rect(buf, 28, 142, 968, 322, INK, 3)
    draw_text(buf, 48, 160, "SPAIN - ELECTION DAY", 2, RED, bold=True)
    draw_text(buf, 48, 190, "SPAIN VOTES IN", 5, INK, bold=True)
    draw_text(buf, 48, 232, "SNAP ELECTION", 5, INK, bold=True)
    hero_body = (
        "38.7 MILLION VOTERS ELECT ALL 350 SEATS IN CONGRESS. "
        "POLLS OPEN 9AM TO 8PM, WITH RESULTS EXPECTED LATE TONIGHT. "
        "FINAL POLLS PUT THE CONSERVATIVE PP FIRST. A PP-VOX MAJORITY "
        "WOULD BRING THE FAR RIGHT INTO GOVERNMENT FOR THE FIRST TIME "
        "SINCE 1975."
    )
    draw_para(buf, 48, 292, hero_body, 2, 560, INK)
    draw_ballot_box(buf, 800, 168, 1)

    # ---- Three panels ----
    panels = [
        (28, "TAIWAN", "KMT WINS TAIWAN LOCALS",
         "VOTERS BACK NUCLEAR POWER, 62% YES, ENDING THE NUCLEAR-FREE POLICY.", 'tally'),
        (356, "ISRAEL", "NETANYAHU OFFERS RIVAL TOP JOB",
         "EX-GENERAL EISENKOT OFFERED FIRST TURN AS PM IN A ROTATION DEAL. TALKS DUE TODAY.", 'rotation'),
        (684, "SAUDI ARABIA", "SAUDI INTERCEPTS HOUTHI MISSILES",
         "RIYADH SAYS IT SHOT DOWN MISSILES AIMED AT THE AIRPORT AND ENERGY SITES.", 'shield'),
    ]
    for (px, kicker, head, body, icon) in panels:
        draw_rect(buf, px, 480, 312, 268, INK, 3)
        draw_text(buf, px + 16, 496, kicker, 2, RED, bold=True)
        draw_para(buf, px + 16, 522, head, 2, 280, INK, bold=True)
        if icon == 'tally':
            draw_tally_bars(buf, px + 16, 566, 280)
        elif icon == 'rotation':
            draw_rotation(buf, px + 156, 610, 34)
        else:
            draw_shield(buf, px + 156, 610)
        draw_para(buf, px + 16, 664, body, 2, 280, INK)

    # ---- In brief ----
    draw_text(buf, 28, 772, "IN BRIEF", 3, RED, bold=True)
    hline(buf, 28, 800, 968, INK, 3)
    brief = [
        "DAVIS CUP - SPAIN BEAT BRITAIN 2-0 IN BOLOGNA TO REACH THE FINAL, ALCARAZ LEADING THE WAY.",
        "PARADE - THE 100TH MACY'S THANKSGIVING DAY PARADE STEPS OFF A DAY LATE AFTER ITS FIRST-EVER STORM POSTPONEMENT.",
        "AFGHANISTAN - BLAST AT A SCHOOL IN KUNAR KILLS 10, MOST OF THEM CHILDREN; 110 HURT.",
        "CHESS - GUKESH AND SINDAROV DRAW GAME 4; THE WORLD TITLE IS LEVEL AT 2-2.",
    ]
    y = 818
    for item in brief:
        y = draw_para(buf, 28, y, item, 2, 968, INK)
        y += 6

    # ---- Footer ----
    hline(buf, 28, 962, 968, INK, 3)
    foot = "ALL STORIES AS REPORTED ON SUNDAY 29 NOVEMBER 2026"
    draw_text(buf, (WIDTH - text_width(foot, 2)) // 2, 978, foot, 2, GREY)
    return buf


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw_page())
    with open(os.path.join(out_dir, 'entry.png'), 'wb') as f:
        f.write(png)


if __name__ == '__main__':
    main()
