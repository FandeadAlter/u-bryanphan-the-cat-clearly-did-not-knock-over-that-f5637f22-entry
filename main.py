#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws one square 1024x1024 PNG with Pillow only: a prim ginger cat sitting
beside a tipped teal coffee mug, one paw still frozen in the air, huge
innocent eyes looking pointedly the other way, coffee paw-prints and an
arrow-shaped puddle giving the whole game away.
Writes /output/entry.png in the judging sandbox, else ./entry.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 4                      # supersample factor, downscaled at the end
W = 1024 * S


def P(*pts):
    return [(x * S, y * S) for x, y in pts]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def ell(d, b, **kw):
    d.ellipse(box(*b), **kw)


def poly(d, pts, **kw):
    d.polygon(P(*pts), **kw)


def line(d, pts, fill, width):
    d.line(P(*pts), fill=fill, width=int(width * S), joint="curve")
    for x, y in (pts[0], pts[-1]):          # round caps
        r = width / 2
        ell(d, (x - r, y - r, x + r, y + r), fill=fill)


def arc(d, b, a0, a1, fill, width):
    d.arc(box(*b), a0, a1, fill=fill, width=int(width * S))


def blob(d, cx, cy, rx, ry, wobble, fill, seed=0):
    """Organic puddle-ish blob from a wobbled ellipse outline."""
    pts = []
    for i in range(72):
        t = i / 72 * 2 * math.pi
        w = 1 + wobble * math.sin(3 * t + seed) + wobble * 0.6 * math.sin(5 * t + seed * 2)
        pts.append((cx + rx * w * math.cos(t), cy + ry * w * math.sin(t)))
    poly(d, pts, fill=fill)


# palette -----------------------------------------------------------------
WALL_TOP, WALL_BOT = (252, 231, 199), (248, 205, 160)
TABLE_TOP, TABLE_BOT = (176, 113, 66), (128, 76, 42)
FUR, FUR_DARK, FUR_LIGHT = (244, 158, 74), (214, 116, 44), (255, 226, 188)
CREAM = (255, 244, 224)
TEAL, TEAL_DARK, TEAL_LIGHT = (38, 150, 152), (24, 108, 114), (96, 196, 196)
COFFEE, COFFEE_LT = (84, 46, 24), (140, 88, 48)
INK = (58, 36, 28)
PINK = (245, 140, 150)


def background(img):
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(1024):                    # warm wall gradient
        t = y / 1024
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.rectangle(box(0, y, 1024, y + 1), fill=c)
    # window, top-left, soft daylight
    d.rounded_rectangle(box(56, 52, 352, 392), radius=18 * S, fill=(255, 248, 226), outline=(196, 140, 92), width=10 * S)
    d.rounded_rectangle(box(76, 72, 332, 372), radius=12 * S, fill=(196, 231, 238))
    ell(d, (96, 92, 196, 192), fill=(255, 236, 160))                    # sun
    blob(d, 252, 150, 62, 24, 0.08, (255, 255, 255, 230), seed=1)       # clouds
    blob(d, 150, 292, 74, 26, 0.08, (255, 255, 255, 210), seed=4)
    line(d, [(204, 72), (204, 372)], (196, 140, 92), 9)
    line(d, [(76, 222), (332, 222)], (196, 140, 92), 9)
    # light spill across the wall / table
    poly(d, [(90, 392), (340, 392), (700, 760), (260, 760)], fill=(255, 240, 190, 52))
    # shelf top-right with jars (kitchen cue, kept quiet)
    d.rounded_rectangle(box(636, 196, 972, 220), radius=8 * S, fill=(168, 104, 60))
    for x, h, c in [(656, 86, (222, 120, 92)), (732, 64, (120, 172, 140)), (806, 96, (232, 190, 96))]:
        d.rounded_rectangle(box(x, 196 - h, x + 58, 196), radius=10 * S, fill=c)
        d.rectangle(box(x + 6, 196 - h - 12, x + 52, 196 - h + 4), fill=(120, 78, 48))
    # hanging plant far right
    line(d, [(940, 0), (940, 70)], (120, 90, 60), 5)
    poly(d, [(896, 70), (984, 70), (966, 132), (914, 132)], fill=(206, 110, 78))
    for dx, dy in [(-38, 30), (-14, 52), (16, 48), (40, 26), (0, 66)]:
        line(d, [(940, 76), (940 + dx, 76 + dy)], (84, 148, 92), 7)
        ell(d, (940 + dx - 15, 76 + dy - 10, 940 + dx + 15, 76 + dy + 12), fill=(104, 176, 108))
    # table
    for y in range(700, 1024):
        t = (y - 700) / 324
        c = tuple(int(TABLE_TOP[i] + (TABLE_BOT[i] - TABLE_TOP[i]) * t) for i in range(3))
        d.rectangle(box(0, y, 1024, y + 1), fill=c)
    d.rectangle(box(0, 700, 1024, 712), fill=(206, 146, 90))
    for y in (772, 852, 940):                # plank seams
        line(d, [(0, y), (1024, y + 6)], (110, 64, 36, 120), 4)
    return d


