"""Generates the game's original placeholder art (sprites, backgrounds, tiles).

Everything here is drawn from simple shapes in code, so it's 100% original.
Run it again after tweaking colors or shapes:
    pip install pillow
    python tools/make_art.py
Output goes to the art/ folder.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 4  # supersampling: draw 4x bigger, then shrink for smooth edges
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "art")

OUTLINE = (58, 40, 48, 255)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def _p(self, pts):
        return [(x * S, y * S) for x, y in pts]

    def ellipse(self, cx, cy, rx, ry, fill, outline=OUTLINE, ow=1.4):
        box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
        self.d.ellipse(box, fill=fill, outline=outline, width=int(ow * S) if outline else 0)

    def poly(self, pts, fill, outline=OUTLINE, ow=1.4):
        self.d.polygon(self._p(pts), fill=fill)
        if outline:
            self.d.line(self._p(pts + [pts[0]]), fill=outline, width=int(ow * S), joint="curve")

    def line(self, pts, fill, width):
        self.d.line(self._p(pts), fill=fill, width=int(width * S), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width / 2
            self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)

    def limb(self, a, b, fill, width):
        self.line([a, b], OUTLINE, width + 2.6)
        self.line([a, b], fill, width)

    def arc(self, cx, cy, rx, ry, start, end, fill, width):
        box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
        self.d.arc(box, start, end, fill=fill, width=int(width * S))

    def chord(self, cx, cy, rx, ry, start, end, fill):
        box = [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]
        self.d.chord(box, start, end, fill=fill, outline=OUTLINE, width=int(1.4 * S))

    def result(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)


def strip(frames):
    w, h = frames[0].size
    sheet = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * w, 0))
    return sheet


def save(img, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(os.path.join(OUT_DIR, name))
    print("wrote art/" + name, img.size)


# ------------------------------------------------------------------ hero

SKIN = (255, 226, 200, 255)
HAIR = (124, 74, 42, 255)
HAIR_HI = (170, 110, 64, 255)
BANDANA = (226, 70, 72, 255)
TUNIC = (72, 152, 206, 255)
TUNIC_SH = (52, 118, 170, 255)
BELT = (112, 72, 42, 255)
BUCKLE = (244, 204, 84, 255)
PANTS = (244, 238, 222, 255)
BOOT = (126, 82, 52, 255)
EYE = (48, 38, 70, 255)
BLADE = (228, 236, 248, 255)
GUARD = (226, 182, 72, 255)
BLUSH = (255, 150, 160, 150)

FW, FH = 64, 80  # hero frame size; feet touch y = 78


def hero_frame(bob=0.0, legs=((0, 0), (0, 0)), back_hand=None, front_arm=1.2,
               sword=-1.1, back_view=False, front_hand=None):
    c = Canvas(FW, FH)
    cx = 30
    hip = 63 + bob
    sh_y = 49 + bob
    (bdx, blift), (fdx, flift) = legs

    def leg(x, dx, lift):
        foot = (x + dx, 74 - lift)
        c.limb((x, hip), foot, PANTS, 5.0)
        c.ellipse(foot[0] + 1.5, foot[1] + 1.5, 4.5, 3.0, BOOT)

    def body():
        c.poly([(cx - 8, 44 + bob), (cx + 8, 44 + bob), (cx + 11, 64 + bob), (cx - 11, 64 + bob)], TUNIC)
        c.poly([(cx - 10, 59 + bob), (cx + 10, 59 + bob), (cx + 11, 64 + bob), (cx - 11, 64 + bob)], TUNIC_SH, None)
        c.limb((cx - 9.5, 57 + bob), (cx + 9.5, 57 + bob), BELT, 2.4)
        c.ellipse(cx + 4, 57 + bob, 2.2, 2.0, BUCKLE, ow=1.0)

    if back_view:
        leg(cx - 4, bdx, blift)
        leg(cx + 4, fdx, flift)
        body()
        for hand in (back_hand, front_hand):
            c.limb((hand[0] * 0.3 + cx * 0.7, sh_y), hand, SKIN, 3.6)
            c.ellipse(hand[0], hand[1], 3.0, 3.0, SKIN, ow=1.0)
        hy = 28 + bob
        c.ellipse(cx, hy, 18, 16.5, HAIR)
        for i in range(-2, 3):
            c.poly([(cx + i * 6 - 4, hy + 10), (cx + i * 6 + 4, hy + 10), (cx + i * 6, hy + 18)], HAIR, None)
        c.arc(cx, hy + 1, 18, 15, 195, 345, BANDANA, 3.5)
        c.ellipse(cx, hy - 4, 3.5, 3.0, BANDANA, ow=1.0)
        c.poly([(cx - 1, hy - 3), (cx - 7, hy + 7), (cx - 2, hy + 6)], BANDANA)
        c.poly([(cx + 1, hy - 3), (cx + 6, hy + 8), (cx + 2, hy + 6)], BANDANA)
        return c.result()

    # back arm
    bh = back_hand or (cx - 9, 58 + bob)
    c.limb((cx - 5, sh_y), bh, SKIN, 3.4)
    c.ellipse(bh[0], bh[1], 2.8, 2.8, SKIN, ow=1.0)
    leg(cx - 3, bdx, blift)
    body()
    leg(cx + 4, fdx, flift)

    # head
    hx, hy = cx + 1, 28 + bob
    c.poly([(hx - 14, hy - 4), (hx - 24, hy + 2), (hx - 15, hy + 6)], BANDANA)  # bandana tail
    c.poly([(hx - 14, hy - 2), (hx - 22, hy + 10), (hx - 12, hy + 6)], BANDANA)
    c.ellipse(hx - 2, hy - 2, 19, 16, HAIR)  # back hair
    c.ellipse(hx - 9, hy + 3, 3.2, 4.2, SKIN, ow=1.0)  # ear
    c.ellipse(hx + 2, hy + 2, 16.5, 15, SKIN)  # face
    c.chord(hx - 1, hy, 18.5, 16.5, 182, 352, HAIR)  # hair cap
    for i, (bx, by, ln) in enumerate([(hx - 2, hy - 3, 9), (hx + 4, hy - 4, 10), (hx + 10, hy - 4, 9), (hx + 15, hy - 3, 7)]):
        c.poly([(bx - 4, by), (bx + 4, by), (bx + 1.5, by + ln)], HAIR, None)
    c.arc(hx - 1, hy + 1, 18, 16, 200, 340, BANDANA, 3.4)
    c.arc(hx - 4, hy - 4, 12, 9, 205, 250, HAIR_HI, 2.0)
    # eyes
    for ex, sz in ((hx + 5, 1.0), (hx + 13, 0.92)):
        c.ellipse(ex, hy + 5, 2.7 * sz, 4.2 * sz, EYE, None)
        c.ellipse(ex - 0.8, hy + 3.4, 1.1, 1.3, (255, 255, 255, 255), None)
        c.ellipse(ex + 0.6, hy + 6.6, 0.6, 0.6, (255, 255, 255, 220), None)
    c.ellipse(hx + 2, hy + 10, 2.6, 1.3, BLUSH, None)
    c.ellipse(hx + 16, hy + 10, 2.3, 1.2, BLUSH, None)
    c.arc(hx + 10, hy + 9.5, 2.2, 1.8, 20, 160, OUTLINE, 1.0)

    # front arm + sword
    shoulder = (cx + 3, sh_y + 1)
    hand = front_hand or (shoulder[0] + 9 * math.cos(front_arm), shoulder[1] + 9 * math.sin(front_arm))
    if sword is not None:
        d = (math.cos(sword), math.sin(sword))
        n = (-d[1], d[0])
        tip = (hand[0] + d[0] * 25, hand[1] + d[1] * 25)
        base = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
        c.poly([(base[0] + n[0] * 2.4, base[1] + n[1] * 2.4), (tip[0], tip[1]),
                (base[0] - n[0] * 2.4, base[1] - n[1] * 2.4)], BLADE)
        c.limb((base[0] + n[0] * 4.5, base[1] + n[1] * 4.5), (base[0] - n[0] * 4.5, base[1] - n[1] * 4.5), GUARD, 1.8)
        c.limb((hand[0] - d[0] * 3, hand[1] - d[1] * 3), base, BELT, 2.0)
    c.limb(shoulder, hand, SKIN, 3.6)
    c.ellipse(shoulder[0], shoulder[1], 3.4, 3.4, TUNIC, None)
    c.ellipse(hand[0], hand[1], 3.0, 3.0, SKIN, ow=1.0)
    return c.result()


def make_hero():
    save(strip([hero_frame(0), hero_frame(1.0)]), "hero_idle.png")
    walk = []
    for i in range(4):
        ph = i / 4 * math.tau
        s = math.sin(ph)
        walk.append(hero_frame(
            bob=1.0 if i % 2 else 0.0,
            legs=((-6 * s, max(0, -3 * math.cos(ph))), (6 * s, max(0, 3 * math.cos(ph)))),
            back_hand=(30 - 9 + 4 * s, 57),
            front_arm=1.2 - 0.5 * s))
    save(strip(walk), "hero_walk.png")
    save(strip([hero_frame(-1, legs=((-5, 5), (6, 7)), back_hand=(19, 47), front_arm=-0.3, sword=-0.8)]), "hero_jump.png")
    save(strip([
        hero_frame(0.5, legs=((-4, 0), (4, 0)), front_arm=-2.0, sword=-2.5),
        hero_frame(1.0, legs=((-6, 0), (6, 0)), front_arm=-0.5, sword=-0.6),
        hero_frame(1.5, legs=((-7, 0), (7, 0)), front_arm=0.5, sword=0.75),
    ]), "hero_attack.png")
    save(strip([
        hero_frame(0, legs=((0, 4), (0, 0)), back_view=True, back_hand=(21, 37), front_hand=(39, 45)),
        hero_frame(0, legs=((0, 0), (0, 4)), back_view=True, back_hand=(21, 45), front_hand=(39, 37)),
    ]), "hero_climb.png")


# ------------------------------------------------------------------ monsters

def mossblob_frame(sx, sy):
    w, h = 56, 48
    c = Canvas(w, h)
    rx, ry = 20 * sx, 16 * sy
    cx, cy = 27, 46 - ry
    # sprout
    c.limb((cx - 2, cy - ry + 1), (cx - 1, cy - ry - 6), (90, 150, 60, 255), 1.6)
    c.poly([(cx - 1, cy - ry - 6), (cx - 10, cy - ry - 10), (cx - 3, cy - ry - 3)], (130, 210, 90, 255))
    c.poly([(cx - 1, cy - ry - 6), (cx + 8, cy - ry - 12), (cx + 3, cy - ry - 3)], (150, 225, 100, 255))
    c.ellipse(cx, cy, rx, ry, (96, 178, 82, 255))
    c.ellipse(cx + 1, cy - 2.5, rx - 3, ry - 4, (128, 206, 102, 255), None)
    c.ellipse(cx - rx * 0.45, cy - ry * 0.5, 4.5, 3, (230, 255, 220, 190), None)
    for ex in (cx + 3, cx + 12):
        c.ellipse(ex, cy - 1, 2.8, 4.0, EYE, None)
        c.ellipse(ex - 0.8, cy - 2.6, 1.1, 1.3, (255, 255, 255, 255), None)
    c.ellipse(cx + 1, cy + 4, 2.2, 1.1, BLUSH, None)
    c.ellipse(cx + 15, cy + 4, 2.0, 1.0, BLUSH, None)
    c.arc(cx + 7.5, cy + 3.5, 2.0, 1.6, 20, 160, OUTLINE, 1.0)
    return c.result()


def stumpling_frame(i):
    w, h = 64, 64
    c = Canvas(w, h)
    cx = 31
    bob = 1.0 if i % 2 else 0.0
    ph = i / 4 * math.tau
    bark, bark_dk = (146, 98, 62, 255), (110, 70, 44, 255)
    for lx, off in ((cx - 7, math.sin(ph)), (cx + 7, -math.sin(ph))):
        c.limb((lx, 52 + bob), (lx + off * 4, 60 - max(0, off) * 2), bark_dk, 4.0)
    top, bottom = 16 + bob, 54 + bob
    c.poly([(cx - 17, top), (cx + 17, top), (cx + 19, bottom), (cx - 19, bottom)], bark)
    for bx in (-11, -3, 8, 14):
        c.line([(cx + bx, top + 5), (cx + bx + 1, bottom - 4)], bark_dk, 1.2)
    c.ellipse(cx, top, 17, 5.5, (232, 196, 146, 255))
    c.arc(cx, top, 11, 3.5, 0, 360, (196, 150, 100, 255), 1.0)
    c.arc(cx, top, 5, 1.6, 0, 360, (196, 150, 100, 255), 1.0)
    # little mushroom on top
    c.limb((cx - 9, top - 1), (cx - 9, top - 6), (250, 240, 220, 255), 2.4)
    c.chord(cx - 9, top - 6, 6, 5, 180, 360, (230, 80, 70, 255))
    c.ellipse(cx - 11, top - 8.5, 1.2, 1.0, (255, 255, 255, 255), None)
    # twig arms
    c.limb((cx - 17, 36 + bob), (cx - 24, 30 + bob - math.sin(ph) * 2), bark_dk, 2.4)
    c.limb((cx + 18, 36 + bob), (cx + 25, 31 + bob + math.sin(ph) * 2), bark_dk, 2.4)
    # face
    for ex in (cx + 5, cx + 13):
        c.ellipse(ex, 33 + bob, 2.6, 3.4, EYE, None)
        c.ellipse(ex - 0.7, 31.8 + bob, 0.9, 1.0, (255, 255, 255, 255), None)
    c.limb((cx + 2, 27.5 + bob), (cx + 8, 29.5 + bob), bark_dk, 1.4)
    c.limb((cx + 16, 27.5 + bob), (cx + 11, 29.5 + bob), bark_dk, 1.4)
    c.arc(cx + 9, 41 + bob, 3, 2, 200, 340, OUTLINE, 1.1)
    return c.result()


def make_monsters():
    save(strip([mossblob_frame(1, 1), mossblob_frame(1.08, 0.9), mossblob_frame(0.95, 1.07)]), "mossblob_walk.png")
    save(strip([stumpling_frame(i) for i in range(4)]), "stumpling_walk.png")


# ------------------------------------------------------------------ backgrounds

def periodic_noise(x, width, terms):
    return sum(a * math.sin(math.tau * k * x / width + p) for a, k, p in terms)


def make_backgrounds():
    W = 1600
    # sky gradient
    sky = Image.new("RGBA", (8, 720))
    top, bot = (104, 176, 238), (206, 238, 252)
    for y in range(720):
        t = y / 719
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,)
        for x in range(8):
            sky.putpixel((x, y), col)
    save(sky, "bg_sky.png")

    rng = random.Random(7)
    # clouds
    c = Canvas(W, 320)
    for _ in range(9):
        x, y = rng.uniform(0, W), rng.uniform(40, 230)
        size = rng.uniform(0.7, 1.4)
        for ox in (-W, 0, W):
            for bx, by, r in [(-40, 8, 26), (-12, -6, 34), (22, -2, 30), (50, 10, 22), (5, 14, 28)]:
                c.ellipse(x + ox + bx * size, y + by * size + 4, r * size, r * size * 0.8, (196, 222, 240, 255), None)
            for bx, by, r in [(-40, 8, 26), (-12, -6, 34), (22, -2, 30), (50, 10, 22), (5, 14, 28)]:
                c.ellipse(x + ox + bx * size, y + by * size, r * size, r * size * 0.8, (255, 255, 255, 255), None)
    save(c.result(), "bg_clouds.png")

    # far hills: two ranges
    H = 460
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for base, col, terms in [
        (200, (160, 206, 206, 255), [(50, 2, 0.3), (28, 5, 1.7), (12, 11, 0.2)]),
        (280, (124, 190, 150, 255), [(40, 3, 2.1), (22, 7, 0.4), (8, 13, 1.1)]),
    ]:
        pts = [(x * S, (base - periodic_noise(x, W, terms)) * S) for x in range(0, W + 1, 4)]
        d.polygon(pts + [(W * S, H * S), (0, H * S)], fill=col)
    save(img.resize((W, H), Image.LANCZOS), "bg_hills.png")

    # near forest
    H = 420
    c = Canvas(W, H)
    trunk = (104, 72, 50, 255)
    trees = [(rng.uniform(0, W), rng.uniform(0.8, 1.3)) for _ in range(14)]
    for layer, (dark, mid, hi) in enumerate([((58, 128, 76, 255), (72, 148, 84, 255), (100, 172, 96, 255))]):
        for x, sc in sorted(trees, key=lambda t: t[1]):
            for ox in (-W, 0, W):
                tx = x + ox
                c.poly([(tx - 7 * sc, H), (tx + 7 * sc, H), (tx + 5 * sc, H - 170 * sc), (tx - 5 * sc, H - 170 * sc)], trunk, None)
                for bx, by, r in [(0, -230, 60), (-50, -190, 48), (50, -185, 50), (-20, -150, 46), (28, -140, 44)]:
                    c.ellipse(tx + bx * sc, H + by * sc, r * sc, r * sc * 0.9, dark, None)
                for bx, by, r in [(-6, -240, 44), (-48, -200, 32), (46, -196, 34)]:
                    c.ellipse(tx + bx * sc, H + by * sc, r * sc, r * sc * 0.85, mid, None)
                c.ellipse(tx - 18 * sc, H - 258 * sc, 16 * sc, 11 * sc, hi, None)
    for x in range(0, W + 60, 48):
        r = 30 + 12 * math.sin(x * 0.07)
        c.ellipse(x, H - 30, r, r * 0.8, (66, 140, 78, 255), None)
    c.poly([(0, H - 30), (W, H - 30), (W, H), (0, H)], (66, 140, 78, 255), None)
    save(c.result(), "bg_forest.png")


# ------------------------------------------------------------------ tiles

def make_tiles():
    T = 64
    rng = random.Random(3)
    # dirt (tiles in both directions)
    c = Canvas(T, T)
    c.poly([(0, 0), (T, 0), (T, T), (0, T)], (156, 104, 64, 255), None)
    for _ in range(14):
        x, y, r = rng.uniform(0, T), rng.uniform(0, T), rng.uniform(1.5, 4)
        col = rng.choice([(132, 86, 52, 255), (176, 124, 80, 255), (140, 128, 118, 255)])
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                c.ellipse(x + ox, y + oy, r, r * 0.75, col, None)
    save(c.result(), "tile_dirt.png")

    # grass top strip: 64 x 32. Row 10 is the walkable surface line.
    c = Canvas(T, 32)
    g_dk, g, g_hi = (70, 150, 52, 255), (110, 192, 72, 255), (164, 224, 104, 255)
    c.poly([(0, 9), (T, 9), (T, 20), (0, 20)], g, None)
    for x in range(-4, T + 8, 8):  # drooping scallops
        c.ellipse(x, 20, 5, 4.5, g, None)
    for x in range(-4, T + 8, 8):
        c.ellipse(x, 22.5, 3, 1.4, (120, 84, 50, 120), None)
    for i, x in enumerate(range(0, T + 1, 4)):  # blades
        hgt = 5 + 4 * abs(math.sin(i * 1.7))
        col = g if i % 3 else g_dk
        c.poly([(x - 2.4, 10), (x + 2.4, 10), (x + 0.8, 10 - hgt)], col, None)
    c.line([(0, 12), (T, 12)], g_hi, 2)
    save(c.result(), "tile_grass_top.png")

    # rope ladder segment (tiles vertically)
    c = Canvas(32, 32)
    rope, rope_dk, wood = (214, 184, 122, 255), (160, 128, 80, 255), (150, 98, 56, 255)
    c.limb((6, 14), (26, 14), wood, 4.0)
    for x in (6, 26):
        c.line([(x, -2), (x, 34)], OUTLINE, 4.6)
        c.line([(x, -2), (x, 34)], rope, 2.6)
        for y in range(0, 32, 6):
            c.line([(x - 1.2, y), (x + 1.2, y + 3)], rope_dk, 0.9)
    save(c.result(), "tile_ladder.png")


if __name__ == "__main__":
    # The hero and monsters are now pixel art: see tools/make_pixel_chars.py
    make_backgrounds()
    make_tiles()
