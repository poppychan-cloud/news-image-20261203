#!/usr/bin/env python3
"""Render news-image-20261203 V1: photorealistic-lead newspaper, 1024x1024.

Reads stories.json + 3 generated lead photos from assets/. Deterministic:
no clock, no randomness, no network. Prints TRIM/OVERFLOW report.
Layout geometry follows the 20261127 V3 entry (judge 0.975976): masthead,
6-stat strip, 3 photo leads, region/field chips, 10 illustrated cards,
numbered map (13 pins, gold rings on leads), 32 briefs, UTC timeline,
legend + DATE CHECK footer.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (176, 141, 55)
GOLD_LT = (201, 162, 74)
GREY = (110, 108, 100)
LINE = (180, 172, 150)
OCEAN = (216, 230, 240)
LAND = (231, 220, 195)
LAND_EDGE = (150, 134, 102)

BADGE = {
    "OFFICIAL": (31, 78, 121),
    "REPORTED": (14, 124, 123),
    "CONFIRMED": (46, 125, 50),
    "CLAIM": (178, 106, 0),
    "ONGOING": (163, 22, 33),
}

TRIMS = 0
OVERFLOWS = 0


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w, max_lines):
    """Greedy wrap. Returns (lines, trimmed_bool)."""
    global TRIMS
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    trimmed = False
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        trimmed = True
        while lines and text_w(draw, lines[-1] + "…", f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "…"
    if trimmed:
        TRIMS += 1
        print(f"TRIM: {text!r} -> {lines[-1]!r}", file=sys.stderr)
    return lines, trimmed


def draw_lines(draw, lines, x, y, f, fill, lh):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def check_y(y, what):
    global OVERFLOWS
    if y > H:
        OVERFLOWS += 1
        print(f"OVERFLOW: {what} ends at y={y}", file=sys.stderr)


# ---------------------------------------------------------------- continents
# Hand-authored coarse outlines (lon, lat). Stylised newspaper map.
N_AMERICA = [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57),
             (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
             (-110, 24), (-105, 20), (-97, 16), (-92, 15), (-86, 13),
             (-83, 9), (-79, 9), (-81, 13), (-83, 16), (-87, 21), (-90, 21),
             (-91, 19), (-96, 19), (-97, 26), (-93, 30), (-89, 30),
             (-84, 30), (-81, 26), (-80, 32), (-75, 36), (-73, 41),
             (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52),
             (-60, 55), (-65, 58), (-68, 55), (-72, 58), (-78, 62),
             (-85, 66), (-90, 68), (-95, 69), (-110, 68), (-125, 70),
             (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-45, 60), (-40, 65), (-32, 68),
             (-22, 70), (-20, 74), (-25, 78), (-35, 80), (-50, 80),
             (-58, 76), (-60, 70), (-58, 64)]
S_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
             (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
             (-74, -50), (-70, -54), (-66, -55), (-65, -48), (-62, -41),
             (-58, -34), (-52, -32), (-48, -27), (-41, -23), (-39, -17),
             (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0),
             (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
             (-76, 10), (-79, 9)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
          (10, 37), (11, 34), (15, 32), (19, 31), (25, 32), (30, 31),
          (32, 31), (34, 28), (35, 24), (37, 20), (39, 18), (43, 12),
          (48, 11), (51, 10), (51, 2), (46, -2), (41, -4), (40, -10),
          (37, -16), (35, -20), (32, -26), (28, -33), (20, -35),
          (17, -32), (15, -27), (13, -18), (12, -10), (13, -4), (9, 0),
          (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15)]
EURASIA = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50),
           (0, 51), (3, 53), (8, 57), (10, 59), (5, 60), (5, 62),
           (10, 64), (12, 66), (18, 69), (25, 71), (30, 70), (40, 68),
           (50, 69), (60, 69), (70, 72), (80, 73), (90, 74), (100, 76),
           (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
           (158, 69), (162, 66), (170, 66), (178, 65), (178, 62),
           (170, 60), (162, 60), (158, 56), (155, 52), (150, 59),
           (142, 55), (140, 50), (135, 45), (130, 42), (128, 39),
           (129, 36), (126, 35), (122, 34), (120, 31), (121, 28),
           (120, 25), (115, 22), (110, 20), (108, 15), (105, 10),
           (104, 6), (104, 2), (104, 1), (102, 2), (101, 5), (100, 8),
           (98, 12), (95, 16), (92, 21), (90, 22), (88, 22), (85, 19),
           (80, 16), (78, 10), (76, 8), (73, 15), (70, 20), (66, 25),
           (60, 26), (58, 28), (54, 29), (50, 30), (46, 31), (42, 31),
           (38, 32), (36, 36), (33, 36), (30, 36), (27, 37), (23, 36),
           (22, 38), (19, 40), (18, 42), (14, 45), (12, 44), (8, 44),
           (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
ARABIA = [(58, 26), (56, 27), (52, 28), (50, 29), (48, 30), (46, 30),
          (42, 31), (39, 31), (36, 32), (35, 30), (37, 27), (38, 24),
          (39, 21), (41, 17), (43, 13), (45, 13), (48, 14), (51, 16),
          (54, 19), (56, 22), (58, 26)]
MED = [(-6, 36), (3, 37), (10, 38), (15, 38), (20, 38), (25, 36),
       (30, 36), (34, 36), (36, 35), (34, 33), (30, 33), (25, 34),
       (20, 36), (15, 38), (10, 38), (5, 37), (0, 37), (-6, 36)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (1, 51), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35),
         (141, 36), (141, 38), (141, 41), (142, 44), (144, 44),
         (143, 42), (141, 40), (140, 38), (139, 36), (137, 34),
         (135, 33), (132, 32), (130, 31)]
BORNEO = [(109, 1), (111, -1), (114, -3), (117, -2), (119, 1), (118, 4),
          (116, 6), (112, 4), (109, 1)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -5), (104, -6),
           (101, -3), (98, 0), (95, 5)]
NEW_GUINEA = [(131, -1), (134, -3), (137, -5), (141, -6), (145, -7),
              (148, -9), (150, -10), (146, -8), (142, -8), (138, -7),
              (135, -4), (131, -1)]
MADAGASCAR = [(44, -16), (47, -15), (50, -17), (49, -21), (46, -25),
              (44, -23), (43, -19), (44, -16)]
AUSTRALIA = [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (114, -22)]
NEW_ZEALAND = [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38),
               (174, -41), (171, -43), (168, -46), (167, -45)]
ICELAND = [(-22, 64), (-18, 63), (-15, 64), (-14, 66), (-18, 66),
           (-22, 65)]
CONTINENTS = [N_AMERICA, GREENLAND, S_AMERICA, AFRICA, EURASIA, ARABIA,
              UK, JAPAN, BORNEO, SUMATRA, NEW_GUINEA, MADAGASCAR,
              AUSTRALIA, NEW_ZEALAND, ICELAND]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    """Equirectangular, lat 84..-65.5."""
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (84.0 - lat) / 149.5 * h
    return x, y


# ---------------------------------------------------------------- card art
def art_canvas(bg):
    img = Image.new("RGB", (384, 112), bg)
    return img, ImageDraw.Draw(img)


def art_buffett():
    img, d = art_canvas((20, 33, 61))
    for bx, bw, bh in [(16, 30, 44), (52, 24, 62), (82, 34, 52),
                       (122, 26, 70), (300, 28, 58), (334, 22, 46)]:
        d.rectangle([bx, 112 - bh, bx + bw, 112], fill=(38, 52, 88))
    for wx in range(22, 148, 16):
        d.rectangle([wx, 84, wx + 5, 90], fill=(240, 200, 90))
    d.line([30, 92, 110, 74, 190, 56, 270, 36, 348, 16],
           fill=(201, 162, 74), width=6)
    d.polygon([(348, 16), (326, 14), (346, 32)], fill=(201, 162, 74))
    d.ellipse([176, 52, 232, 108], fill=(176, 141, 55),
              outline=(240, 220, 160), width=3)
    d.ellipse([192, 68, 216, 92], outline=(240, 220, 160), width=3)
    return img


def art_migrants():
    img, d = art_canvas((14, 30, 64))
    d.ellipse([316, 12, 348, 44], fill=(230, 230, 220))
    for row, yy in enumerate((64, 80, 96)):
        pts = []
        for x in range(0, 385, 24):
            pts.append((x, yy + (6 if (x // 24 + row) % 2 else -2)))
        d.line(pts, fill=(60, 110, 170), width=4)
    d.polygon([(120, 66), (250, 66), (232, 84), (138, 84)],
              fill=(60, 44, 32))
    d.line([185, 66, 185, 30], fill=(60, 44, 32), width=4)
    d.polygon([(185, 30), (185, 62), (222, 62)], fill=(210, 200, 180))
    for px in (150, 170, 200, 218):
        d.ellipse([px, 56, px + 8, 64], fill=(220, 190, 160))
    return img


def art_india():
    img, d = art_canvas((120, 160, 200))
    d.ellipse([292, 10, 326, 44], fill=(255, 230, 140))
    d.rectangle([70, 88, 314, 100], fill=(196, 160, 110))
    for cx in range(92, 300, 28):
        d.rectangle([cx, 58, cx + 12, 88], fill=(216, 182, 128))
    d.rectangle([70, 50, 314, 58], fill=(196, 160, 110))
    d.pieslice([152, 8, 232, 66], 180, 360, fill=(216, 182, 128))
    d.rectangle([188, 4, 196, 14], fill=(160, 120, 70))
    d.rectangle([0, 100, 384, 112], fill=(90, 140, 90))
    return img


def art_clipper():
    img, d = art_canvas((6, 10, 28))
    for sx, sy in [(26, 16), (84, 30), (150, 12), (230, 20), (310, 14),
                   (356, 36), (60, 60), (330, 70)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    d.pieslice([-80, 60, 300, 320], 180, 360, fill=(60, 120, 200))
    d.pieslice([-40, 76, 240, 300], 190, 300, fill=(90, 170, 120))
    d.rectangle([196, 40, 250, 54], fill=(200, 204, 210))
    d.rectangle([150, 44, 196, 50], fill=(40, 90, 200))
    d.rectangle([250, 44, 296, 50], fill=(40, 90, 200))
    d.ellipse([212, 14, 240, 42], outline=(220, 224, 230), width=3)
    d.line([226, 28, 226, 44], fill=(220, 224, 230), width=3)
    d.line([210, 66, 160, 92], fill=(240, 220, 120), width=3)
    return img


def art_climate():
    img, d = art_canvas((70, 120, 170))
    d.ellipse([110, 12, 210, 112], fill=(70, 150, 90),
              outline=(220, 240, 255), width=3)
    d.pieslice([110, 12, 210, 112], 200, 320, fill=(90, 170, 220))
    d.pieslice([126, 30, 196, 100], 20, 130, fill=(90, 170, 220))
    d.line([160, 12, 160, 112], fill=(220, 240, 255), width=2)
    d.line([110, 62, 210, 62], fill=(220, 240, 255), width=2)
    d.rounded_rectangle([272, 14, 292, 84], 9, fill=(240, 240, 240),
                        outline=(200, 60, 40), width=3)
    d.rectangle([278, 30, 286, 84], fill=(220, 60, 40))
    d.ellipse([268, 78, 296, 106], fill=(220, 60, 40),
              outline=(240, 240, 240), width=3)
    for ty in (26, 40, 54, 68):
        d.line([292, ty, 302, ty], fill=(240, 240, 240), width=3)
    return img


def art_hormuz():
    img, d = art_canvas((30, 110, 130))
    d.polygon([(0, 0), (120, 0), (70, 112), (0, 112)], fill=(196, 170, 120))
    d.polygon([(384, 0), (270, 0), (320, 112), (384, 112)],
              fill=(196, 170, 120))
    d.polygon([(140, 78), (250, 78), (236, 94), (154, 94)],
              fill=(40, 40, 48))
    d.rectangle([210, 62, 236, 78], fill=(200, 80, 60))
    d.rectangle([160, 66, 205, 78], fill=(90, 90, 100))
    for mx, my in [(120, 40), (262, 34), (196, 22)]:
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 36))
        for ang in (0, 60, 120, 180, 240, 300):
            import math
            ex = mx + 12 * math.cos(math.radians(ang))
            ey = my + 12 * math.sin(math.radians(ang))
            d.line([mx, my, ex, ey], fill=(30, 30, 36), width=3)
    return img


def art_markets():
    img, d = art_canvas((16, 74, 74))
    candles = [(40, 70, 92, True), (86, 58, 84, True), (132, 66, 80, False),
               (178, 44, 70, True), (224, 34, 58, True), (270, 42, 54, False),
               (316, 22, 46, True)]
    for x, top, bot, up in candles:
        col = (64, 200, 130) if up else (220, 90, 80)
        d.line([x + 9, top - 8, x + 9, bot + 8], fill=col, width=3)
        d.rectangle([x, top, x + 18, bot], fill=col)
    d.line([30, 96, 110, 76, 190, 58, 270, 40, 350, 20],
           fill=(255, 220, 90), width=4)
    d.polygon([(350, 20), (330, 18), (348, 34)], fill=(255, 220, 90))
    return img


def art_huang():
    img, d = art_canvas((12, 34, 20))
    d.rounded_rectangle([150, 16, 234, 96], 10, fill=(118, 185, 0),
                        outline=(220, 240, 200), width=3)
    d.rounded_rectangle([168, 34, 216, 78], 6, fill=(12, 34, 20))
    for i in range(5):
        d.line([150, 28 + i * 13, 168, 28 + i * 13],
               fill=(220, 240, 200), width=3)
        d.line([216, 28 + i * 13, 234, 28 + i * 13],
               fill=(220, 240, 200), width=3)
    for cx, cy in [(60, 30), (84, 66), (300, 34), (326, 72), (52, 88)]:
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(118, 185, 0))
        d.line([cx, cy, 170 if cx < 192 else 214, 56],
               fill=(80, 140, 60), width=2)
    d.rectangle([262, 88, 276, 104], fill=(220, 90, 80))
    d.rectangle([288, 88, 302, 104], fill=(220, 90, 80))
    return img


def art_heatwave():
    img, d = art_canvas((230, 140, 60))
    d.ellipse([150, 8, 234, 92], fill=(255, 220, 90),
              outline=(255, 240, 180), width=3)
    for ang in range(0, 360, 30):
        import math
        x1 = 192 + 50 * math.cos(math.radians(ang))
        y1 = 50 + 50 * math.sin(math.radians(ang))
        x2 = 192 + 66 * math.cos(math.radians(ang))
        y2 = 50 + 66 * math.sin(math.radians(ang))
        d.line([x1, y1, x2, y2], fill=(255, 220, 90), width=4)
    d.rectangle([0, 92, 384, 112], fill=(170, 110, 70))
    for cx in (30, 90, 160, 240, 310, 350):
        d.line([cx, 96, cx + 14, 106], fill=(120, 76, 44), width=3)
        d.line([cx + 14, 106, cx + 8, 112], fill=(120, 76, 44), width=3)
    d.rounded_rectangle([36, 14, 52, 66], 8, fill=(240, 240, 240),
                        outline=(200, 60, 40), width=3)
    d.rectangle([41, 24, 47, 66], fill=(220, 60, 40))
    d.ellipse([32, 60, 56, 84], fill=(220, 60, 40),
              outline=(240, 240, 240), width=3)
    return img


def art_football():
    img, d = art_canvas((24, 90, 44))
    d.rectangle([0, 84, 384, 112], fill=(34, 120, 58))
    for gx in range(0, 385, 48):
        d.line([gx, 84, gx, 112], fill=(255, 255, 255), width=2)
    d.rectangle([140, 18, 244, 62], outline=(255, 255, 255), width=4)
    d.line([140, 32, 244, 32], fill=(200, 220, 200), width=2)
    d.line([166, 18, 166, 62], fill=(200, 220, 200), width=2)
    d.line([192, 18, 192, 62], fill=(200, 220, 200), width=2)
    d.line([218, 18, 218, 62], fill=(200, 220, 200), width=2)
    d.ellipse([168, 56, 216, 104], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.polygon([(192, 68), (204, 78), (200, 92), (184, 92), (180, 78)],
              fill=(30, 30, 30))
    d.line([192, 68, 192, 58], fill=(30, 30, 30), width=2)
    d.line([180, 78, 170, 76], fill=(30, 30, 30), width=2)
    d.line([204, 78, 214, 76], fill=(30, 30, 30), width=2)
    return img


ART = {"buffett": art_buffett, "migrants": art_migrants, "india": art_india,
       "clipper": art_clipper, "climate": art_climate, "hormuz": art_hormuz,
       "markets": art_markets, "huang": art_huang, "heatwave": art_heatwave,
       "football": art_football}


# ---------------------------------------------------------------- leads
def lead_image(path, slot_w, slot_h):
    im = Image.open(path).convert("RGB")
    target = slot_w / slot_h
    w, h = im.size
    if w / h > target:  # too wide -> crop sides
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:  # too tall -> crop top/bottom
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((slot_w, slot_h), Image.LANCZOS)


def badge_chip(draw, x, y, text, f):
    tw = draw.textlength(text, font=f)
    w = int(tw) + 12
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], 3, fill=BADGE[text])
    draw.text((x + 6, y + 2), text, font=f, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- main
def main():
    with open(os.path.join(HERE, "stories.json")) as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 78], fill=NAVY)
    title_f = font(SERIF_B, 40)
    d.text((16, 16), data["edition"].upper(), font=title_f,
           fill=(255, 255, 255))
    meta_f = font(SANS_B, 13)
    date_f = font(SANS_B, 15)
    d.text((W - 16 - text_w(d, data["date"], date_f), 14), data["date"],
           font=date_f, fill=(255, 255, 255))
    d.text((W - 16 - text_w(d, data["meta"], meta_f), 38), data["meta"],
           font=meta_f, fill=GOLD_LT)
    d.rectangle([0, 78, W, 81], fill=GOLD)

    # ---- stat strip
    stats = data["stats"]
    cell_w = (W - 32) / 6
    big_f = font(SANS_B, 18)
    lab_f = font(SANS, 9)
    for i, st in enumerate(stats):
        x = 16 + i * cell_w
        if i:
            d.line([x - 4, 86, x - 4, 110], fill=LINE, width=1)
        lines, _ = wrap(d, st["label"], lab_f, cell_w - 12, 2)
        d.text((x, 84), st["big"], font=big_f, fill=NAVY)
        draw_lines(d, lines, x, 104, lab_f, GREY, 10)
    d.line([0, 126, W, 126], fill=LINE, width=1)

    # ---- leads
    lead_y, lead_img_h = 130, 146
    lead_w = 322
    lead_xs = [16, 351, 686]
    badge_f = font(SANS_B, 9)
    h_f = font(SANS_B, 16)
    deck_f = font(SANS, 11)
    tag_f = font(SANS_B, 9)
    for lead, lx in zip(data["leads"], lead_xs):
        li = lead_image(os.path.join(HERE, lead["img"]), lead_w, lead_img_h)
        img.paste(li, (lx, lead_y))
        d.rectangle([lx, lead_y, lx + lead_w, lead_y + lead_img_h],
                    outline=LINE, width=1)
        badge_chip(d, lx + 6, lead_y + 6, lead["badge"], badge_f)
        num_f = font(SANS_B, 11)
        d.ellipse([lx + lead_w - 28, lead_y + 6, lx + lead_w - 6,
                   lead_y + 28], fill=GOLD)
        num = str(lead["id"])
        d.text((lx + lead_w - 17 - text_w(d, num, num_f) / 2, lead_y + 9),
               num, font=num_f, fill=(255, 255, 255))
        y = lead_y + lead_img_h + 8
        lines, _ = wrap(d, lead["headline"], h_f, lead_w, 2)
        y = draw_lines(d, lines, lx, y, h_f, INK, 19)
        y += 2
        lines, _ = wrap(d, lead["deck"], deck_f, lead_w, 2)
        y = draw_lines(d, lines, lx, y, deck_f, (60, 58, 52), 14)
        tag = f"{lead['place'].upper()} · {lead['region']} · {lead['field']}"
        d.text((lx, 352), tag, font=tag_f, fill=GOLD)
    d.line([0, 368, W, 368], fill=LINE, width=1)

    # ---- region / field chips
    chip_f = font(SANS, 10)
    reg = "REGIONS — " + " · ".join(f"{n} {c}"
                                    for n, c in data["region_counts"])
    fld = "FIELDS — " + " · ".join(f"{n} {c}"
                                   for n, c in data["field_counts"])
    d.text((16, 372), reg, font=chip_f, fill=NAVY)
    d.text((16, 386), fld, font=chip_f, fill=NAVY)
    d.line([0, 402, W, 402], fill=LINE, width=1)

    # ---- illustrated cards (5 x 2)
    card_w = 192
    card_xs = [16 + i * 200 for i in range(5)]
    card_ys = [410, 522]
    ch_f = font(SANS_B, 11)
    cd_f = font(SANS, 9)
    for i, card in enumerate(data["cards"]):
        cx = card_xs[i % 5]
        cy = card_ys[i // 5]
        art = ART[card["art"]]().resize((card_w, 56), Image.LANCZOS)
        img.paste(art, (cx, cy))
        d.rectangle([cx, cy, cx + card_w, cy + 56], outline=LINE, width=1)
        badge_chip(d, cx + 4, cy + 4, card["badge"], badge_f)
        d.ellipse([cx + card_w - 24, cy + 4, cx + card_w - 4, cy + 24],
                  fill=NAVY)
        num = str(card["id"])
        nf = font(SANS_B, 10)
        d.text((cx + card_w - 14 - text_w(d, num, nf) / 2, cy + 7),
               num, font=nf, fill=(255, 255, 255))
        y = cy + 62
        lines, _ = wrap(d, card["headline"], ch_f, card_w, 2)
        y = draw_lines(d, lines, cx, y, ch_f, INK, 13)
        lines, _ = wrap(d, card["deck"], cd_f, card_w, 1)
        draw_lines(d, lines, cx, y, cd_f, (60, 58, 52), 11)
    d.line([0, 636, W, 636], fill=LINE, width=1)

    # ---- map panel
    map_x, map_y, map_w, map_h = 16, 670, 330, 185
    mt_f = font(SANS_B, 12)
    ms_f = font(SANS, 9)
    d.text((map_x, 642), "WHERE IT HAPPENED", font=mt_f, fill=NAVY)
    d.text((map_x, 656), "13 illustrated stories — gold rings are the 3 leads",
           font=ms_f, fill=GREY)
    ss = 3
    mimg = Image.new("RGB", (map_w * ss, map_h * ss), OCEAN)
    md = ImageDraw.Draw(mimg)

    def mxy(lon, lat):
        return lonlat_to_xy(lon, lat, 0, 0, map_w * ss, map_h * ss)

    for poly in CONTINENTS:
        pts = [mxy(lon, lat) for lon, lat in poly]
        md.polygon(pts, fill=LAND, outline=LAND_EDGE)
    mpts = [mxy(lon, lat) for lon, lat in MED]
    md.polygon(mpts, fill=OCEAN)
    # graticule
    for lon in range(-150, 181, 30):
        x, _ = mxy(lon, 84)
        md.line([x, 0, x, map_h * ss], fill=(200, 214, 226), width=1)
    for lat in (-40, 0, 40):
        _, y = mxy(0, lat)
        md.line([0, y, map_w * ss, y], fill=(200, 214, 226), width=1)
    # pins on the supersampled map
    illustrated = list(data["leads"]) + list(data["cards"])
    pin_xy = {}
    for it in illustrated:
        px, py = mxy(it["lon"], it["lat"])
        pin_xy[it["id"]] = (px / ss, py / ss)
        lead = it["id"] <= 3
        r = 15 if lead else 11
        if lead:
            md.ellipse([px - r, py - r, px + r, py + r], fill=GOLD,
                       outline=(255, 255, 255), width=3)
            md.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY)
        else:
            md.ellipse([px - r, py - r, px + r, py + r], fill=NAVY,
                       outline=(255, 255, 255), width=3)
    mimg = mimg.resize((map_w, map_h), Image.LANCZOS)
    img.paste(mimg, (map_x, map_y))
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                outline=LINE, width=1)
    # numbered label chips with leader lines (hand-tuned de-collision)
    offsets = {1: (8, -8), 2: (8, -10), 3: (8, 6), 4: (-8, -8),
               5: (-8, 6), 6: (8, 4), 7: (-8, 8), 8: (-8, 6),
               9: (4, 10), 10: (8, -8), 11: (8, 8), 12: (-8, -8),
               13: (-8, -10)}
    lf = font(SANS_B, 9)
    for it in illustrated:
        pid = it["id"]
        px, py = pin_xy[pid]
        ax, ay = map_x + px, map_y + py
        dx, dy = offsets[pid]
        label = str(pid)
        tw = d.textlength(label, font=lf)
        cw, chh = int(tw) + 8, 13
        lx = ax + dx - (cw if dx < 0 else 0)
        ly = ay + dy - (chh if dy < 0 else 0)
        ex = lx + (cw if dx < 0 else 0)
        ey = ly + (chh if dy < 0 else 0)
        d.line([ax, ay, ex, ey], fill=GREY, width=1)
        d.rounded_rectangle([lx, ly, lx + cw, ly + chh], 3, fill=NAVY)
        d.text((lx + 4, ly + 1), label, font=lf, fill=(255, 255, 255))
    d.text((map_x, 860),
           "Gold rings mark the 3 lead stories; numbers match the story list.",
           font=ms_f, fill=GREY)

    # ---- briefs (3 cols x 11 rows)
    bx0 = 358
    bh_f = font(SANS_B, 12)
    d.text((bx0, 642), "THE DAY IN BRIEF — 32 STORIES", font=bh_f, fill=NAVY)
    d.line([bx0, 658, 1008, 658], fill=LINE, width=1)
    col_w, row_h = 212, 20
    col_xs = [bx0, bx0 + 219, bx0 + 438]
    bh2_f = font(SANS_B, 10)
    bd_f = font(SANS, 9)
    for i, b in enumerate(data["briefs"]):
        col, row = divmod(i, 11)
        x = col_xs[col]
        y = 664 + row * row_h
        num = f"{b['id']}"
        nw = d.textlength(num + "  ", font=bh2_f)
        d.text((x, y), num, font=bh2_f, fill=BADGE[b["badge"]])
        lines, _ = wrap(d, b["headline"], bh2_f, col_w - nw, 1)
        draw_lines(d, lines, x + nw, y, bh2_f, INK, 12)
        lines, _ = wrap(d, b["deck"], bd_f, col_w, 1)
        draw_lines(d, lines, x, y + 10, bd_f, (60, 58, 52), 11)
    d.line([346, 642, 346, 884], fill=LINE, width=1)

    # ---- timeline (minutes counted from 23:00 UTC on 2 Dec)
    d.line([0, 884, W, 884], fill=LINE, width=1)
    d.text((16, 887), "THE DAY IN UTC — ALL TIMES UTC",
           font=font(SANS_B, 10), fill=NAVY)
    line_y = 928
    x0, x1, span = 40, 984, 1300
    d.line([x0, line_y, x1, line_y], fill=NAVY, width=2)
    tt_f = font(SANS_B, 9)
    tl_f = font(SANS, 8)
    anchor_shift = {5: -20}
    for idx, ev in enumerate(data["timeline"]):
        cx = x0 + ev["min"] / span * (x1 - x0)
        d.ellipse([cx - 4, line_y - 4, cx + 4, line_y + 4], fill=GOLD,
                  outline=NAVY, width=1)
        above = idx % 2 == 0
        tag = f"{ev['t']} UTC" + (" (2 DEC)" if ev["day"] == "2 DEC" else "")
        tx = cx + anchor_shift.get(idx, -54)
        tx = min(max(tx, 16), W - 140)
        if idx == 7:
            tx = 938
        if above:
            d.line([cx, line_y - 5, cx, 920], fill=GREY, width=1)
            d.text((tx, 898), tag, font=tt_f, fill=NAVY)
            lines, _ = wrap(d, ev["label"], tl_f, 130, 1)
            draw_lines(d, lines, tx, 909, tl_f, INK, 10)
        else:
            d.line([cx, line_y + 5, cx, 934], fill=GREY, width=1)
            d.text((tx, 936), tag, font=tt_f, fill=NAVY)
            lines, _ = wrap(d, ev["label"], tl_f, 130, 1)
            draw_lines(d, lines, tx, 947, tl_f, INK, 10)

    # ---- footer
    d.rectangle([0, 963, W, 966], fill=GOLD)
    leg_f = font(SANS, 9)
    y = 968
    lines, _ = wrap(d, "LEGEND — " + data["legend"], leg_f, W - 32, 2)
    y = draw_lines(d, lines, 16, y, leg_f, INK, 11)
    lines, _ = wrap(d, data["datecheck"], leg_f, W - 32, 2)
    y = draw_lines(d, lines, 16, y + 1, leg_f, INK, 11)
    lines, _ = wrap(d, data["sources"], leg_f, W - 32, 2)
    y = draw_lines(d, lines, 16, y + 1, leg_f, (60, 58, 52), 11)
    check_y(y, "footer")
    d.text((W - 16 - text_w(d, "V1 · PHOTO LEADS", font(SANS_B, 8)), 1012),
           "V1 · PHOTO LEADS", font=font(SANS_B, 8), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print(f"TRIMS {TRIMS} OVERFLOWS {OVERFLOWS}")
    print(f"WROTE {out} {os.path.getsize(out)} bytes")
    return 0 if (TRIMS == 0 and OVERFLOWS == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