def cat(d):
    # soft shadow on the table
    ell(d, (176, 848, 592, 936), fill=(90, 50, 26, 90))
    # ears (behind head)
    poly(d, [(248, 292), (272, 118), (384, 210)], fill=FUR)
    poly(d, [(402, 206), (512, 112), (534, 292)], fill=FUR)
    poly(d, [(276, 262), (292, 164), (350, 216)], fill=PINK)
    poly(d, [(436, 210), (498, 158), (510, 262)], fill=PINK)
    # sitting body: wide haunches, upright chest
    ell(d, (196, 520, 566, 912), fill=FUR)
    ell(d, (248, 452, 522, 884), fill=FUR)
    ell(d, (302, 540, 476, 884), fill=CREAM)                 # chest / belly
    for x, y in [(232, 620), (224, 700), (528, 630), (536, 712)]:   # flank stripes
        arc(d, (x - 34, y - 16, x + 34, y + 40), 300, 60, FUR_DARK, 13)
    # straight front leg (the prim one)
    d.rounded_rectangle(box(316, 640, 384, 886), radius=32 * S, fill=FUR)
    # raised front leg, frozen mid-air toward the mug: the caught paw
    line(d, [(505, 638), (552, 582), (596, 522)], FUR, 62)
    ell(d, (556, 462, 650, 556), fill=FUR)                   # raised paw
    for dx, dy in [(-24, -34), (2, -42), (28, -32)]:         # toe beans
        ell(d, (603 + dx - 11, 509 + dy - 13, 603 + dx + 11, 509 + dy + 13), fill=PINK)
    ell(d, (588, 500, 620, 534), fill=PINK)                  # main pad
    # tail curled primly around the front paws, ends tucked by the body
    arc(d, (202, 738, 580, 950), 4, 176, FUR, 46)
    arc(d, (202, 738, 580, 950), 4, 38, FUR_DARK, 46)        # dark tail tip
    arc(d, (222, 758, 560, 930), 100, 122, FUR_DARK, 44)     # tail stripes
    arc(d, (222, 758, 560, 930), 142, 160, FUR_DARK, 44)
    arc(d, (226, 762, 556, 926), 6, 174, FUR_DARK, 5)        # tail top edge
    arc(d, (202, 738, 580, 950), 14, 166, FUR_DARK, 5)       # tail bottom edge
    # grounded front paw, toes together, very proper
    ell(d, (306, 848, 398, 902), fill=FUR_LIGHT)
    for x in (334, 358):
        line(d, [(x, 862), (x, 890)], FUR_DARK, 6)
    ell(d, (420, 848, 502, 900), fill=FUR_LIGHT)             # hind paw peeking out
    for x in (448, 472):
        line(d, [(x, 862), (x, 888)], FUR_DARK, 6)

    # head
    ell(d, (208, 198, 562, 522), fill=FUR)
    for x in (330, 385, 440):                                # forehead tabby stripes
        line(d, [(x, 216), (x - 6, 262)], FUR_DARK, 14)
    for x, y in [(228, 392), (542, 392)]:                    # cheek stripes
        line(d, [(x, y), (x + (26 if x < 385 else -26), y + 10)], FUR_DARK, 11)
    ell(d, (292, 392, 480, 508), fill=CREAM)                 # muzzle
    ell(d, (238, 402, 316, 452), fill=(248, 160, 140, 110))  # blush
    ell(d, (456, 402, 534, 452), fill=(248, 160, 140, 110))

    # huge innocent eyes, pupils slid up-left, away from the mug
    for cx in (318, 452):
        ell(d, (cx - 52, 292, cx + 52, 408), fill=(255, 255, 255))
        ell(d, (cx - 52, 292, cx + 52, 408), outline=INK, width=7 * S)
        ix, iy = cx - 20, 330                                # iris looks away
        ell(d, (ix - 34, iy - 40, ix + 34, iy + 40), fill=(96, 168, 92))
        ell(d, (ix - 19, iy - 30, ix + 19, iy + 30), fill=(30, 26, 24))
        ell(d, (ix - 16, iy - 30, ix + 2, iy - 12), fill=(255, 255, 255))
        ell(d, (ix + 6, iy + 8, ix + 18, iy + 20), fill=(255, 255, 255, 220))
        arc(d, (cx - 54, 252, cx + 54, 322), 195, 345, INK, 10)   # raised brow
    # nose + tiny innocent mouth
    poly(d, [(366, 424), (406, 424), (386, 446)], fill=(232, 104, 122))
    arc(d, (352, 438, 388, 472), 15, 165, INK, 7)
    arc(d, (384, 438, 420, 472), 15, 165, INK, 7)
    # whiskers; the mug-side ones carry the evidence
    for y0, y1 in [(424, 404), (442, 442), (458, 478)]:
        line(d, [(300, y0), (196, y1)], (255, 252, 246), 6)
        line(d, [(472, y0), (584, y1)], (255, 252, 246), 6)
    # one coffee droplet clinging to the top right whisker
    ell(d, (566, 392, 592, 426), fill=COFFEE)
    poly(d, [(566, 404), (592, 404), (579, 382)], fill=COFFEE)
    ell(d, (572, 400, 582, 412), fill=COFFEE_LT)


