#!/usr/bin/env python3
"""World's worst alarm clock: an orange cat sleeps ON the clock.

Draws one caption-free 1024x1024 cartoon PNG to /output/entry.png
(or ./entry.png when /output is not writable, for local preview).
Pure Pillow, supersampled 2x then downscaled for clean edges.
"""
import math
import os
from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = H = 1024 * S
INK = (38, 30, 48)         # outline
BG_TOP = (24, 34, 74)
BG_BOT = (52, 66, 118)
FLOOR = (86, 58, 92)
RUG = (150, 62, 84)
RUG_IN = (196, 96, 110)
RED = (226, 54, 62)
RED_DK = (168, 32, 46)
CREAM = (255, 244, 214)
GOLD = (255, 190, 60)
GOLD_DK = (214, 138, 28)
CAT = (247, 140, 40)
CAT_DK = (216, 102, 22)
CAT_LT = (255, 190, 110)
BELLY = (255, 226, 180)
PINK = (255, 140, 160)
WHITE = (255, 255, 255)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def line(d, seq, fill, w):
    d.line(pts(seq), fill=fill, width=sc(w), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = w / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def blob(d, cx, cy, rx, ry, fill, outline=INK, w=7, rot=0):
    """Rotated ellipse as polygon."""
    p = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        x, y = rx * math.cos(a), ry * math.sin(a)
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        p.append((cx + xr, cy + yr))
    d.polygon(pts(p), fill=fill)
    if outline:
        d.line(pts(p + [p[0]]), fill=outline, width=sc(w), joint="curve")


def arc(d, cx, cy, rx, ry, a0, a1, fill, w):
    p = []
    steps = 48
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    line(d, p, fill, w)


def star(d, cx, cy, r, fill):
    p = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts(p), fill=fill)


