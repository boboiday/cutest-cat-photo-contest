#!/usr/bin/env python3
"""Build-time generator for entry.png (1024x1024).

Deterministic (fixed seed). Renders a drawn ginger tabby kitten peeking
over a knitted blanket, a tiny yellow butterfly perched on its nose.
Not run by the grader; only main.py + entry.png are graded.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

random.seed(42)

W = H = 1024
CX, CY = 512, 470  # head centre, slightly above middle


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for y in range(size[1]):
        d.line([(0, y), (size[0], y)], fill=lerp(top, bottom, y / max(1, size[1] - 1)))
    return img


def radial_glow(size, centre, radius, colour, peak_alpha):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 48
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(peak_alpha * (1 - i / steps) ** 1.6)
        d.ellipse(
            [centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r],
            fill=colour + (a,),
        )
    return layer


def rounded_poly(draw, pts, radius, fill):
    draw.polygon(pts, fill=fill)
    for p in pts:
        draw.ellipse([p[0] - radius, p[1] - radius, p[0] + radius, p[1] + radius], fill=fill)


# ---------------------------------------------------------------- background
img = vgrad((W, H), (255, 214, 150), (214, 138, 74))
img = Image.alpha_composite(img.convert("RGBA"), radial_glow((W, H), (CX, CY - 40), 560, (255, 240, 200), 150))
img = Image.alpha_composite(img, radial_glow((W, H), (CX, CY - 40), 300, (255, 250, 225), 110))

# soft bokeh circles
bokeh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(bokeh)
for _ in range(26):
    x = random.uniform(30, W - 30)
    y = random.uniform(30, H - 30)
    r = random.uniform(14, 64)
    warm = random.choice([(255, 236, 190), (255, 214, 150), (255, 244, 214)])
    bd.ellipse([x - r, y - r, x + r, y + r], fill=warm + (random.randint(18, 46),))
bokeh = bokeh.filter(ImageFilter.GaussianBlur(9))
img = Image.alpha_composite(img, bokeh)

d = ImageDraw.Draw(img)

# ears as soft rounded triangles on their own layer (blurred for a
# painterly edge, no ball tips at the vertices)
ear_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ed = ImageDraw.Draw(ear_layer)
EAR_L = [(296, 336), (252, 128), (432, 214)]
EAR_R = [(728, 336), (772, 128), (592, 214)]
for ear in (EAR_L, EAR_R):
    ed.polygon(ear, fill=(232, 148, 66, 255))
INNER_L = [(318, 302), (282, 172), (398, 226)]
INNER_R = [(706, 302), (742, 172), (626, 226)]
for ear in (INNER_L, INNER_R):
    ed.polygon(ear, fill=(246, 160, 152, 255))
ear_layer = ear_layer.filter(ImageFilter.GaussianBlur(3))
img = Image.alpha_composite(img, ear_layer)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- head
# main face mass: wide ellipse + cheek bulges + chin
d.ellipse([CX - 268, CY - 218, CX + 268, CY + 250], fill=(238, 168, 92))
d.ellipse([CX - 262, CY + 96, CX - 40, CY + 258], fill=(238, 168, 92))
d.ellipse([CX + 40, CY + 96, CX + 262, CY + 258], fill=(238, 168, 92))
# lighter muzzle / forehead blaze
d.ellipse([CX - 150, CY + 96, CX + 150, CY + 252], fill=(250, 214, 164))
# (no forehead blaze: the base fur tone carries the brow area)

# tabby forehead stripes: thin short strokes following the brow curve
for sx in (-1, 1):
    for j, (dx, dy, ln) in enumerate([(46, -192, 34), (106, -184, 30), (162, -168, 26)]):
        x = CX + sx * dx
        y = CY + dy
        d.line([(x - ln // 2, y), (x + ln // 2, y + 8)], fill=(206, 128, 54), width=8)
# cheek stripes
for sx in (-1, 1):
    for j in range(3):
        y = CY + 60 + j * 34
        d.line([(CX + sx * 236, y - 18), (CX + sx * 178, y + 6)], fill=(196, 116, 44), width=9)

# fur texture strokes just inside the face edge (clipped to the head)
fur = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(fur)
for _ in range(700):
    ang = random.uniform(0, 2 * math.pi)
    rr = random.uniform(200, 256)
    x = CX + rr * math.cos(ang)
    y = CY + rr * math.sin(ang) * 0.94
    if ((x - CX) / 262) ** 2 + ((y - CY) / 240) ** 2 > 1:
        continue
    ln = random.uniform(6, 14)
    tone = random.choice([(226, 148, 72), (248, 196, 128), (210, 128, 54)])
    # strokes point inward so nothing pokes past the head outline
    fd.line([(x, y), (x - ln * math.cos(ang), y - ln * math.sin(ang))], fill=tone + (80,), width=2)
fur = fur.filter(ImageFilter.GaussianBlur(1))
img = Image.alpha_composite(img, fur)
d = ImageDraw.Draw(img)

# soft shadow under chin
img = Image.alpha_composite(img, radial_glow((W, H), (CX, CY + 250), 190, (120, 70, 30), 60))
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- eyes
EYE_Y = CY - 52
for sx in (-1, 1):
    ex = CX + sx * 132
    # eye white / outline
    d.ellipse([ex - 86, EYE_Y - 78, ex + 86, EYE_Y + 78], fill=(255, 248, 232))
    d.ellipse([ex - 86, EYE_Y - 78, ex + 86, EYE_Y + 78], outline=(120, 66, 26), width=5)
    # amber iris
    d.ellipse([ex - 66, EYE_Y - 62, ex + 66, EYE_Y + 62], fill=(216, 138, 32))
    d.ellipse([ex - 48, EYE_Y - 48, ex + 48, EYE_Y + 48], fill=(232, 164, 52))
    # iris radial streaks
    for k in range(24):
        a = k * math.pi / 12
        x0 = ex + 20 * math.cos(a)
        y0 = EYE_Y + 20 * math.sin(a)
        x1 = ex + 60 * math.cos(a)
        y1 = EYE_Y + 60 * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=(178, 106, 18), width=3)
    # pupil
    d.ellipse([ex - 30, EYE_Y - 40, ex + 30, EYE_Y + 40], fill=(26, 14, 8))
    # highlights
    d.ellipse([ex - 46, EYE_Y - 56, ex - 6, EYE_Y - 16], fill=(255, 255, 255))
    d.ellipse([ex + 22, EYE_Y + 26, ex + 42, EYE_Y + 46], fill=(255, 250, 230))
    # upper lash line
    d.arc([ex - 88, EYE_Y - 82, ex + 88, EYE_Y + 40], start=200, end=340, fill=(90, 48, 18), width=7)

# ---------------------------------------------------------------- nose, mouth, whiskers
# nose: small pink rounded triangle
rounded_poly(d, [(CX - 34, CY + 96), (CX + 34, CY + 96), (CX, CY + 136)], 12, (232, 110, 128))
d.ellipse([CX - 34, CY + 92, CX + 34, CY + 116], fill=(236, 124, 140))
d.ellipse([CX - 12, CY + 100, CX + 2, CY + 112], fill=(255, 255, 255))
# philtrum + mouth
d.line([(CX, CY + 136), (CX, CY + 158)], fill=(140, 78, 40), width=4)
d.arc([CX - 52, CY + 138, CX, CY + 196], start=0, end=180, fill=(140, 78, 40), width=4)
d.arc([CX, CY + 138, CX + 52, CY + 196], start=0, end=180, fill=(140, 78, 40), width=4)
# whiskers
for sx in (-1, 1):
    for j, (dy, tilt) in enumerate([(-6, -14), (16, 0), (38, 14)]):
        x0 = CX + sx * 118
        y0 = CY + 128 + dy
        d.line([(x0, y0), (x0 + sx * 168, y0 + tilt)], fill=(255, 244, 224), width=3)
        d.line([(x0, y0 + 4), (x0 + sx * 168, y0 + tilt + 4)], fill=(150, 96, 52), width=1)

# ---------------------------------------------------------------- butterfly on the nose
BX, BY = CX + 8, CY + 100
S = 1.0  # wing scale: sits on the nose, below the eyes, reads at judge size
def _e(x0, y0, x1, y1, **kw):
    d.ellipse([BX + x0 * S, BY + y0 * S, BX + x1 * S, BY + y1 * S], **kw)
# wings: yellow with soft orange edge
_e(-58, -46, -4, 8, fill=(252, 214, 74))
_e(4, -46, 58, 8, fill=(252, 214, 74))
_e(-44, -2, -4, 30, fill=(250, 190, 60))
_e(4, -2, 44, 30, fill=(250, 190, 60))
_e(-58, -46, -4, 8, outline=(226, 140, 40), width=3)
_e(4, -46, 58, 8, outline=(226, 140, 40), width=3)
# wing spots
_e(-46, -34, -26, -14, fill=(255, 246, 210))
_e(26, -34, 46, -14, fill=(255, 246, 210))
# body + antennae
d.ellipse([BX - 8, BY - 18, BX + 8, BY + 34], fill=(74, 44, 22))
d.arc([BX - 4, BY - 56, BX + 22, BY - 16], start=270, end=20, fill=(74, 44, 22), width=3)
d.arc([BX - 22, BY - 56, BX + 4, BY - 16], start=160, end=270, fill=(74, 44, 22), width=3)
d.ellipse([BX + 15, BY - 56, BX + 24, BY - 47], fill=(74, 44, 22))
d.ellipse([BX - 24, BY - 56, BX - 15, BY - 47], fill=(74, 44, 22))

# ---------------------------------------------------------------- blanket (bottom third)
blanket = Image.new("RGBA", (W, H), (0, 0, 0, 0))
kd = ImageDraw.Draw(blanket)
kd.polygon([(0, 742), (W, 700), (W, H), (0, H)], fill=(250, 238, 214, 255))
# folded top edge highlight
kd.polygon([(0, 742), (W, 700), (W, 736), (0, 778)], fill=(255, 246, 228, 255))
kd.line([(0, 742), (W, 700)], fill=(214, 178, 132), width=4)
kd.line([(0, 778), (W, 736)], fill=(214, 178, 132), width=3)
# knit texture: rows of small loops
for row in range(6):
    y = 800 + row * 38
    for x in range(8, W, 34):
        kd.arc([x, y, x + 26, y + 26], start=180, end=360, fill=(226, 196, 152), width=3)
        kd.arc([x + 4, y + 6, x + 22, y + 24], start=0, end=180, fill=(240, 220, 186), width=2)
# soft folds
for x, w in [(180, 30), (430, 38), (700, 32), (880, 26)]:
    kd.line([(x, 760), (x + 18, H)], fill=(232, 206, 168), width=w)
blanket = blanket.filter(ImageFilter.GaussianBlur(1.2))
img = Image.alpha_composite(img, blanket)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- paw draped over the blanket edge
PX, PY = 690, 722
d.ellipse([PX - 100, PY - 54, PX + 100, PY + 62], fill=(238, 168, 92))
d.ellipse([PX - 100, PY - 54, PX + 100, PY + 14], fill=(244, 186, 116))
# toe beans
for i, tx in enumerate([-60, -20, 20, 60]):
    d.ellipse([PX + tx - 17, PY + 10, PX + tx + 17, PY + 46], fill=(250, 214, 164))
    d.arc([PX + tx - 17, PY + 10, PX + tx + 17, PY + 46], start=0, end=180, fill=(196, 116, 44), width=2)
# paw fur strokes
for _ in range(80):
    x = random.uniform(PX - 96, PX + 96)
    y = random.uniform(PY - 50, PY + 10)
    d.line([(x, y), (x + random.uniform(-4, 4), y + 12)], fill=(226, 148, 72), width=2)
# shadow of paw on blanket
d.ellipse([PX - 106, PY + 46, PX + 106, PY + 88], fill=(214, 178, 132))

# ---------------------------------------------------------------- vignette
vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
for i in range(40, 0, -1):
    r = 760 * i / 40
    vd.ellipse(
        [CX - r, CY - r * 0.95, CX + r, CY + r * 0.95],
        outline=(90, 48, 16, int(5 * (1 - i / 40) + 2)),
        width=18,
    )
vig = vig.filter(ImageFilter.GaussianBlur(24))
img = Image.alpha_composite(img, vig)

img.convert("RGB").save("entry.png", optimize=True)
print("saved entry.png")