def paw_print(d, cx, cy, scale=1.0, alpha=235):
    c = COFFEE + (alpha,)
    ell(d, (cx - 17 * scale, cy - 8 * scale, cx + 17 * scale, cy + 16 * scale), fill=c)
    for dx, dy in [(-20, -16), (0, -23), (20, -16)]:
        ell(d, (cx + dx * scale - 8 * scale, cy + dy * scale - 10 * scale,
                cx + dx * scale + 8 * scale, cy + dy * scale + 10 * scale), fill=c)


def spill_and_mug(d):
    # arrow-shaped puddle, pointing straight at the suspect
    poly(d, [(492, 898), (668, 848), (668, 950)], fill=COFFEE)
    blob(d, 758, 902, 196, 54, 0.07, COFFEE, seed=2)
    blob(d, 716, 890, 118, 30, 0.10, COFFEE_LT, seed=5)      # glossy sheen
    for x, y, r in [(596, 838, 10), (884, 842, 13), (934, 902, 9), (650, 966, 8), (846, 962, 11)]:
        ell(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=COFFEE)   # splashes
    # coffee paw-prints leading from the puddle to the cat
    paw_print(d, 688, 984, 0.85)
    paw_print(d, 606, 1002, 0.75, alpha=205)
    paw_print(d, 512, 990, 0.65, alpha=175)

    # tipped mug on its side, mouth facing the cat
    ell(d, (668, 838, 962, 892), fill=(90, 50, 26, 80))      # shadow
    arc(d, (798, 612, 908, 752), 166, 374, TEAL_DARK, 25)    # handle loop up, ends on the body
    poly(d, [(706, 676), (896, 696), (896, 848), (706, 866)], fill=TEAL)
    poly(d, [(706, 676), (896, 696), (896, 742), (706, 724)], fill=TEAL_LIGHT)
    ell(d, (862, 696, 930, 848), fill=TEAL_DARK)             # base end
    ell(d, (878, 724, 918, 820), fill=TEAL)
    ell(d, (664, 672, 748, 870), fill=TEAL_LIGHT)            # rim
    ell(d, (678, 690, 736, 852), fill=COFFEE)                # coffee still inside
    ell(d, (690, 716, 720, 792), fill=COFFEE_LT)
    # a paw-print stamped on the mug itself
    paw_print(d, 806, 786, 1.05, alpha=200)
    # last drip falling from the lip into the puddle
    line(d, [(700, 858), (700, 884)], COFFEE, 9)
    ell(d, (690, 878, 710, 902), fill=COFFEE)
    # steam curls: it was fresh, and recently upright
    for x in (700, 762):
        arc(d, (x - 22, 566, x + 22, 640), 300, 130, (255, 255, 255, 150), 7)
        arc(d, (x - 16, 498, x + 28, 570), 130, 320, (255, 255, 255, 105), 6)
    # freeze lines by the raised paw: caught in the act
    for x0, y0, x1, y1 in [(668, 452, 706, 430), (682, 508, 724, 508), (664, 562, 700, 586)]:
        line(d, [(x0, y0), (x1, y1)], INK, 9)


def foreground(d, img):
    # arrowhead of spilled coffee in front of the tail, pointing at the cat
    poly(d, [(462, 956), (648, 898), (648, 994)], fill=COFFEE)
    line(d, [(524, 948), (636, 922)], COFFEE_LT, 10)
    # tilted halo: butter would not melt, apparently
    halo = Image.new("RGBA", (260 * S, 90 * S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([14 * S, 22 * S, 246 * S, 68 * S], outline=(250, 196, 64, 255), width=13 * S)
    halo = halo.rotate(11, resample=Image.BICUBIC, expand=True)
    img.paste(halo, (int(252 * S), int(38 * S)), halo)


def main():
    img = Image.new("RGB", (W, W), WALL_TOP)
    d = background(img)
    spill_and_mug(d)          # puddle under the cat's paws, mug beside it
    cat(d)
    foreground(d, img)
    img = img.resize((1024, 1024), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
