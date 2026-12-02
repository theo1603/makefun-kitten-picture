"""Draw the cutest kitten picture: a big-eyed ginger kitten sitting on a
round woven rug in warm morning light, one paw on a ball of red yarn,
a tiny orange butterfly dancing just above its ear.

Everything is drawn in code with Pillow. No photo, no copied image,
no randomness, no clock: the same input always produces the same PNG.
The picture is painted at 2048x2048 and downscaled to 1024x1024 so
every edge is smooth.
"""

from PIL import Image, ImageDraw, ImageFilter

S = 2048          # working canvas (supersampled)
OUT = 1024        # final size

# ---- palette ------------------------------------------------------------
CREAM_TOP = (255, 246, 232)
CREAM_BOT = (255, 222, 178)
GLOW = (255, 214, 140)
FUR = (246, 160, 77)        # ginger orange
FUR_DARK = (224, 122, 44)   # stripes / shading
FUR_LIGHT = (252, 217, 168) # belly, muzzle
PINK = (244, 143, 158)      # inner ear, nose, bow
PINK_SOFT = (250, 178, 190)
BROWN = (92, 58, 32)        # outlines, whiskers
EYE_AMBER = (232, 134, 46)
EYE_DARK = (43, 26, 18)
YARN = (232, 93, 93)
YARN_DARK = (198, 62, 62)
RUG = (247, 201, 139)
RUG_DARK = (232, 170, 96)
GREEN = (122, 178, 106)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_line(d, p0, p1, width, fill):
    """A line with round caps."""
    d.line([p0, p1], fill=fill, width=width)
    r = width // 2
    for p in (p0, p1):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def poly_round(d, pts, fill, r=18):
    """Polygon with softened corners (circles at the vertices)."""
    d.polygon(pts, fill=fill)
    for (x, y) in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def star(d, cx, cy, r, fill):
    """A tiny four-point sparkle."""
    d.polygon([(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
               (cx + r // 4, cy + r // 4), (cx, cy + r),
               (cx - r // 4, cy + r // 4), (cx - r, cy),
               (cx - r // 4, cy - r // 4)], fill=fill)


def curve(d, pts, width, fill):
    """Smooth polyline through points, round caps and joins."""
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def background(img):
    d = ImageDraw.Draw(img)
    for y in range(S):
        d.line([(0, y), (S, y)], fill=lerp(CREAM_TOP, CREAM_BOT, y / S))
    # warm glow, top right
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([1150, -350, 2350, 850], fill=GLOW + (90,))
    # soft sun disc in the glow
    g.ellipse([1560, 60, 1960, 460], fill=(255, 236, 180, 150))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(
        ImageFilter.GaussianBlur(220))), (0, 0))


def rug_and_shadow(img):
    d = ImageDraw.Draw(img)
    # round woven rug
    d.ellipse([330, 1620, 1718, 1960], fill=RUG)
    d.ellipse([400, 1660, 1648, 1920], outline=RUG_DARK, width=14)
    d.ellipse([480, 1700, 1568, 1880], outline=RUG_DARK, width=10)
    # soft shadow under the kitten
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    s = ImageDraw.Draw(sh)
    s.ellipse([640, 1650, 1410, 1830], fill=(120, 70, 30, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh.filter(
        ImageFilter.GaussianBlur(40))), (0, 0))


def tail(d):
    # curled tail sweeping out to the kitten's left, striped
    pts = [(700, 1560), (560, 1500), (470, 1380), (470, 1240), (540, 1130),
           (640, 1090)]
    curve(d, pts, 150, FUR)
    for (x, y) in [(500, 1330), (520, 1200), (590, 1115)]:
        d.arc([x - 90, y - 60, x + 90, y + 60], start=200, end=340,
              fill=FUR_DARK, width=26)


def body(d):
    # sitting body: wide rounded torso
    d.rounded_rectangle([660, 1120, 1388, 1720], radius=330, fill=FUR)
    # lighter belly patch
    d.ellipse([880, 1280, 1168, 1700], fill=FUR_LIGHT)
    # chest fluff scallops
    for cx in (900, 1024, 1148):
        d.ellipse([cx - 70, 1240, cx + 70, 1380], fill=FUR_LIGHT)
    # faint side stripes: short vertical strokes hugging the body sides
    for y in (1300, 1420, 1540):
        rounded_line(d, (740, y - 40), (800, y + 40), 22, FUR_DARK)
        rounded_line(d, (1308, y - 40), (1248, y + 40), 22, FUR_DARK)


def ear(d, side):
    """side = -1 left ear, +1 right ear (from the viewer's side).
    A wide, slightly rounded triangle so the ear reads as an ear,
    not a cone: soft corners, no balls at the tip or base."""
    cx = 1024 + side * 240
    base_y, tip_y = 660, 300
    tip_x = cx + side * 40
    outer = [(cx - 215, base_y), (tip_x, tip_y), (cx + 215, base_y + 20)]
    poly_round(d, outer, FUR, r=14)
    inner = [(cx - 120, base_y - 40), (tip_x - side * 6, tip_y + 130),
             (cx + 120, base_y - 20)]
    poly_round(d, inner, PINK, r=12)


def bow(d):
    # tiny pink bow tucked at the base of the kitten's left ear
    cx, cy = 800, 620
    poly_round(d, [(cx - 105, cy - 58), (cx - 12, cy), (cx - 105, cy + 58)],
               PINK, r=20)
    poly_round(d, [(cx + 105, cy - 58), (cx + 12, cy), (cx + 105, cy + 58)],
               PINK, r=20)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=PINK_SOFT)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=BROWN, width=5)


def eye(d, cx, cy):
    # huge round eye: white, amber iris, dark pupil, sparkle highlights
    d.ellipse([cx - 118, cy - 132, cx + 118, cy + 132], fill=WHITE)
    d.ellipse([cx - 118, cy - 132, cx + 118, cy + 132], outline=BROWN, width=8)
    d.ellipse([cx - 82, cy - 88, cx + 82, cy + 88], fill=EYE_AMBER)
    d.ellipse([cx - 40, cy - 62, cx + 40, cy + 62], fill=EYE_DARK)
    d.ellipse([cx - 52, cy - 78, cx - 4, cy - 30], fill=WHITE)   # big sparkle
    d.ellipse([cx + 22, cy + 34, cx + 52, cy + 64], fill=WHITE)  # small sparkle
    # lashes: three short strokes fanning out from each eye's outer top
    import math
    ox = 1 if cx > 1024 else -1
    angles = (-70, -50, -30) if ox > 0 else (-110, -130, -150)
    for k, deg in enumerate(angles):
        a = math.radians(deg)
        bx = cx + ox * (88 + k * 8)
        by = cy - 108 + k * 10
        ex = bx + 52 * math.cos(a)
        ey = by + 52 * math.sin(a)
        rounded_line(d, (int(bx), int(by)), (int(ex), int(ey)), 12, BROWN)


def head(img):
    d = ImageDraw.Draw(img)
    ear(d, -1)
    ear(d, +1)
    # head
    d.ellipse([664, 470, 1384, 1190], fill=FUR)
    # cheek fur tufts: small pointed tufts hugging the head's sides
    poly_round(d, [(672, 880), (612, 940), (682, 990)], FUR, r=10)
    poly_round(d, [(1376, 880), (1436, 940), (1366, 990)], FUR, r=10)
    # forehead stripes: the classic "M"
    rounded_line(d, (940, 560), (980, 680), 26, FUR_DARK)
    rounded_line(d, (1024, 540), (1024, 660), 26, FUR_DARK)
    rounded_line(d, (1108, 560), (1068, 680), 26, FUR_DARK)
    # muzzle
    d.ellipse([880, 930, 1168, 1120], fill=FUR_LIGHT)
    # eyes
    eye(d, 884, 830)
    eye(d, 1164, 830)
    # blush, soft
    blush = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    b = ImageDraw.Draw(blush)
    b.ellipse([700, 990, 850, 1070], fill=(244, 143, 158, 110))
    b.ellipse([1198, 990, 1348, 1070], fill=(244, 143, 158, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"), blush.filter(
        ImageFilter.GaussianBlur(26))), (0, 0))
    d = ImageDraw.Draw(img)
    # nose: little pink heart-triangle
    poly_round(d, [(984, 968), (1064, 968), (1024, 1022)], PINK, r=16)
    # mouth: tiny "w" under the nose
    d.arc([968, 1000, 1024, 1064], start=0, end=180, fill=BROWN, width=10)
    d.arc([1024, 1000, 1080, 1064], start=0, end=180, fill=BROWN, width=10)
    # whiskers
    for side in (-1, 1):
        for i, (dy, tilt) in enumerate(((0, -26), (26, 0), (52, 26))):
            x0 = 1024 + side * (150 + i * 6)
            y0 = 1000 + dy
            rounded_line(d, (x0, y0),
                         (x0 + side * 190, y0 + tilt), 8, (140, 100, 70))
    bow(d)


def paws(d):
    # front paws resting on the rug, toes and pink beans
    for cx in (880, 1168):
        d.rounded_rectangle([cx - 118, 1560, cx + 118, 1740], radius=90,
                            fill=FUR)
        d.rounded_rectangle([cx - 118, 1560, cx + 118, 1740], radius=90,
                            outline=FUR_DARK, width=6)
        for tx in (cx - 56, cx, cx + 56):
            d.line([(tx, 1660), (tx, 1720)], fill=FUR_DARK, width=8)
        d.ellipse([cx - 26, 1690, cx + 26, 1730], fill=PINK_SOFT)
    # back paws peeking at the sides
    d.ellipse([620, 1600, 760, 1730], fill=FUR)
    d.ellipse([1288, 1600, 1428, 1730], fill=FUR)


def yarn(d):
    # ball of red yarn by the kitten's right paw, with a loose thread
    # curling up to the paw
    cx, cy, r = 520, 1600, 140
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YARN)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=YARN_DARK, width=8)
    # thread wraps: bold curved bands across the ball
    for a, b in [(-140, -40), (-70, 40), (10, 120), (80, 170)]:
        d.arc([cx - r, cy - r, cx + r, cy + r], start=a, end=b,
              fill=YARN_DARK, width=22)
    d.arc([cx - r + 34, cy - r + 70, cx + r - 24, cy + r - 44],
          start=300, end=80, fill=YARN_DARK, width=18)
    # loose thread: an S-curve from the ball up to the kitten's paw
    curve(d, [(cx + 80, cy - 70), (660, 1460), (760, 1500), (800, 1580)],
          14, YARN_DARK)


