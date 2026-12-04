"""Generates the pixel-art chibi hero layers and monsters (all original art).

The hero is split into layers that stack on top of each other in the game:
    body -> outfit -> hand -> face -> hair -> weapon
Hair is drawn in grey so the game can tint it any color. That makes a
character creator easy later: pick one file per layer plus a hair color.

Every layer sheet has the same grid: 48x64 frames, one row per animation
(idle, walk, jump, attack, climb). Feet touch the ground at pixel row 62.

    pip install pillow numpy
    python tools/make_pixel_chars.py
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "art")
FW, FH = 48, 64
ROWS = ["idle", "walk", "jump", "attack", "climb"]
COLS = 4

SKIN = (255, 222, 192)
SKIN_SH = (236, 186, 158)
EYE_K = (40, 30, 52)
IRIS = (58, 92, 168)
IRIS_L = (110, 150, 220)
WHITE = (255, 255, 255)
BLUSH = (255, 160, 160)
MOUTH = (170, 70, 70)
HAIR = (205, 205, 205)
HAIR_SH = (150, 150, 150)
HAIR_HI = (250, 250, 250)


def outline(img, strength=0.38):
    """Adds a 1px dark outline around opaque pixels, colored from the shape it hugs."""
    a = np.array(img).astype(np.int32)
    solid = a[:, :, 3] > 0
    out = a.copy()
    best = np.full(solid.shape, 999, dtype=np.int32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(np.roll(a, dy, 0), dx, 1)
        sm = np.roll(np.roll(solid, dy, 0), dx, 1)
        # np.roll wraps around the edges; don't let pixels leak across them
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


class Pose:
    def __init__(self, bob=0, legs=((0, 0), (0, 0)), back_hand=(17, 45), front_hand=(30, 45),
                 weapon=-60, back=False):
        self.bob, self.legs, self.weapon, self.back = bob, legs, weapon, back
        self.back_hand = (back_hand[0], back_hand[1] + bob)
        self.front_hand = (front_hand[0], front_hand[1] + bob)


def poses():
    walk = []
    for i in range(4):
        s = math.sin(i / 4 * math.tau)
        c = math.cos(i / 4 * math.tau)
        walk.append(Pose(bob=i % 2, legs=((round(-3 * s), max(0, round(-2 * c))), (round(3 * s), max(0, round(2 * c)))),
                         back_hand=(17 + round(2 * s), 44), front_hand=(30 - round(2 * s), 44)))
    return {
        "idle": [Pose(0), Pose(0), Pose(1)],
        "walk": walk,
        "jump": [Pose(-1, legs=((-3, 4), (3, 5)), back_hand=(14, 37), front_hand=(33, 37), weapon=-40)],
        "attack": [
            Pose(0, legs=((-2, 0), (2, 0)), front_hand=(28, 31), weapon=-125),
            Pose(1, legs=((-3, 0), (3, 0)), front_hand=(34, 35), weapon=-25),
            Pose(1, legs=((-4, 0), (4, 0)), front_hand=(34, 42), weapon=40),
        ],
        "climb": [
            Pose(0, legs=((0, 3), (0, 0)), back_hand=(16, 29), front_hand=(31, 36), back=True),
            Pose(0, legs=((0, 0), (0, 3)), back_hand=(16, 36), front_hand=(31, 29), back=True),
        ],
    }


def frame(draw_fn, pose):
    img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d, pose)
    return outline(img)


def sheet(draw_fn, name):
    out = Image.new("RGBA", (FW * COLS, FH * len(ROWS)), (0, 0, 0, 0))
    all_poses = poses()
    for r, anim in enumerate(ROWS):
        for c, p in enumerate(all_poses[anim]):
            out.paste(frame(draw_fn, p), (c * FW, r * FH))
    os.makedirs(os.path.join(OUT, "hero"), exist_ok=True)
    out.save(os.path.join(OUT, "hero", name + ".png"))
    print("wrote art/hero/%s.png" % name)


def thick_line(d, a, b, color, width):
    d.line([a, b], fill=color, width=width)
    r = (width - 1) / 2
    for x, y in (a, b):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


# ------------------------------------------------------------------ layers

def draw_body(d, p):
    b = p.bob
    if not p.back:
        d.ellipse([p.back_hand[0] - 1, p.back_hand[1] - 1, p.back_hand[0] + 2, p.back_hand[1] + 2], fill=SKIN_SH)
    d.rectangle([22, 31 + b, 26, 35 + b], fill=SKIN_SH)
    d.ellipse([11, 10 + b, 37, 34 + b], fill=SKIN)
    d.chord([11, 10 + b, 37, 34 + b], 95, 200, fill=SKIN_SH)
    d.ellipse([12, 12 + b, 36, 33 + b], fill=SKIN)
    if not p.back:
        d.ellipse([14, 21 + b, 18, 27 + b], fill=SKIN)
        d.point([(16, 23 + b), (16, 24 + b)], fill=SKIN_SH)
    else:
        for hx, hy in (p.back_hand, p.front_hand):
            d.ellipse([hx - 1, hy - 1, hx + 2, hy + 2], fill=SKIN)


def make_outfit(shirt, shirt_sh, pants, shoes, trim, robe=False):
    def draw(d, p):
        b = p.bob
        # legs
        for (dx, lift), x0 in zip(p.legs, (19, 25)):
            fy = 59 - lift
            d.polygon([(x0, 47), (x0 + 3, 47), (x0 + 3 + dx, fy), (x0 + dx, fy)], fill=pants)
            d.rectangle([x0 + dx - 1, fy, x0 + dx + 4, fy + 2], fill=shoes)
            d.point([(x0 + dx + 3, fy)], fill=tuple(min(255, c + 40) for c in shoes))
        if not p.back:
            thick_line(d, (19, 37 + b), (p.back_hand[0] + 1, p.back_hand[1] - 2), shirt_sh, 3)
        bottom = 55 if robe else 48
        d.polygon([(18, 34 + b), (29, 34 + b), (31, bottom + b), (16, bottom + b)], fill=shirt)
        d.polygon([(18, 34 + b), (20, 34 + b), (19, bottom + b), (16, bottom + b)], fill=shirt_sh)
        if robe:
            d.line([(16, bottom + b), (31, bottom + b)], fill=trim)
            d.line([(24, 36 + b), (24, bottom + b)], fill=trim)
        else:
            d.line([(17, 45 + b), (30, 45 + b)], fill=trim)
            d.point([(26, 45 + b)], fill=(240, 200, 80))
        if not p.back:
            d.line([(22, 34 + b), (24, 37 + b), (26, 34 + b)], fill=shirt_sh)
            hx, hy = p.front_hand
            sx, sy = 28, 36 + b
            k = 0.7
            thick_line(d, (sx, sy), (round(sx + (hx - sx) * k), round(sy + (hy - sy) * k)), shirt, 3)
        else:
            for hx, hy in (p.back_hand, p.front_hand):
                sx = 19 if hx < 24 else 28
                thick_line(d, (sx, 37 + b), (hx, hy + 2), shirt, 3)
    return draw


def draw_hand(d, p):
    if p.back:
        return
    hx, hy = p.front_hand
    d.ellipse([hx - 1, hy - 1, hx + 2, hy + 2], fill=SKIN)


def make_face(fierce=False):
    def draw(d, p):
        if p.back:
            return
        b = p.bob
        for ex in (25, 31):
            y = 22 + b
            if fierce:
                d.line([(ex - 1, y - 2), (ex + 2, y - 1)] if ex == 25 else [(ex, y - 1), (ex + 3, y - 2)], fill=EYE_K)
                d.rectangle([ex, y, ex + 2, y + 2], fill=IRIS)
                d.line([(ex, y), (ex + 2, y)], fill=EYE_K)
                d.point([(ex + 1, y + 1)], fill=EYE_K)
            else:
                d.rectangle([ex, y, ex + 2, y + 3], fill=IRIS)
                d.line([(ex, y), (ex + 2, y)], fill=EYE_K)
                d.point([(ex, y + 1)], fill=WHITE)
                d.point([(ex + 1, y + 3)], fill=IRIS_L)
                d.point([(ex - 1, y)], fill=EYE_K)
        d.line([(29, 29 + b), (30, 29 + b)], fill=MOUTH)
        if not fierce:
            d.point([(24, 28 + b), (35, 28 + b)], fill=BLUSH)
    return draw


def hair_cap(d, b, back):
    if back:
        d.ellipse([10, 7 + b, 38, 33 + b], fill=HAIR)
        d.chord([10, 7 + b, 38, 33 + b], 100, 260, fill=HAIR_SH)
        d.ellipse([12, 8 + b, 36, 30 + b], fill=HAIR)
    else:
        d.chord([10, 6 + b, 38, 30 + b], 170, 370, fill=HAIR)
        d.polygon([(10, 17 + b), (16, 17 + b), (15, 28 + b), (12, 30 + b), (10, 25 + b)], fill=HAIR_SH)
    d.arc([14, 8 + b, 30, 20 + b], 200, 260, fill=HAIR_HI)
    d.arc([15, 9 + b, 29, 21 + b], 205, 250, fill=HAIR_HI)


def make_hair(style):
    def draw(d, p):
        b = p.bob
        if style == "spiky":
            for tri in ([(14, 10), (22, 7), (13, 1)], [(21, 7), (29, 8), (25, 0)], [(28, 8), (35, 11), (37, 3)],
                        [(11, 12), (15, 18), (2, 12)], [(10, 17), (13, 24), (3, 24)]):
                d.polygon([(x, y + b) for x, y in tri], fill=HAIR)
            d.line([(15, 8 + b), (14, 3 + b)], fill=HAIR_HI)
            d.line([(24, 7 + b), (25, 2 + b)], fill=HAIR_HI)
            hair_cap(d, b, p.back)
            if not p.back:
                for tri in ([(19, 15), (25, 15), (22, 21)], [(24, 15), (30, 15), (28, 22)],
                            [(29, 15), (35, 15), (34, 21)], [(34, 14), (38, 16), (37, 23)]):
                    d.polygon([(x, y + b) for x, y in tri], fill=HAIR)
                d.line([(23, 16 + b), (22, 19 + b)], fill=HAIR_SH)
                d.line([(29, 16 + b), (28, 20 + b)], fill=HAIR_SH)
        elif style == "swept":
            for tri in ([(12, 11), (18, 9), (5, 6)], [(10, 15), (13, 21), (3, 17)], [(18, 8), (26, 6), (22, 2)]):
                d.polygon([(x, y + b) for x, y in tri], fill=HAIR)
            hair_cap(d, b, p.back)
            if not p.back:
                # big bangs swept toward the face side, ending in sharp points
                d.polygon([(x, y + b) for x, y in [(16, 11), (34, 9), (40, 14), (41, 23), (36, 18), (34, 23), (31, 17),
                                                    (27, 21), (25, 16), (21, 19), (19, 14)]], fill=HAIR)
                d.line([(21, 12 + b), (35, 11 + b)], fill=HAIR_HI)
                d.line([(26, 15 + b), (27, 19 + b)], fill=HAIR_SH)
                d.line([(32, 15 + b), (34, 20 + b)], fill=HAIR_SH)
                d.polygon([(x, y + b) for x, y in [(10, 17), (15, 17), (15, 27), (12, 32), (11, 27), (8, 29)]], fill=HAIR_SH)
        elif style == "long":
            d.polygon([(x, y + b) for x, y in [(9, 14), (18, 14), (19, 44), (14, 48), (8, 42)]], fill=HAIR_SH)
            if p.back:
                d.polygon([(x, y + b) for x, y in [(12, 20), (36, 20), (34, 46), (24, 49), (14, 46)]], fill=HAIR)
                d.line([(24, 24 + b), (24, 46 + b)], fill=HAIR_SH)
            hair_cap(d, b, p.back)
            if not p.back:
                d.polygon([(x, y + b) for x, y in [(18, 11), (37, 12), (38, 19), (35, 17), (33, 21), (30, 16), (27, 20),
                                                    (24, 16), (21, 20), (19, 16)]], fill=HAIR)
                d.line([(22, 13 + b), (35, 13 + b)], fill=HAIR_HI)
                d.polygon([(x, y + b) for x, y in [(34, 16), (39, 17), (40, 30), (38, 37), (36, 33), (35, 26)]], fill=HAIR)
                d.line([(37, 20 + b), (38, 32 + b)], fill=HAIR_SH)
                d.line([(11, 20 + b), (12, 40 + b)], fill=HAIR)
    return draw


def make_weapon(kind):
    def draw(d, p):
        if p.back or kind == "none":
            return
        hx, hy = p.front_hand
        a = math.radians(p.weapon)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        pt = lambda t, s=0: (round(hx + dx * t + nx * s), round(hy + dy * t + ny * s))
        if kind == "sword":
            d.line([pt(-3), pt(1)], fill=(120, 78, 44), width=2)
            d.line([pt(2, -3), pt(2, 3)], fill=(236, 190, 70), width=2)
            d.line([pt(3), pt(17)], fill=(222, 228, 240), width=2)
            d.line([pt(4), pt(15)], fill=(170, 180, 200), width=1)
            d.point([pt(18)], fill=(222, 228, 240))
        elif kind == "staff":
            d.line([pt(-8), pt(16)], fill=(140, 96, 56), width=2)
            c = pt(18)
            d.ellipse([c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2], fill=(120, 200, 255))
            d.point([(c[0] - 1, c[1] - 1)], fill=WHITE)
    return draw


# ------------------------------------------------------------------ monsters

def monster_strip(name, w, h, frames):
    out = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(outline(f, 0.32), (i * w, 0))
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
    d.ellipse([cx - rx, top, cx + rx, bot], fill=(84, 168, 74))
    d.ellipse([cx - rx + 2, top + 1, cx + rx - 1, bot - 3], fill=(118, 200, 96))
    d.rectangle([cx - rx + 4, top + 3, cx - rx + 6, top + 4], fill=(220, 250, 210))
    ey = top + ry - 1
    for ex in (cx + 2, cx + 7):
        d.rectangle([ex, ey, ex + 1, ey + 3], fill=EYE_K)
        d.point([(ex, ey)], fill=WHITE)
    d.point([(cx + 5, ey + 5)], fill=EYE_K)
    d.point([(cx, ey + 4), (cx + 10, ey + 4)], fill=BLUSH)
    return img


def stumpling(i):
    w, h = 44, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = 21
    b = i % 2
    s = math.sin(i / 4 * math.tau)
    bark, bark_dk, wood = (146, 98, 62), (108, 70, 44), (230, 196, 146)
    for lx, o in ((cx - 5, s), (cx + 5, -s)):
        d.line([(lx, 40 + b), (lx + round(o * 2), 46)], fill=bark_dk, width=3)
    top, bot = 12 + b, 41 + b
    d.polygon([(cx - 12, top), (cx + 12, top), (cx + 13, bot), (cx - 13, bot)], fill=bark)
    for bx in (-9, -3, 9):
        d.line([(cx + bx, top + 4), (cx + bx, bot - 3)], fill=bark_dk)
    d.ellipse([cx - 12, top - 4, cx + 12, top + 4], fill=wood)
    d.ellipse([cx - 7, top - 2, cx + 7, top + 2], outline=(196, 150, 100))
    d.line([(cx - 7, top - 3), (cx - 7, top - 7)], fill=(250, 240, 220), width=2)
    d.chord([cx - 11, top - 12, cx - 3, top - 4], 180, 360, fill=(226, 72, 64))
    d.point([(cx - 8, top - 10)], fill=WHITE)
    d.line([(cx - 12, 26 + b), (cx - 17, 22 + b - round(s))], fill=bark_dk, width=2)
    d.line([(cx + 13, 26 + b), (cx + 18, 22 + b + round(s))], fill=bark_dk, width=2)
    for ex in (cx + 2, cx + 7):
        d.rectangle([ex, 24 + b, ex + 1, 26 + b], fill=EYE_K)
    d.line([(cx + 1, 21 + b), (cx + 4, 23 + b)], fill=bark_dk)
    d.line([(cx + 9, 21 + b), (cx + 6, 23 + b)], fill=bark_dk)
    d.line([(cx + 3, 31 + b), (cx + 6, 31 + b)], fill=EYE_K)
    return img


if __name__ == "__main__":
    sheet(draw_body, "body")
    sheet(make_outfit((84, 160, 92), (60, 124, 70), (120, 86, 60), (90, 58, 40), (110, 70, 40)), "outfit_adventurer")
    sheet(make_outfit((76, 92, 190), (54, 66, 150), (60, 60, 80), (70, 50, 40), (236, 200, 90), robe=True), "outfit_robe")
    sheet(make_outfit((70, 70, 84), (48, 48, 60), (52, 52, 64), (36, 36, 44), (200, 60, 60)), "outfit_shadow")
    sheet(draw_hand, "hand")
    sheet(make_face(False), "face_bright")
    sheet(make_face(True), "face_fierce")
    for style in ("spiky", "swept", "long"):
        sheet(make_hair(style), "hair_" + style)
    for kind in ("sword", "staff"):
        sheet(make_weapon(kind), "weapon_" + kind)
    monster_strip("mossblob_walk", 40, 32, [mossblob(1, 1), mossblob(1.1, 0.9), mossblob(0.93, 1.08)])
    monster_strip("stumpling_walk", 44, 48, [stumpling(i) for i in range(4)])