def draw():
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- background: night wall gradient, moon window, stars ----
    for y in range(0, 800, 4):
        t = y / 800
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        d.rectangle(box(0, y, 1024, y + 5), fill=c)
    d.rectangle(box(0, 800, 1024, 1024), fill=FLOOR)
    line(d, [(0, 800), (1024, 800)], INK, 6)
    # rug
    blob(d, 512, 920, 430, 92, RUG, w=6)
    blob(d, 512, 920, 340, 66, RUG_IN, outline=None)
    # window with moon (top-left)
    d.rounded_rectangle(box(56, 56, 268, 300), radius=sc(18), fill=(16, 24, 58),
                        outline=INK, width=sc(8))
    line(d, [(162, 56), (162, 300)], INK, 7)
    line(d, [(56, 178), (268, 178)], INK, 7)
    blob(d, 112, 118, 34, 34, (255, 236, 170), outline=None)
    blob(d, 128, 106, 30, 30, (16, 24, 58), outline=None)
    for x, y, r in [(216, 96, 9), (92, 238, 8), (224, 248, 10), (196, 150, 6)]:
        star(d, x, y, r, (255, 240, 180))
    for x, y, r in [(880, 110, 12), (790, 70, 8), (950, 210, 9), (700, 130, 7)]:
        star(d, x, y, r, (255, 240, 180))

    # ---- clock legs buckling under the weight ----
    line(d, [(360, 800), (316, 884), (282, 884)], INK, 20)      # left leg bent
    line(d, [(664, 800), (716, 876), (756, 876)], INK, 20)      # right leg bent
    blob(d, 276, 888, 34, 14, RED_DK)                           # feet
    blob(d, 764, 880, 34, 14, RED_DK)
    # crack lines on floor under strain
    line(d, [(300, 906), (250, 922), (214, 916)], INK, 5)
    line(d, [(740, 900), (792, 916), (830, 908)], INK, 5)

    # ---- bells, splayed out sideways, ringing ----
    for cx, cy, rot in [(172, 436, -0.7), (852, 436, 0.7)]:
        blob(d, cx, cy, 92, 62, GOLD, w=8, rot=rot)
        blob(d, cx, cy, 92, 62, None, outline=INK, w=8, rot=rot)
        arc(d, cx, cy, 62, 40, 200 if rot < 0 else -20, 340 if rot < 0 else 160,
            GOLD_DK, 8)
    # bell hammer bar across the top (under the cat)
    line(d, [(250, 452), (512, 408), (774, 452)], INK, 16)
    blob(d, 512, 404, 26, 26, GOLD)
    # ringing arcs
    for cx, sgn in [(128, -1), (896, 1)]:
        for r in (52, 88, 124):
            arc(d, cx, 452, r, r, 140 if sgn < 0 else -40,
                220 if sgn < 0 else 40, (255, 220, 120), 9)

    # ---- squashed clock body ----
    blob(d, 512, 640, 330, 218, RED, w=10)                      # outer case
    blob(d, 512, 640, 282, 176, CREAM, w=7)                     # face
    # tick marks (no numerals: no text)
    for i in range(12):
        a = 2 * math.pi * i / 12
        x0 = 512 + 244 * math.cos(a); y0 = 640 + 146 * math.sin(a)
        x1 = 512 + 264 * math.cos(a); y1 = 640 + 160 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], INK, 9 if i % 3 == 0 else 5)
    # hands, drooping uselessly at the bottom
    line(d, [(512, 640), (512, 548)], INK, 14)                  # minute hand up
    line(d, [(512, 640), (596, 700)], INK, 18)                  # hour hand sagging
    blob(d, 512, 640, 20, 20, RED_DK)

    # ---- clock face: panic. eyes bulging up at the cat, screaming mouth ----
    for cx in (420, 604):
        blob(d, cx, 566, 40, 46, WHITE, w=7)
        blob(d, cx, 538, 15, 17, INK, outline=None)             # pupils rolled up
        blob(d, cx - 5, 532, 5, 6, WHITE, outline=None)
    # raised worried brows
    arc(d, 420, 512, 44, 26, 200, 330, INK, 9)
    arc(d, 604, 512, 44, 26, 210, 340, INK, 9)
    # screaming wavy mouth
    mouth = [(512 + 74 * math.cos(a), 742 + 44 * math.sin(a))
             for a in [2 * math.pi * i / 40 for i in range(41)]]
    d.polygon(pts(mouth), fill=(120, 30, 40))
    d.line(pts(mouth), fill=INK, width=sc(7), joint="curve")
    blob(d, 512, 766, 40, 20, PINK, outline=None)               # tongue
    # sweat drops flying
    for x, y, sgn in [(300, 540, -1), (724, 540, 1), (262, 640, -1), (762, 640, 1)]:
        d.polygon(pts([(x, y - 30), (x - 15, y + 12), (x + 15, y + 12)]),
                  fill=(130, 205, 255))
        blob(d, x, y + 12, 15, 14, (130, 205, 255), outline=None)

    # ---- clock arms: megaphone in one, shaking a fist with the other ----
    line(d, [(212, 660), (128, 612)], INK, 20)                  # left arm, megaphone
    # (megaphone itself is drawn in front of the cat, further below)
    line(d, [(812, 640), (896, 724)], INK, 20)                  # right arm flailing
    blob(d, 904, 734, 28, 28, WHITE)

    # ---- THE CAT: sprawled on top of the clock like a mattress ----
    # tail curling off the left, tip twitching in its sleep
    tail = [(268 - 120 * math.sin(t * 2.2), 430 - 190 * t + 30 * math.sin(t * 4))
            for t in [i / 24 for i in range(25)]]
    line(d, tail, CAT, 44)
    line(d, tail, CAT_DK, 44) if False else None
    for i in (6, 12, 18):
        x, y = tail[i]
        line(d, [(x - 16, y - 18), (x + 16, y + 18)], CAT_DK, 12)
    blob(d, tail[-1][0], tail[-1][1], 24, 24, CAT_LT)
    # body: huge loaf draped over the clock, sagging at both ends
    blob(d, 512, 392, 330, 128, CAT, w=9)
    blob(d, 300, 420, 120, 96, CAT, outline=None)               # haunch lump, left
    blob(d, 512, 478, 230, 34, BELLY, outline=None)             # belly just peeking
    # back stripes: short strokes following the curve of the back
    for x, y in [(356, 300), (452, 282), (548, 282), (640, 300)]:
        line(d, [(x, y), (x - 6, y + 44)], CAT_DK, 15)
    # dangling front paws over the clock face
    for cx, cy in [(292, 528), (716, 528)]:
        blob(d, cx, cy, 40, 66, CAT, w=8)
        for dx in (-18, 0, 18):
            line(d, [(cx + dx, cy + 44), (cx + dx, cy + 62)], CAT_DK, 6)
    # hind paw kicked out, blissfully limp (right)
    blob(d, 806, 452, 74, 40, CAT, w=8, rot=0.5)
    blob(d, 862, 486, 34, 30, CAT_LT, w=7)
    for dx in (-14, 4, 20):
        blob(d, 862 + dx, 500, 8, 9, PINK, outline=None)        # toe beans

    # head resting sideways on the right bell, utterly asleep
    hx, hy = 742, 330
    # ears (one flopped)
    d.polygon(pts([(hx - 84, hy - 62), (hx - 108, hy - 150), (hx - 18, hy - 96)]),
              fill=CAT)
    d.line(pts([(hx - 84, hy - 62), (hx - 108, hy - 150), (hx - 18, hy - 96),
                (hx - 84, hy - 62)]), fill=INK, width=sc(8), joint="curve")
    d.polygon(pts([(hx - 78, hy - 84), (hx - 92, hy - 132), (hx - 40, hy - 96)]),
              fill=PINK)
    d.polygon(pts([(hx + 66, hy - 78), (hx + 150, hy - 96), (hx + 104, hy - 22)]),
              fill=CAT)                                          # flopped ear
    d.line(pts([(hx + 66, hy - 78), (hx + 150, hy - 96), (hx + 104, hy - 22),
                (hx + 66, hy - 78)]), fill=INK, width=sc(8), joint="curve")
    blob(d, hx, hy, 118, 102, CAT, w=9)                         # head
    blob(d, hx + 6, hy + 52, 66, 46, BELLY, outline=None)       # muzzle
    for x in (hx - 34, hx, hx + 34):                            # forehead stripes
        line(d, [(x, hy - 96), (x, hy - 62)], CAT_DK, 12)
    # closed happy eyes (curved shut)
    arc(d, hx - 52, hy - 6, 26, 18, 15, 165, INK, 9)
    arc(d, hx + 56, hy - 6, 26, 18, 15, 165, INK, 9)
    # nose + contented mouth, tongue lolling out
    d.polygon(pts([(hx - 14, hy + 30), (hx + 18, hy + 30), (hx + 2, hy + 48)]),
              fill=PINK)
    arc(d, hx - 22, hy + 44, 24, 18, 10, 150, INK, 7)
    arc(d, hx + 26, hy + 44, 24, 18, 30, 170, INK, 7)
    blob(d, hx + 34, hy + 84, 20, 30, PINK, w=6, rot=0.35)      # tongue out
    line(d, [(hx + 34, hy + 62), (hx + 40, hy + 104)], (230, 100, 125), 5)
    # whiskers, drooping
    for sgn in (-1, 1):
        for dy, bend in [(24, 16), (44, 30)]:
            line(d, [(hx + sgn * 52, hy + dy),
                     (hx + sgn * 118, hy + dy + bend)], INK, 5)
    # drool bubble
    blob(d, hx + 66, hy + 96, 17, 17, (170, 225, 255), w=4)
    blob(d, hx + 60, hy + 90, 5, 5, WHITE, outline=None)
    # sleep bubbles rising (no letters, just bubbles)
    for x, y, r in [(640, 196, 15), (688, 148, 21), (752, 96, 28)]:
        blob(d, x, y, r, r, (190, 225, 255, 90), outline=(150, 200, 240), w=4)
        blob(d, x - r * 0.35, y - r * 0.35, r * 0.28, r * 0.28, WHITE, outline=None)

    # megaphone in the clock's left hand, cone blasting up at the cat
    d.polygon(pts([(64, 560), (150, 646), (268, 548), (196, 440)]),
              fill=(70, 170, 220))
    d.line(pts([(64, 560), (150, 646), (268, 548), (196, 440), (64, 560)]),
           fill=INK, width=sc(7), joint="curve")
    blob(d, 232, 494, 30, 78, (160, 220, 245), w=7, rot=0.62)   # cone mouth
    blob(d, 104, 606, 34, 20, RED, w=6, rot=0.62)               # handle end
    blob(d, 128, 612, 26, 26, WHITE)                            # glove gripping it
    for r in (36, 68, 100):
        arc(d, 262, 478, r, r, -78, 6, (255, 220, 120), 8)      # sound arcs

    # popped spring + gear: the clock is coming apart
    spring = [(884 + 26 * math.sin(t * 12), 300 - 90 * t)
              for t in [i / 30 for i in range(31)]]
    line(d, spring, (200, 205, 220), 7)
    gx, gy = 128, 760
    for i in range(8):
        a = 2 * math.pi * i / 8
        blob(d, gx + 34 * math.cos(a), gy + 34 * math.sin(a), 13, 13,
             (200, 205, 220), w=5)
    blob(d, gx, gy, 34, 34, (200, 205, 220), w=6)
    blob(d, gx, gy, 13, 13, FLOOR, w=5)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    img = draw()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        img.save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