def butterfly(d):
    # tiny orange butterfly above the kitten's right ear
    cx, cy = 1560, 470
    for s in (-1, 1):
        x0, x1 = sorted((cx + s * 12, cx + s * 130))
        d.ellipse([x0, cy - 110, x1, cy + 10], fill=(255, 179, 71))
        d.ellipse([x0, cy - 110, x1, cy + 10],
                  outline=BROWN, width=6)
        x0, x1 = sorted((cx + s * 12, cx + s * 95))
        d.ellipse([x0, cy + 10, x1, cy + 90], fill=(255, 205, 120))
        d.ellipse([x0, cy + 10, x1, cy + 90],
                  outline=BROWN, width=6)
    d.ellipse([cx - 26, cy - 70, cx + 26, cy + 90], fill=BROWN)
    d.ellipse([cx - 70, cy - 80, cx - 30, cy - 40], fill=WHITE)
    d.ellipse([cx + 30, cy - 80, cx + 70, cy - 40], fill=WHITE)
    rounded_line(d, (cx - 14, cy - 70), (cx - 60, cy - 150), 8, BROWN)
    rounded_line(d, (cx + 14, cy - 70), (cx + 60, cy - 150), 8, BROWN)
    d.ellipse([cx - 70, cy - 160, cx - 50, cy - 140], fill=BROWN)
    d.ellipse([cx + 50, cy - 160, cx + 70, cy - 140], fill=BROWN)


