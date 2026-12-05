"""Generates the pixel-art chibi hero layers and monsters (all original art).

The hero is split into layers that stack on top of each other in the game:
    body -> outfit -> hand -> face -> hair -> weapon
Hair is drawn in greys so the game can tint it any color, which makes a
character creator easy later: pick one file per layer plus a hair color.

Every hero sheet uses the same grid: 64x80 frames, one row per animation
(idle, walk, jump, attack, climb), up to 4 frames per row. Feet touch the
ground at pixel row 78.

    pip install pillow numpy
    python tools/make_pixel_chars.py
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "art")
FW, FH = 64, 80
ROWS = ["idle", "walk", "jump", "attack", "climb"]
COLS = 4

SKIN = (255, 226, 202)
SKIN_SH = (242, 190, 160)
SKIN_DK = (214, 150, 126)
WHITE = (255, 255, 255)
BLUSH = (255, 158, 158)
BLUSH_L = (255, 196, 190)

# Hair greys: the game multiplies these by the chosen hair color.
H_O, H_D, H_M, H_L, H_H = (44, 44, 44), (118, 118, 118), (176, 176, 176), (220, 220, 220), (255, 255, 255)

HEAD = (14, 17, 46, 45)  # head ellipse box


# ------------------------------------------------------------------ helpers

def outline(img, strength=0.33):
    """1px outline around opaque pixels, colored as a dark version of the shape it hugs."""
    a = np.array(img).astype(np.int32)
    solid = a[:, :, 3] > 0
    out = a.copy()
    best = np.full(solid.shape, 9999, dtype=np.int32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(np.roll(a, dy, 0), dx, 1)
        sm = np.roll(np.roll(solid, dy, 0), dx, 1)
        if dy == 1:
            sm[0, :] = False
        elif dy == -1:
            sm[-1, :] = False
        if dx == 1:
            sm[:, 0] = False
        elif dx == -1:
            sm[:, -1] = False
        lum = sh[:, :, :3].sum(axis=2)
        take = (~solid) & sm & (lum < best)
        best = np.where(take, lum, best)
        for c in range(3):
            out[:, :, c] = np.where(take, (sh[:, :, c] * strength).astype(np.int32), out[:, :, c])
        out[:, :, 3] = np.where(take, 255, out[:, :, 3])
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def stamp(d, x0, y0, rows, pal):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                d.point((x0 + x, y0 + y), fill=pal[ch])


def bez(p0, p1, p2, n=12):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def ctrl(a, b, bend):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy) or 1
    return (mx - dy / ln * bend, my + dx / ln * bend)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def clump(d, a, b, tip, bend=0.0, b_off=0):
    """A tapered, curved lock of hair from base points a..b to the tip, with shading."""
    a = (a[0], a[1] + b_off)
    b = (b[0], b[1] + b_off)
    tip = (tip[0], tip[1] + b_off)
    e1 = bez(a, ctrl(a, tip, bend), tip)
    e2 = bez(tip, ctrl(tip, b, bend), b)
    d.polygon(e1 + e2, fill=H_M)
    mid = lerp(a, b, 0.5)
    inner = bez(mid, ctrl(mid, tip, bend), tip)
    d.polygon(e1 + inner[::-1], fill=H_D)  # shaded half
    hl_base = lerp(a, b, 0.7)
    hl = bez(hl_base, ctrl(hl_base, tip, bend), tip)
    d.line(hl[1:6], fill=H_L)
    d.point([(round(hl[2][0]), round(hl[2][1]))], fill=H_H)
    d.line(e2, fill=H_D)  # soft inner edge; the outer outline is added later


def thick(d, a, b, color, width):
    d.line([a, b], fill=color, width=width)
    r = (width - 1) / 2
    for x, y in (a, b):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


# ------------------------------------------------------------------ poses

class Pose:
    def __init__(self, bob=0, legs=((0, 0), (0, 0)), back_hand=(22, 60), front_hand=(39, 60),
                 weapon=-62, back=False):
        self.bob, self.legs, self.weapon, self.back = bob, legs, weapon, back
        self.back_hand = (back_hand[0], back_hand[1] + bob)
        self.front_hand = (front_hand[0], front_hand[1] + bob)


def poses():
    walk = []
    for i in range(4):
        s = math.sin(i / 4 * math.tau)
        c = math.cos(i / 4 * math.tau)
        walk.append(Pose(bob=i % 2,
                         legs=((round(-4 * s), max(0, round(-2 * c))), (round(4 * s), max(0, round(2 * c)))),
                         back_hand=(22 + round(3 * s), 59), front_hand=(39 - round(3 * s), 59)))
    return {
        "idle": [Pose(0), Pose(0), Pose(1)],
        "walk": walk,
        "jump": [Pose(-1, legs=((-4, 5), (4, 6)), back_hand=(18, 50), front_hand=(43, 50), weapon=-40)],
        "attack": [
            Pose(0, legs=((-2, 0), (2, 0)), front_hand=(36, 42), weapon=-128),
            Pose(1, legs=((-3, 0), (4, 0)), front_hand=(44, 48), weapon=-25),
            Pose(1, legs=((-4, 0), (5, 0)), front_hand=(44, 57), weapon=38),
        ],
        "climb": [
            Pose(0, legs=((0, 4), (0, 0)), back_hand=(21, 40), front_hand=(39, 48), back=True),
            Pose(0, legs=((0, 0), (0, 4)), back_hand=(21, 48), front_hand=(39, 40), back=True),
        ],
    }


def sheet(draw_fn, name, outlined=True):
    out = Image.new("RGBA", (FW * COLS, FH * len(ROWS)), (0, 0, 0, 0))
    for r, anim in enumerate(ROWS):
        for c, p in enumerate(poses()[anim]):
            img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
            draw_fn(ImageDraw.Draw(img), p)
            out.paste(outline(img) if outlined else img, (c * FW, r * FH))
    os.makedirs(os.path.join(OUT, "hero"), exist_ok=True)
    out.save(os.path.join(OUT, "hero", name + ".png"))
    print("wrote art/hero/%s.png" % name)


# ------------------------------------------------------------------ body (skin)

def head_box(b):
    return [HEAD[0], HEAD[1] + b, HEAD[2], HEAD[3] + b]


def draw_body(d, p):
    b = p.bob
    if not p.back:
        hx, hy = p.back_hand
        d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=SKIN_SH)
    d.rectangle([27, 43 + b, 33, 48 + b], fill=SKIN_SH)
    box = head_box(b)
    d.ellipse(box, fill=SKIN_SH)
    d.ellipse([box[0] + 2, box[1], box[2], box[3] - 1], fill=SKIN)
    if p.back:
        for hx, hy in (p.back_hand, p.front_hand):
            d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=SKIN)
        return
    # ear
    d.ellipse([16, 30 + b, 22, 38 + b], fill=SKIN)
    d.line([(18, 32 + b), (18, 35 + b)], fill=SKIN_SH)
    d.point([(19, 36 + b)], fill=SKIN_SH)
    # soft jaw shade on the far side
    d.arc([box[0] + 3, box[1] + 2, box[2] - 1, box[3] - 1], 95, 135, fill=SKIN_SH)


# ------------------------------------------------------------------ faces

EYE_PAL = {
    "k": (34, 26, 44), "D": (40, 58, 120), "i": (70, 112, 204), "L": (140, 192, 246),
    "H": WHITE, "w": (250, 250, 255), "s": SKIN_SH,
}
EYE_FRONT = [
    ".kkkkk",
    "kkkkkk",
    "wHHDDk",
    "wHDiik",
    "wDiiik",
    "wiiLLk",
    ".kLLk.",
]
EYE_BACK = [
    "kkkk.",
    "kkkkk",
    "HHDDk",
    "HDiik",
    "Diiik",
    "iiLLk",
    "kLLk.",
]
EYE_FIERCE_FRONT = [
    "kk....",
    ".kkkkk",
    "wHDDkk",
    "wDiiik",
    "wiiLLk",
    ".kkkk.",
]
EYE_FIERCE_BACK = [
    "....kk",
    "kkkkk.",
    "HDDkk.",
    "Diiik.",
    "iiLLk.",
    "kkkk..",
]


def make_face(fierce=False):
    def draw(d, p):
        if p.back:
            return
        b = p.bob
        if fierce:
            stamp(d, 31, 31 + b, EYE_FIERCE_BACK, EYE_PAL)
            stamp(d, 39, 31 + b, EYE_FIERCE_FRONT, EYE_PAL)
            d.line([(38, 42 + b), (40, 42 + b)], fill=(150, 70, 70))
        else:
            stamp(d, 31, 31 + b, EYE_BACK, EYE_PAL)
            stamp(d, 39, 31 + b, EYE_FRONT, EYE_PAL)
            d.line([(39, 42 + b), (40, 42 + b)], fill=(150, 72, 76))
            for x0 in (32, 43):
                d.point([(x0, 39 + b), (x0 + 2, 39 + b)], fill=BLUSH_L)
    return draw


# ------------------------------------------------------------------ hair

def hair_cap(d, b, back):
    if back:
        d.ellipse([12, 12 + b, 48, 47 + b], fill=H_M)
        d.chord([12, 12 + b, 48, 47 + b], 60, 200, fill=H_D)
        d.ellipse([15, 13 + b, 46, 42 + b], fill=H_M)
        d.arc([18, 15 + b, 42, 35 + b], 200, 280, fill=H_L)
        d.arc([19, 16 + b, 41, 34 + b], 215, 255, fill=H_H)
    else:
        d.chord([12, 11 + b, 48, 41 + b], 160, 380, fill=H_M)
        d.chord([12, 11 + b, 48, 41 + b], 160, 215, fill=H_D)
        d.arc([16, 14 + b, 40, 32 + b], 205, 275, fill=H_L)
        d.arc([17, 15 + b, 39, 31 + b], 220, 260, fill=H_H)


def make_hair(style):
    def draw(d, p):
        b = p.bob
        if style == "spiky":
            for a, c2, tip, bend in [
                ((16, 34), (19, 24), (4, 31), 2), ((15, 26), (21, 16), (2, 15), -2),
                ((19, 18), (28, 13), (10, 2), -3), ((25, 14), (35, 12), (27, 0), 3),
                ((33, 13), (44, 16), (46, 3), 3),
            ]:
                clump(d, a, c2, tip, bend, b)
            hair_cap(d, b, p.back)
            if p.back:
                for a, c2, tip, bend in [((14, 36), (24, 40), (16, 50), 1), ((22, 40), (32, 42), (27, 52), 0),
                                         ((30, 42), (40, 40), (38, 51), -1), ((38, 38), (47, 32), (48, 46), -1)]:
                    clump(d, a, c2, tip, bend, b)
            else:
                for a, c2, tip, bend in [((19, 22), (27, 19), (22, 34), 1.5), ((25, 20), (33, 19), (29, 30), 1),
                                         ((32, 19), (40, 20), (38, 29), -1), ((39, 20), (48, 24), (47, 39), -1.5)]:
                    clump(d, a, c2, tip, bend, b)
        elif style == "swept":
            for a, c2, tip, bend in [((15, 30), (20, 22), (5, 26), 2), ((18, 20), (27, 14), (11, 9), -2),
                                     ((25, 14), (34, 13), (30, 5), 2)]:
                clump(d, a, c2, tip, bend, b)
            hair_cap(d, b, p.back)
            if p.back:
                for a, c2, tip, bend in [((14, 34), (26, 40), (18, 49), 1), ((26, 40), (40, 40), (34, 50), 0),
                                         ((38, 38), (47, 30), (47, 45), -1)]:
                    clump(d, a, c2, tip, bend, b)
            else:
                clump(d, (14, 26), (20, 24), (15, 42), 0, b)
                for a, c2, tip, bend in [((17, 22), (25, 16), (33, 29), -3), ((22, 18), (32, 16), (41, 29), -3),
                                         ((30, 17), (40, 17), (48, 34), -3), ((19, 24), (24, 21), (24, 34), -1)]:
                    clump(d, a, c2, tip, bend, b)
        elif style == "long":
            if p.back:
                for a, c2, tip, bend in [((12, 26), (24, 34), (14, 66), 2), ((22, 34), (38, 34), (30, 70), 0),
                                         ((36, 34), (48, 26), (46, 66), -2)]:
                    clump(d, a, c2, tip, bend, b)
            else:
                for a, c2, tip, bend in [((11, 22), (21, 22), (10, 66), 3), ((15, 28), (23, 32), (19, 64), -2)]:
                    clump(d, a, c2, tip, bend, b)
            hair_cap(d, b, p.back)
            if p.back:
                for a, c2, tip, bend in [((16, 34), (30, 40), (22, 64), 1), ((30, 40), (44, 34), (39, 64), -1)]:
                    clump(d, a, c2, tip, bend, b)
            else:
                for a, c2, tip, bend in [((19, 22), (26, 19), (22, 33), 1), ((25, 19), (33, 19), (29, 30), 0.5),
                                         ((32, 19), (40, 20), (37, 29), -0.5), ((40, 20), (48, 24), (47, 50), -1.5)]:
                    clump(d, a, c2, tip, bend, b)
    return draw


# ------------------------------------------------------------------ outfits

def make_outfit(kind):
    pal = {
        "adventurer": dict(m=(86, 168, 96), d=(56, 120, 70), l=(136, 204, 124), pants=(122, 98, 76), pants_d=(88, 68, 52),
                           shoe=(110, 70, 44), shoe_l=(156, 106, 68), trim=(112, 72, 42), accent=(244, 204, 84)),
        "robe": dict(m=(80, 100, 200), d=(54, 68, 152), l=(126, 148, 236), pants=(70, 70, 92), pants_d=(50, 50, 66),
                     shoe=(84, 58, 44), shoe_l=(124, 90, 66), trim=(240, 200, 90), accent=(250, 246, 230)),
        "shadow": dict(m=(70, 70, 86), d=(44, 44, 56), l=(108, 108, 130), pants=(56, 56, 68), pants_d=(38, 38, 48),
                       shoe=(34, 34, 40), shoe_l=(80, 80, 92), trim=(196, 52, 58), accent=(200, 206, 220)),
    }[kind]
    m, dk, lt = pal["m"], pal["d"], pal["l"]

    def leg(d, x0, dx, lift):
        fy = 74 - lift
        d.polygon([(x0, 62), (x0 + 5, 62), (x0 + 5 + dx, fy), (x0 + dx, fy)], fill=pal["pants"])
        d.line([(x0, 62), (x0 + dx, fy)], fill=pal["pants_d"], width=2)
        sx = x0 + dx
        d.rectangle([sx - 1, fy, sx + 6, fy + 4], fill=pal["shoe"])
        d.line([(sx - 1, fy), (sx + 6, fy)], fill=pal["shoe_l"])
        d.point([(sx + 5, fy + 2)], fill=pal["shoe_l"])
        d.line([(sx - 1, fy + 4), (sx + 6, fy + 4)], fill=tuple(c // 2 for c in pal["shoe"]))

    def sleeve(d, sh, hand, k=0.72):
        end = (round(sh[0] + (hand[0] - sh[0]) * k), round(sh[1] + (hand[1] - sh[1]) * k))
        thick(d, sh, end, m, 5)
        thick(d, (sh[0] - 1, sh[1] + 1), (end[0] - 1, end[1] + 1), dk, 2)
        cuff = lt if kind == "adventurer" else (pal["accent"] if kind == "robe" else dk)
        d.ellipse([end[0] - 2, end[1] - 2, end[0] + 2, end[1] + 2], fill=cuff)

    def draw(d, p):
        b = p.bob
        (bdx, bl), (fdx, fl) = p.legs
        leg(d, 25, bdx, bl)
        leg(d, 32, fdx, fl)
        if not p.back:
            sleeve(d, (25, 49 + b), (p.back_hand[0], p.back_hand[1]))
        bottom = 71 if kind == "robe" else 63
        flare = 4 if kind == "robe" else 2
        body = [(24, 46 + b), (36, 46 + b), (38 + flare, bottom + b), (22 - flare, bottom + b)]
        d.polygon(body, fill=m)
        d.polygon([(24, 46 + b), (27, 46 + b), (25 - flare // 2, bottom + b), (22 - flare, bottom + b)], fill=dk)
        d.line([(36, 47 + b), (38 + flare, bottom - 1 + b)], fill=lt)
        d.line([(22 - flare, bottom + b), (38 + flare, bottom + b)], fill=dk)
        if p.back:
            d.line([(30, 48 + b), (30, bottom - 2 + b)], fill=dk)
            if kind == "shadow":
                d.rectangle([24, 46 + b, 36, 48 + b], fill=pal["trim"])
        elif kind == "adventurer":
            d.polygon([(28, 46 + b), (33, 46 + b), (30, 51 + b)], fill=(246, 242, 228))
            d.line([(28, 46 + b), (30, 51 + b), (33, 46 + b)], fill=dk)
            d.line([(28, 53 + b), (27, 58 + b)], fill=dk)
            d.line([(34, 54 + b), (35, 59 + b)], fill=dk)
            d.rectangle([22, 58 + b, 38, 59 + b], fill=pal["trim"])
            d.rectangle([31, 57 + b, 33, 60 + b], fill=pal["accent"])
            d.point([(32, 58 + b)], fill=pal["trim"])
            d.rectangle([22, 59 + b, 25, 63 + b], fill=(140, 96, 58))
            d.line([(22, 59 + b), (25, 59 + b)], fill=(176, 126, 80))
            for x in range(21, 40, 3):
                d.point([(x, 63 + b)], fill=lt)
        elif kind == "robe":
            d.polygon([(25, 46 + b), (35, 46 + b), (33, 50 + b), (27, 50 + b)], fill=dk)
            d.line([(30, 50 + b), (30, bottom - 1 + b)], fill=pal["trim"])
            d.line([(31, 51 + b), (31, bottom - 1 + b)], fill=lt)
            d.line([(18, bottom - 1 + b), (42, bottom - 1 + b)], fill=pal["trim"])
            d.rectangle([22, 57 + b, 38, 58 + b], fill=(190, 64, 70))
            d.line([(36, 58 + b), (38, 63 + b)], fill=(190, 64, 70), width=2)
            d.line([(26, 55 + b), (24, 66 + b)], fill=dk)
            d.line([(35, 60 + b), (37, 68 + b)], fill=dk)
        elif kind == "shadow":
            d.line([(24, 48 + b), (37, 60 + b)], fill=(40, 40, 50), width=2)
            d.point([(31, 54 + b), (32, 55 + b)], fill=pal["accent"])
            d.rectangle([22, 59 + b, 38, 60 + b], fill=(40, 40, 50))
            d.rectangle([29, 59 + b, 31, 60 + b], fill=pal["accent"])
            # red scarf with tails blowing back
            d.rectangle([25, 45 + b, 36, 48 + b], fill=pal["trim"])
            d.line([(25, 46 + b), (36, 46 + b)], fill=(236, 96, 96))
            d.polygon([(25, 46 + b), (17, 50 + b), (14, 55 + b), (19, 53 + b), (26, 49 + b)], fill=pal["trim"])
            d.polygon([(25, 47 + b), (15, 46 + b), (12, 48 + b), (18, 50 + b)], fill=(160, 40, 46))
        if p.back:
            for hand in (p.back_hand, p.front_hand):
                sx = 25 if hand[0] < 30 else 35
                sleeve(d, (sx, 49 + b), (hand[0], hand[1] + 3), 0.85)
        else:
            sleeve(d, (35, 49 + b), p.front_hand)
    return draw


def draw_hand(d, p):
    if p.back:
        return
    hx, hy = p.front_hand
    d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=SKIN)
    d.point([(hx - 1, hy + 1)], fill=SKIN_SH)


# ------------------------------------------------------------------ weapons

def make_weapon(kind):
    def draw(d, p):
        if p.back or kind == "none":
            return
        hx, hy = p.front_hand
        a = math.radians(p.weapon)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx

        def pt(t, s=0.0):
            return (round(hx + dx * t + nx * s), round(hy + dy * t + ny * s))

        if kind == "sword":
            d.line([pt(-5), pt(2)], fill=(110, 70, 40), width=2)
            d.point([pt(-6)], fill=(236, 190, 70))
            d.line([pt(3, -4), pt(3, 4)], fill=(236, 190, 70), width=2)
            d.point([pt(3, 0)], fill=(200, 60, 70))
            d.polygon([pt(4, -1.6), pt(22, -1.2), pt(25, 0), pt(22, 1.4), pt(4, 1.6)], fill=(214, 222, 238))
            d.line([pt(5, 0.6), pt(21, 0.6)], fill=(160, 172, 196))
            d.line([pt(5, -1), pt(20, -1)], fill=WHITE)
        elif kind == "staff":
            d.line([pt(-10), pt(18)], fill=(136, 92, 54), width=2)
            for t in (-4, 6):
                d.point([pt(t, 1)], fill=(96, 62, 36))
            c = pt(21)
            d.ellipse([c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3], fill=(96, 180, 250))
            d.ellipse([c[0] - 2, c[1] - 2, c[0] + 1, c[1] + 1], fill=(170, 226, 255))
            d.point([(c[0] - 1, c[1] - 1)], fill=WHITE)
            d.line([pt(17, -3), pt(19, -4)], fill=(236, 190, 70))
            d.line([pt(17, 3), pt(19, 4)], fill=(236, 190, 70))
    return draw


# ------------------------------------------------------------------ monsters

EYE_K = (34, 26, 44)


def monster_strip(name, w, h, frames):
    out = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(outline(f, 0.3), (i * w, 0))
    out.save(os.path.join(OUT, name + ".png"))
    print("wrote art/%s.png" % name)


def mossblob(sx, sy):
    w, h = 40, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rx, ry = round(14 * sx), round(10 * sy)
    cx, bot = 19, 30
    top = bot - 2 * ry
    d.line([(cx - 1, top + 1), (cx, top - 3)], fill=(80, 140, 60))
    d.polygon([(cx, top - 3), (cx - 6, top - 6), (cx - 2, top - 1)], fill=(130, 210, 90))
    d.polygon([(cx, top - 3), (cx + 6, top - 7), (cx + 2, top - 1)], fill=(160, 228, 104))
    d.ellipse([cx - rx, top, cx + rx, bot], fill=(78, 160, 70))
    d.ellipse([cx - rx + 2, top + 1, cx + rx - 1, bot - 3], fill=(116, 198, 94))
    d.ellipse([cx - rx + 3, top + 2, cx - rx + 8, top + 5], fill=(170, 230, 140))
    d.rectangle([cx - rx + 4, top + 3, cx - rx + 5, top + 3], fill=(236, 255, 226))
    ey = top + ry - 2
    stamp(d, cx + 2, ey, ["kk", "Hk", "kk", "kL"], {"k": EYE_K, "H": WHITE, "L": (90, 120, 200)})
    stamp(d, cx + 7, ey, ["kk", "Hk", "kk", "kL"], {"k": EYE_K, "H": WHITE, "L": (90, 120, 200)})
    d.line([(cx + 5, ey + 5), (cx + 6, ey + 5)], fill=EYE_K)
    d.line([(cx - 1, ey + 4), (cx, ey + 4)], fill=BLUSH)
    d.line([(cx + 10, ey + 4), (cx + 11, ey + 4)], fill=BLUSH)
    return img


def stumpling(i):
    w, h = 44, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = 21
    b = i % 2
    s = math.sin(i / 4 * math.tau)
    bark, bark_dk, bark_l, wood = (146, 98, 62), (106, 68, 42), (176, 124, 82), (232, 198, 148)
    for lx, o in ((cx - 5, s), (cx + 5, -s)):
        d.line([(lx, 40 + b), (lx + round(o * 2), 46)], fill=bark_dk, width=3)
    top, bot = 12 + b, 41 + b
    d.polygon([(cx - 12, top), (cx + 12, top), (cx + 13, bot), (cx - 13, bot)], fill=bark)
    d.polygon([(cx - 12, top), (cx - 8, top), (cx - 9, bot), (cx - 13, bot)], fill=bark_dk)
    d.line([(cx + 11, top + 2), (cx + 12, bot - 1)], fill=bark_l)
    for bx in (-4, 9):
        d.line([(cx + bx, top + 4), (cx + bx, bot - 3)], fill=bark_dk)
    d.ellipse([cx - 12, top - 4, cx + 12, top + 4], fill=wood)
    d.ellipse([cx - 8, top - 2, cx + 8, top + 2], outline=(200, 154, 104))
    d.ellipse([cx - 3, top - 1, cx + 3, top + 1], outline=(200, 154, 104))
    d.line([(cx - 7, top - 3), (cx - 7, top - 7)], fill=(250, 240, 220), width=2)
    d.chord([cx - 11, top - 12, cx - 3, top - 4], 180, 360, fill=(226, 72, 64))
    d.point([(cx - 8, top - 10), (cx - 5, top - 9)], fill=WHITE)
    d.line([(cx - 12, 26 + b), (cx - 17, 22 + b - round(s))], fill=bark_dk, width=2)
    d.line([(cx + 13, 26 + b), (cx + 18, 22 + b + round(s))], fill=bark_dk, width=2)
    for ex in (cx + 2, cx + 7):
        stamp(d, ex, 24 + b, ["kk", "Hk", "kk"], {"k": EYE_K, "H": WHITE})
    d.line([(cx + 1, 21 + b), (cx + 4, 23 + b)], fill=EYE_K)
    d.line([(cx + 9, 21 + b), (cx + 6, 23 + b)], fill=EYE_K)
    d.line([(cx + 3, 31 + b), (cx + 6, 31 + b)], fill=EYE_K)
    return img


if __name__ == "__main__":
    sheet(draw_body, "body")
    for kind in ("adventurer", "robe", "shadow"):
        sheet(make_outfit(kind), "outfit_" + kind)
    sheet(draw_hand, "hand")
    sheet(make_face(False), "face_bright", outlined=False)
    sheet(make_face(True), "face_fierce", outlined=False)
    for style in ("spiky", "swept", "long"):
        sheet(make_hair(style), "hair_" + style)
    for kind in ("sword", "staff"):
        sheet(make_weapon(kind), "weapon_" + kind)
    monster_strip("mossblob_walk", 40, 32, [mossblob(1, 1), mossblob(1.1, 0.9), mossblob(0.93, 1.08)])
    monster_strip("stumpling_walk", 44, 48, [stumpling(i) for i in range(4)])
