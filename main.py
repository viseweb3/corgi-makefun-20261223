"""Corgi astronaut slurping ramen in zero gravity.

One original picture drawn with Pillow: a cheerful corgi in a tiny
spacesuit floats tilted beside a round station window over Earth,
hauling a wavy noodle out of a drifting instant-ramen cup with
chopsticks while broth droplets and peas float around it.
No text anywhere in the picture.
"""

from PIL import Image, ImageDraw
import math
import os
import random

S = 2  # supersample factor; final picture is 1024x1024


class Pen:
    """Draw in 1024-space onto a canvas twice that size."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")

    def box(self, b):
        return [v * S for v in b]

    def pts(self, p):
        return [(x * S, y * S) for x, y in p]

    def ellipse(self, b, **kw):
        self.d.ellipse(self.box(b), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], **kw)

    def rect(self, b, **kw):
        self.d.rectangle(self.box(b), **kw)

    def rrect(self, b, rad, **kw):
        self.d.rounded_rectangle(self.box(b), radius=rad * S, **kw)

    def poly(self, p, **kw):
        self.d.polygon(self.pts(p), **kw)

    def line(self, p, fill, width=6):
        self.d.line(self.pts(p), fill=fill, width=int(width * S),
                    joint="curve")

    def arc(self, b, a0, a1, fill, width=6):
        self.d.arc(self.box(b), a0, a1, fill=fill, width=int(width * S))

    def curve(self, points, fill, width=6):
        """Smooth Catmull-Rom curve through the given points."""
        p = [points[0]] + list(points) + [points[-1]]
        out = []
        for i in range(len(p) - 3):
            for j in range(24):
                t = j / 24
                x = 0.5 * ((2 * p[i + 1][0])
                           + (-p[i][0] + p[i + 2][0]) * t
                           + (2 * p[i][0] - 5 * p[i + 1][0]
                              + 4 * p[i + 2][0] - p[i + 3][0]) * t * t
                           + (-p[i][0] + 3 * p[i + 1][0]
                              - 3 * p[i + 2][0] + p[i + 3][0]) * t ** 3)
                y = 0.5 * ((2 * p[i + 1][1])
                           + (-p[i][1] + p[i + 2][1]) * t
                           + (2 * p[i][1] - 5 * p[i + 1][1]
                              + 4 * p[i + 2][1] - p[i + 3][1]) * t * t
                           + (-p[i][1] + 3 * p[i + 1][1]
                              - 3 * p[i + 2][1] + p[i + 3][1]) * t ** 3)
                out.append((x, y))
        out.append(points[-1])
        # stamp discs along the path: thick PIL lines spike at joints
        for (x, y) in out:
            self.circle(x, y, width / 2, fill=fill)

    def wave(self, x0, y0, x1, y1, amp, waves, fill, width):
        """A wiggly noodle strand from (x0, y0) to (x1, y1)."""
        pts = []
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        for i in range(61):
            t = i / 60
            off = math.sin(t * waves * 2 * math.pi) * amp * math.sin(
                t * math.pi)
            pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
        self.line(pts, fill, width)


def save(img):
    os.makedirs("/output", exist_ok=True)
    img.resize((1024, 1024), Image.LANCZOS).convert("RGB").save(
        "/output/entry.png", optimize=True)


INK = (52, 44, 66)
img = Image.new("RGB", (2048, 2048), (38, 44, 78))
d = Pen(img)
rng = random.Random(23)

# --- station wall: deep blue-grey panels, soft vertical light falloff ---
for i in range(64):
    shade = 1 - i / 90
    d.rect([0, i * 16, 1024, i * 16 + 17],
           fill=(int(58 * shade + 14), int(66 * shade + 16),
                 int(104 * shade + 22)))
# panel seams and rivets
for x in (128, 896):
    d.line([(x, 0), (x, 1024)], (30, 36, 64), 5)
for y in (150, 880):
    d.line([(0, y), (1024, y)], (30, 36, 64), 5)
for x in (128, 896):
    for y in range(60, 1000, 120):
        d.circle(x, y, 6, fill=(96, 108, 150))
# a warm cabin lamp glow top-left
for r in range(300, 0, -30):
    d.circle(90, 70, r, fill=(255, 214, 150, 7))
d.circle(90, 70, 26, fill=(255, 226, 170), outline=INK, width=5 * S)
d.arc([64, 44, 116, 96], 200, 340, (255, 250, 230), 6)

# --- big round window, right side, Earth filling most of it ---
WX, WY, WR = 688, 372, 302
d.circle(WX, WY, WR + 34, fill=(148, 158, 182), outline=INK, width=7 * S)
d.circle(WX, WY, WR + 14, fill=(104, 116, 146), outline=INK, width=5 * S)
for k in range(12):  # bolts around the rim
    a = k * math.pi / 6
    d.circle(WX + (WR + 24) * math.cos(a), WY + (WR + 24) * math.sin(a),
             9, fill=(70, 80, 108), outline=INK, width=3 * S)
# space inside the glass, drawn on its own layer and clipped to the
# round window so Earth never spills onto the cabin wall
sky = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
sd = Pen(sky)
sd.circle(WX, WY, WR, fill=(10, 14, 38, 255))
for _ in range(90):
    a, rr = rng.uniform(0, 6.283), WR * math.sqrt(rng.uniform(0, 1))
    sx, sy = WX + rr * math.cos(a), WY + rr * math.sin(a)
    sd.circle(sx, sy, rng.uniform(1.2, 3.4), fill=(235, 240, 255, 255))
# Earth: a huge blue limb rising through the lower window
EX, EY, ER = WX - 30, WY + 430, 470
sd.circle(EX, EY, ER, fill=(52, 128, 214, 255))
sd.circle(EX, EY, ER, outline=(150, 210, 255, 255), width=10 * S)
# continents: soft green blobs on the visible limb
for (cx, cy, rx, ry) in [(520, 560, 120, 52), (700, 610, 150, 60),
                         (860, 540, 90, 44), (620, 520, 70, 30),
                         (790, 660, 110, 46)]:
    sd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
               fill=(84, 186, 110, 255))
    sd.ellipse([cx - rx * 0.6, cy - ry * 0.7, cx + rx * 0.5, cy + ry * 0.4],
               fill=(116, 206, 128, 255))
# swirling cloud bands
for (cx, cy, rx) in [(560, 600, 130), (740, 560, 160), (880, 620, 100),
                     (650, 680, 180), (500, 520, 80)]:
    sd.ellipse([cx - rx, cy - 20, cx + rx, cy + 20],
               fill=(255, 255, 255, 205))
    sd.ellipse([cx - rx * 0.6, cy - 34, cx + rx * 0.55, cy + 6],
               fill=(255, 255, 255, 170))
# atmosphere glow along the limb + a crescent moon in the black
sd.arc([EX - ER - 16, EY - ER - 16, EX + ER + 16, EY + ER + 16],
       195, 345, (140, 205, 255, 160), 16)
sd.circle(880, 170, 34, fill=(238, 238, 228, 255))
sd.circle(894, 158, 30, fill=(10, 14, 38, 255))
mask = Image.new("L", (2048, 2048), 0)
ImageDraw.Draw(mask).ellipse(
    [(WX - WR) * S, (WY - WR) * S, (WX + WR) * S, (WY + WR) * S], fill=255)
img.paste(sky, (0, 0), mask)
d = Pen(img)
# glass sheen over the pasted sky, kept inside the porthole by hand
d.poly([(545, 128), (612, 112), (468, 470), (420, 442)],
       fill=(255, 255, 255, 30))
d.poly([(662, 104), (696, 98), (560, 452), (532, 440)],
       fill=(255, 255, 255, 22))
# re-draw the rim over the sheen so the window reads as a porthole
d.circle(WX, WY, WR + 14, outline=INK, width=5 * S)
d.arc([WX - WR, WY - WR, WX + WR, WY + WR], 120, 250,
      (210, 222, 244), 7)

# --- floor-less cabin details: floating sticky note + velcro strap ---
d.rrect([66, 700, 176, 812], 10, fill=(255, 222, 120), outline=INK,
        width=5 * S)
for i, w in enumerate((78, 62, 84)):
    d.line([(88, 736 + i * 26), (88 + w, 736 + i * 26)], (150, 120, 60), 7)
d.circle(121, 700, 12, fill=(230, 90, 90), outline=INK, width=4 * S)

# ================= the corgi, floating tilted =================
# body axis tilts up toward the window; head upper-left of the cup
SUIT = (244, 246, 250)
SUIT_SH = (198, 206, 222)
TRIM = (244, 124, 52)
FUR = (232, 152, 74)
FUR_D = (198, 112, 48)
CREAM = (255, 240, 218)

# backpack life-support box behind the suit, with a blinking light
d.rrect([150, 430, 300, 640], 34, fill=(170, 182, 204), outline=INK,
        width=7 * S)
d.rrect([172, 456, 278, 540], 16, fill=(196, 208, 228), outline=INK,
        width=4 * S)
d.circle(200, 580, 13, fill=(90, 220, 140), outline=INK, width=4 * S)
d.circle(242, 580, 13, fill=(255, 196, 80), outline=INK, width=4 * S)
# corrugated hose from backpack curling to the chest
for i in range(9):
    t = i / 8
    hx = 290 + 90 * t
    hy = 470 + 130 * math.sin(t * 2.4)
    d.circle(hx, hy, 21, fill=(150, 162, 190), outline=INK, width=4 * S)

# stubby hind legs paddling in the air (behind body), suit boots
d.curve([(300, 700), (238, 770), (196, 838)], INK, 76)
d.curve([(300, 700), (238, 770), (196, 838)], SUIT, 62)
d.ellipse([140, 806, 252, 884], fill=TRIM, outline=INK, width=6 * S)
d.line([(160, 852), (238, 852)], (255, 220, 200), 10)
d.curve([(420, 740), (392, 824), (420, 892)], INK, 76)
d.curve([(420, 740), (392, 824), (420, 892)], SUIT, 62)
d.ellipse([364, 856, 478, 934], fill=TRIM, outline=INK, width=6 * S)
d.line([(384, 902), (462, 902)], (255, 220, 200), 10)
# motion arcs around the paddling boots
d.arc([110, 780, 280, 920], 90, 210, (180, 196, 232), 7)
d.arc([340, 830, 510, 970], 20, 130, (180, 196, 232), 7)

# round suit body, belly patch, chest control panel
d.ellipse([238, 452, 560, 790], fill=SUIT, outline=INK, width=8 * S)
d.ellipse([300, 560, 520, 772], fill=(255, 250, 240), outline=SUIT_SH,
          width=5 * S)
d.rrect([332, 596, 468, 688], 18, fill=(64, 76, 110), outline=INK,
        width=6 * S)
for i, c in enumerate([(240, 90, 90), (90, 220, 140), (255, 200, 80)]):
    d.circle(364 + i * 40, 626, 13, fill=c, outline=INK, width=3 * S)
d.rrect([350, 650, 450, 674], 8, fill=(150, 220, 255))
d.curve([(358, 662), (386, 654), (412, 668), (442, 658)], (30, 90, 140), 5)
# orange suit stripes + a little mission patch (planet, no text)
d.arc([238, 452, 560, 790], 300, 30, TRIM, 16)
d.circle(508, 640, 30, fill=(52, 128, 214), outline=INK, width=4 * S)
d.ellipse([466, 628, 550, 652], outline=(255, 214, 120), width=6 * S)
# fluffy tail nub poking out of the suit's rear hatch, low on the left
d.circle(234, 652, 34, fill=CREAM, outline=INK, width=6 * S)
d.arc([208, 626, 260, 678], 190, 320, FUR, 11)

# left front leg reaching down-left, paw open, balancing in zero-g
d.curve([(300, 560), (216, 620), (168, 700)], INK, 72)
d.curve([(300, 560), (216, 620), (168, 700)], SUIT, 58)
d.circle(162, 712, 40, fill=SUIT, outline=INK, width=6 * S)
for a in (-0.7, -0.2, 0.35):
    d.line([(162, 712), (162 + 34 * math.sin(a), 712 + 34 * math.cos(a))],
           SUIT_SH, 9)

# --- head inside a glass helmet bubble ---
HX, HY = 402, 356
# ears first: big rounded corgi ears, wide at the base, pink inners
for (tip, base) in [((296, 176), (356, 302)), ((500, 184), (444, 302))]:
    lean = -14 if tip[0] < HX else 14
    d.poly([(base[0] - 58, base[1]), (tip[0] - 26, tip[1] + 46),
            (tip[0] + lean, tip[1]), (tip[0] + 34, tip[1] + 52),
            (base[0] + 52, base[1] - 8)], fill=FUR, outline=INK,
           width=7 * S)
    d.poly([(base[0] - 32, base[1] - 10), (tip[0] - 10, tip[1] + 62),
            (tip[0] + lean, tip[1] + 34), (tip[0] + 18, tip[1] + 66),
            (base[0] + 28, base[1] - 14)], fill=(248, 170, 170))
# face: orange with a cream muzzle blaze
d.ellipse([HX - 128, HY - 118, HX + 128, HY + 118], fill=FUR,
          outline=INK, width=8 * S)
d.ellipse([HX - 128, HY - 118, HX + 128, HY + 118], outline=FUR_D,
          width=3 * S)
d.poly([(HX - 26, HY - 112), (HX + 28, HY - 112), (HX + 58, HY + 20),
        (HX + 82, HY + 78), (HX + 34, HY + 116), (HX - 48, HY + 112),
        (HX - 86, HY + 70), (HX - 60, HY + 14)], fill=CREAM)
# soft round cheek ruffs, dog-like rather than spiky
for sx in (-1, 1):
    d.ellipse([HX + sx * 116 - 26, HY + 34, HX + sx * 116 + 26, HY + 108],
              fill=FUR)
    d.arc([HX + sx * 116 - 26, HY + 34, HX + sx * 116 + 26, HY + 108],
          300 if sx < 0 else 120, 60 if sx < 0 else 240, INK, 6)
# blush, happy squeezed-shut eyes, raised brows
d.ellipse([HX - 112, HY + 30, HX - 58, HY + 62], fill=(250, 160, 140, 190))
d.ellipse([HX + 62, HY + 30, HX + 116, HY + 62], fill=(250, 160, 140, 190))
d.arc([HX - 92, HY - 52, HX - 34, HY - 2], 195, 345, INK, 11)
d.arc([HX + 38, HY - 52, HX + 96, HY - 2], 195, 345, INK, 11)
d.arc([HX - 88, HY - 86, HX - 40, HY - 52], 210, 330, FUR_D, 8)
d.arc([HX + 44, HY - 86, HX + 92, HY - 52], 210, 330, FUR_D, 8)
# nose + open slurping mouth with tongue, noodle heading in
d.ellipse([HX - 26, HY + 34, HX + 28, HY + 70], fill=(70, 44, 48),
          outline=INK, width=5 * S)
d.ellipse([HX - 14, HY + 40, HX + 6, HY + 54], fill=(150, 110, 116))
d.ellipse([HX - 40, HY + 74, HX + 44, HY + 128], fill=(122, 52, 58),
          outline=INK, width=6 * S)
d.ellipse([HX - 26, HY + 98, HX + 30, HY + 130], fill=(248, 130, 150))
d.line([(HX + 2, HY + 104), (HX + 2, HY + 124)], (214, 92, 116), 5)
# helmet glass over the whole head, collar ring at the neck
d.circle(HX, HY - 6, 196, fill=(190, 225, 255, 52), outline=(200, 230, 255),
         width=7 * S)
d.arc([HX - 196, HY - 202, HX + 196, HY + 190], 140, 265,
      (255, 255, 255, 220), 13)
d.arc([HX - 168, HY - 174, HX + 168, HY + 162], 150, 225,
      (255, 255, 255, 140), 8)
d.rrect([HX - 118, HY + 158, HX + 118, HY + 206], 22, fill=TRIM,
        outline=INK, width=6 * S)
for i in range(5):
    d.circle(HX - 80 + i * 40, HY + 182, 8, fill=(255, 230, 200),
             outline=INK, width=3 * S)

# --- right arm up, gloved paw gripping chopsticks ---
d.curve([(512, 540), (612, 520), (668, 448)], INK, 74)
d.curve([(512, 540), (612, 520), (668, 448)], SUIT, 60)
d.circle(676, 440, 42, fill=SUIT, outline=INK, width=6 * S)
# chopsticks from the paw down to the cup, tips pinching noodles
d.line([(700, 408), (612, 606)], (146, 96, 58), 13)
d.line([(736, 432), (646, 612)], (120, 76, 44), 13)
d.line([(700, 408), (612, 606)], (196, 142, 92), 5)
for a in (-0.5, 0.0, 0.5):  # glove fingers wrapped over the sticks
    d.arc([640 + a * 30, 404, 716 + a * 30, 478], 300, 90, SUIT_SH, 10)

# --- drifting instant-ramen cup, tilted, lid peeled back ---
CX, CY = 628, 700
d.poly([(CX - 118, CY - 66), (CX + 118, CY - 96), (CX + 86, CY + 118),
        (CX - 84, CY + 128)], fill=(248, 248, 244), outline=INK, width=7 * S)
# red band + wave pattern on the cup (shapes only, no letters)
d.poly([(CX - 104, CY + 6), (CX + 106, CY - 24), (CX + 96, CY + 44),
        (CX - 96, CY + 70)], fill=(224, 64, 60))
for i in range(5):
    wx = CX - 80 + i * 42
    d.arc([wx - 18, CY + 18 - i * 6, wx + 18, CY + 52 - i * 6], 180, 360,
          (255, 226, 200), 7)
d.circle(CX, CY + 92, 24, fill=(255, 196, 80), outline=INK, width=4 * S)
d.arc([CX - 16, CY + 80, CX + 16, CY + 104], 20, 160, (200, 120, 40), 6)
# broth surface with noodle swirls, egg half, narutomaki, greens
d.ellipse([CX - 122, CY - 96, CX + 122, CY - 34], fill=(250, 196, 96),
          outline=INK, width=7 * S)
for (ox, oy, r) in [(-58, -70, 34), (6, -60, 40), (62, -76, 30),
                    (-16, -82, 26)]:
    d.arc([CX + ox - r, CY + oy - r * 0.55, CX + ox + r, CY + oy + r * 0.55],
          0, 320, (240, 164, 62), 9)
d.ellipse([CX + 44, CY - 92, CX + 104, CY - 52], fill=(255, 252, 244),
          outline=INK, width=4 * S)
d.circle(CX + 74, CY - 72, 15, fill=(255, 170, 40), outline=INK, width=3 * S)
d.circle(CX - 82, CY - 66, 19, fill=(255, 252, 248), outline=INK, width=4 * S)
d.arc([CX - 94, CY - 78, CX - 70, CY - 54], 0, 300, (244, 120, 150), 7)
for (ox, oy) in [(-34, -52), (30, -48), (-64, -84)]:
    d.ellipse([CX + ox - 13, CY + oy - 7, CX + ox + 13, CY + oy + 7],
              fill=(86, 186, 96), outline=INK, width=3 * S)
# peeled foil lid flapping up behind the cup's left rim
d.poly([(CX - 116, CY - 80), (CX - 168, CY - 178), (CX - 92, CY - 196),
        (CX - 34, CY - 100), (CX - 78, CY - 88)],
       fill=(206, 214, 228), outline=INK, width=5 * S)
d.line([(CX - 150, CY - 168), (CX - 66, CY - 104)], (160, 172, 196), 6)
d.line([(CX - 120, CY - 184), (CX - 52, CY - 112)], (236, 242, 250), 5)

# --- the great noodle haul: cup -> chopsticks -> mouth ---
d.wave(CX - 8, CY - 78, 630, 600, 26, 2.2, (240, 164, 62), 17)
d.wave(CX - 8, CY - 78, 630, 600, 26, 2.2, (252, 206, 110), 10)
d.wave(628, 606, HX + 66, HY + 128, 30, 2.6, (240, 164, 62), 17)
d.wave(628, 606, HX + 66, HY + 128, 30, 2.6, (252, 206, 110), 10)
d.wave(HX + 66, HY + 128, HX + 8, HY + 100, 12, 1.4, (252, 206, 110), 11)
# a stray noodle escaping sideways, because zero gravity
d.wave(CX + 90, CY - 70, 856, 560, 34, 3.0, (240, 164, 62), 13)
d.wave(CX + 90, CY - 70, 856, 560, 34, 3.0, (252, 206, 110), 8)
d.circle(862, 556, 12, fill=(252, 206, 110), outline=(240, 164, 62),
         width=4 * S)

# floating broth droplets, peas and carrot coins escaping the cup
for (x, y, r) in [(540, 560, 15), (742, 512, 12), (806, 640, 16),
                  (500, 470, 10), (700, 842, 13), (884, 742, 11),
                  (452, 640, 9)]:
    d.circle(x, y, r, fill=(250, 196, 96, 225), outline=(226, 150, 60),
             width=3 * S)
    d.circle(x - r * 0.35, y - r * 0.35, r * 0.3, fill=(255, 244, 214))
for (x, y) in [(586, 478), (828, 470), (770, 788), (486, 736)]:
    d.circle(x, y, 14, fill=(96, 200, 104), outline=INK, width=4 * S)
    d.circle(x - 4, y - 4, 4, fill=(200, 245, 200))
for (x, y) in [(660, 880), (896, 640), (540, 826)]:
    d.circle(x, y, 17, fill=(248, 138, 60), outline=INK, width=4 * S)
    d.circle(x, y, 7, fill=(255, 196, 130))
# little sparkle stars of pure joy around the helmet
for (x, y, r) in [(150, 300, 20), (640, 250, 16), (216, 150, 14),
                  (580, 150, 12)]:
    d.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
            (x + r * 0.28, y + r * 0.28), (x, y + r),
            (x - r * 0.28, y + r * 0.28), (x - r, y),
            (x - r * 0.28, y - r * 0.28)], fill=(255, 224, 130))

save(img)