def flowers(d):
    # daisies and grass tufts in the bottom corners
    for (cx, cy, s) in [(180, 1830, 1.0), (1880, 1800, 0.9), (330, 1900, 0.8)]:
        for k in range(6):
            import math
            a = math.radians(k * 60)
            px, py = cx + int(46 * s * math.cos(a)), cy + int(46 * s * math.sin(a))
            d.ellipse([px - 26 * s, py - 26 * s, px + 26 * s, py + 26 * s],
                      fill=WHITE)
        d.ellipse([cx - 24 * s, cy - 24 * s, cx + 24 * s, cy + 24 * s],
                  fill=(255, 201, 60))
    for (x, y) in [(120, 1960), (1700, 1940), (1960, 1900)]:
        for dx in (-40, 0, 40):
            rounded_line(d, (x + dx, y + 60), (x + dx + 14, y - 30), 10, GREEN)


def draw(path):
    img = Image.new("RGB", (S, S))
    background(img)
    rug_and_shadow(img)
    d = ImageDraw.Draw(img)
    tail(d)
    body(d)
    head(img)
    d = ImageDraw.Draw(img)
    paws(d)
    yarn(d)
    butterfly(d)
    flowers(d)
    # sparkles near the butterfly and the bow
    star(d, 1420, 330, 34, (255, 220, 120))
    star(d, 700, 420, 26, (255, 220, 120))
    star(d, 1700, 700, 24, (255, 255, 255))
    img = img.resize((OUT, OUT), Image.LANCZOS)
    img.save(path, "PNG", optimize=True)
    return path
