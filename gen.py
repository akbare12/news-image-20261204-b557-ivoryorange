#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news page (1024x1024)."""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
IVORY = (253, 246, 227); PAPER = (255, 252, 244); INK = (26, 21, 18)
BLACK = (13, 13, 16); WINE = (96, 18, 34); WINE_D = (58, 9, 21)
ORANGE = (233, 92, 4); ORANGE_L = (255, 140, 26); GOLD = (255, 183, 28)
TEAL = (0, 104, 112); BLUE = (28, 84, 150); SKY = (168, 214, 232)
RED = (196, 30, 42); GREEN = (36, 122, 62); SAND = (238, 220, 178)
GREY = (96, 96, 100); LGREY = (214, 208, 196); WHITE = (255, 255, 255)
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
COND = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"
CONDB = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
DEJA = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, int(size))

def wrap(d, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines

def text_block(d, xy, text, font, fill, width, leading, max_lines=9):
    x, y = xy
    for line in wrap(d, text, font, width)[:max_lines]:
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y

def fit_font(d, text, path, size, width):
    while size > 8 and d.textlength(text, font=F(path, size)) > width:
        size -= 0.5
    return F(path, size)

def badge(d, x, y, label, bg=ORANGE, fg=WHITE, size=12):
    f = F(SANSB, size); w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + size + 9], 4, fill=bg)
    d.text((x + 7, y + 4), label, font=f, fill=fg)
    return x + w

def num_dot(d, cx, cy, n, r=11, bg=ORANGE):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=WHITE, width=2)
    f = F(SANSB, 12 if n < 10 else 10.5)
    d.text((cx, cy), str(n), font=f, fill=WHITE, anchor="mm")

def sky(d, box, top, bottom):
    x0, y0, x1, y1 = box; steps = 24
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.rectangle([x0, y0 + (y1 - y0) * t, x1, y0 + (y1 - y0) * (t + 1 / steps) + 1], fill=c)

def flame(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s * .55, cy + s * .5), (cx + s * .2, cy + s * .85),
               (cx - s * .2, cy + s * .85), (cx - s * .55, cy + s * .5)], fill=ORANGE)
    d.polygon([(cx, cy - s * .35), (cx + s * .28, cy + s * .55), (cx - s * .28, cy + s * .55)], fill=GOLD)

def smoke(d, cx, cy, s, col=(70, 66, 70)):
    for dx, dy, r in [(-.5, .2, .45), (0, -.15, .6), (.55, .15, .42), (.15, -.55, .38)]:
        d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=col)

def factory(d, box, body=(88, 92, 104), roof=(52, 56, 68)):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.rectangle([x0 + w * .08, y0 + h * .48, x0 + w * .92, y1], fill=body)
    d.polygon([(x0 + w * .05, y0 + h * .5), (x0 + w * .38, y0 + h * .34),
               (x0 + w * .62, y0 + h * .5), (x0 + w * .95, y0 + h * .34), (x0 + w * .95, y0 + h * .5)], fill=roof)
    d.rectangle([x0 + w * .72, y0 + h * .08, x0 + w * .82, y0 + h * .5], fill=body)
    for i in range(4):
        wx = x0 + w * (.16 + i * .19)
        d.rectangle([wx, y0 + h * .62, wx + w * .1, y0 + h * .8], fill=GOLD)

def columns_bldg(d, box, body=(232, 222, 198), roof=RED):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.polygon([(x0 + w * .04, y0 + h * .3), (x0 + w * .5, y0 + h * .05), (x0 + w * .96, y0 + h * .3)], fill=roof)
    d.rectangle([x0 + w * .08, y0 + h * .3, x0 + w * .92, y0 + h * .4], fill=body)
    for i in range(5):
        cx = x0 + w * (.16 + i * .17)
        d.rectangle([cx - w * .035, y0 + h * .42, cx + w * .035, y0 + h * .86], fill=body)
    d.rectangle([x0 + w * .05, y0 + h * .86, x0 + w * .95, y1], fill=body)

def scene(d, kind, box):
    x0, y0, x1, y1 = [float(v) for v in box]; w, h = x1 - x0, y1 - y0
    def X(t): return x0 + w * t
    def Y(t): return y0 + h * t
    if kind == "papua":
        sky(d, box, (255, 196, 120), (250, 226, 190))
        d.polygon([(x0, Y(.78)), (X(.3), Y(.28)), (X(.58), Y(.78))], fill=(44, 104, 66))
        d.polygon([(X(.42), Y(.8)), (X(.72), Y(.36)), (x1, Y(.8))], fill=(30, 82, 54))
        d.rectangle([x0, Y(.78), x1, y1], fill=(74, 52, 38))
        for i, t in enumerate([.12, .34, .56, .78]):
            hx, hy = X(t), Y(.8)
            d.rectangle([hx, hy - h * .13, hx + w * .15, hy], fill=(240, 228, 200))
            d.polygon([(hx - 3, hy - h * .13), (hx + w * .075, hy - h * .26), (hx + w * .15 + 3, hy - h * .13)], fill=(122, 62, 30))
        smoke(d, X(.68), Y(.3), h * .3); flame(d, X(.68), Y(.58), h * .2)
        for i in range(14):
            cx = X(.06 + (i % 7) * .14); cy = Y(.9 + (i // 7) * .06)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK)
    elif kind == "hormuz":
        sky(d, box, (250, 205, 140), (255, 232, 196))
        d.rectangle([x0, Y(.55), x1, y1], fill=TEAL)
        for i in range(6):
            yy = Y(.66 + i * .06)
            d.arc([X(.05 + (i % 3) * .3), yy, X(.3 + (i % 3) * .3), yy + h * .09], 10, 170, fill=(140, 220, 220), width=2)
        for i, t in enumerate([.08, .4, .7]):
            tx, ty, tw = X(t), Y(.52 - (i % 2) * .07), w * .26
            d.polygon([(tx, ty), (tx + tw, ty), (tx + tw * .86, ty + h * .13), (tx + tw * .14, ty + h * .13)], fill=(40, 44, 58))
            d.rectangle([tx + tw * .18, ty - h * .1, tx + tw * .72, ty], fill=(196, 60, 44) if i != 1 else (60, 90, 140))
            flame(d, tx + tw * .45, ty - h * .17, h * .15); smoke(d, tx + tw * .5, ty - h * .34, h * .17)
        for t in [.3, .62, .9]:
            cx, cy, r = X(t), Y(.84), h * .07
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)
            for a in range(0, 360, 45):
                d.line([cx, cy, cx + r * 1.7 * math.cos(math.radians(a)), cy + r * 1.7 * math.sin(math.radians(a))], fill=INK, width=2)
    elif kind == "jobs":
        sky(d, box, (210, 228, 244), (244, 248, 252))
        for i, bh in enumerate([.62, .5, .38, .26]):
            bx = X(.1 + i * .2)
            d.rectangle([bx, Y(1 - bh), bx + w * .14, Y(.92)], fill=BLUE if i < 3 else RED)
        d.line([X(.06), Y(.92), X(.96), Y(.92)], fill=INK, width=3)
        d.line([X(.12), Y(.2), X(.78), Y(.62)], fill=RED, width=max(4, int(h * .05)))
        d.polygon([(X(.86), Y(.68)), (X(.68), Y(.66)), (X(.76), Y(.48))], fill=RED)
        d.text((X(.2), Y(.03)), "-6,000", font=F(SANSB, h * .22), fill=RED)
    elif kind == "sarov":
        sky(d, box, (196, 210, 226), (238, 240, 240))
        factory(d, [X(.06), Y(.3), X(.94), Y(.96)])
        flame(d, X(.34), Y(.34), h * .3); smoke(d, X(.4), Y(.16), h * .24)
        cx, cy, r = X(.84), Y(.2), h * .13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=INK, width=2)
        for a in [90, 210, 330]:
            d.pieslice([cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8], a - 28, a + 28, fill=INK)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK)
    elif kind == "plant":
        sky(d, box, (52, 64, 92), (120, 130, 160))
        factory(d, [X(.08), Y(.42), X(.92), Y(.98)], body=(150, 148, 140), roof=(70, 72, 84))
        flame(d, X(.55), Y(.5), h * .26); smoke(d, X(.6), Y(.28), h * .2, col=(52, 52, 58))
        cx, cy = X(.24), Y(.22)
        d.line([cx - w * .09, cy - h * .09, cx + w * .09, cy + h * .09], fill=WHITE, width=3)
        d.line([cx - w * .09, cy + h * .09, cx + w * .09, cy - h * .09], fill=WHITE, width=3)
        for dx, dy in [(-.09, -.09), (.09, -.09), (-.09, .09), (.09, .09)]:
            d.ellipse([cx + w * dx - 6, cy + h * dy - 3, cx + w * dx + 6, cy + h * dy + 3], outline=GOLD, width=2)
        d.rectangle([cx - 6, cy - 4, cx + 6, cy + 4], fill=GOLD)
    elif kind == "gaza":
        sky(d, box, (150, 178, 205), (214, 228, 238))
        d.rectangle([x0, Y(.68), x1, y1], fill=(52, 110, 168))
        for i, t in enumerate([.06, .36, .66]):
            tx, ty, tw = X(t), Y(.7), w * .3
            d.polygon([(tx, ty), (tx + tw / 2, ty - h * .42), (tx + tw, ty)], fill=(240, 238, 228) if i != 1 else (250, 214, 150))
            d.polygon([(tx + tw * .38, ty), (tx + tw / 2, ty - h * .24), (tx + tw * .62, ty)], fill=(70, 76, 88))
        for i in range(16):
            rx = X(.05 + (i % 8) * .13); ry = Y(.08 + (i // 8) * .18)
            d.line([rx, ry, rx - 4, ry + h * .12], fill=BLUE, width=2)
        for i in range(4):
            yy = Y(.78 + i * .06)
            d.arc([X(.04 + (i % 2) * .45), yy, X(.5 + (i % 2) * .45), yy + h * .1], 0, 180, fill=(190, 226, 250), width=3)
    elif kind == "transcript":
        sky(d, box, (238, 230, 214), (252, 248, 238))
        d.rounded_rectangle([X(.06), Y(.1), X(.52), Y(.62)], 10, fill=WHITE, outline=BLUE, width=3)
        d.polygon([(X(.2), Y(.62)), (X(.16), Y(.8)), (X(.36), Y(.62))], fill=WHITE, outline=BLUE)
        d.rounded_rectangle([X(.5), Y(.34), X(.95), Y(.86)], 10, fill=(255, 240, 224), outline=RED, width=3)
        d.polygon([(X(.76), Y(.86)), (X(.82), Y(.98)), (X(.62), Y(.86))], fill=(255, 240, 224), outline=RED)
        for i in range(3):
            d.line([X(.13), Y(.24 + i * .13), X(.45), Y(.24 + i * .13)], fill=GREY, width=3)
            d.line([X(.57), Y(.48 + i * .13), X(.88), Y(.48 + i * .13)], fill=GREY, width=3)
        d.line([X(.56), Y(.12), X(.9), Y(.42)], fill=RED, width=5)
        d.line([X(.9), Y(.12), X(.56), Y(.42)], fill=RED, width=5)
    elif kind == "rbi":
        sky(d, box, (255, 226, 190), (255, 246, 226))
        columns_bldg(d, [X(.06), Y(.24), X(.66), Y(.96)], roof=ORANGE)
        d.text((X(.68), Y(.08)), "%", font=F(SANSB, h * .52), fill=RED)
        d.line([X(.7), Y(.86), X(.92), Y(.52)], fill=GREEN, width=max(4, int(h * .06)))
        d.polygon([(X(.97), Y(.44)), (X(.82), Y(.5)), (X(.9), Y(.64))], fill=GREEN)
    elif kind == "btc":
        sky(d, box, (30, 32, 48), (58, 56, 78))
        cx, cy, r = X(.3), Y(.5), h * .36
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 147, 26), outline=GOLD, width=3)
        d.text((cx, cy), "B", font=F(DEJA, h * .5), fill=WHITE, anchor="mm")
        pts = [(X(.55), Y(.24)), (X(.68), Y(.4)), (X(.78), Y(.34)), (X(.92), Y(.66))]
        d.line(pts, fill=RED, width=max(4, int(h * .06)), joint="curve")
        d.polygon([(X(.96), Y(.76)), (X(.84), Y(.7)), (X(.9), Y(.54))], fill=RED)
        d.text((X(.54), Y(.78)), "$50k", font=F(SANSB, h * .22), fill=GOLD)
    elif kind == "openai":
        sky(d, box, (226, 238, 246), (250, 252, 252))
        cx, cy, s = X(.32), Y(.5), h * .3
        d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], 8, fill=(24, 60, 84))
        d.rounded_rectangle([cx - s * .45, cy - s * .45, cx + s * .45, cy + s * .45], 5, fill=TEAL)
        for i in range(4):
            t = -0.75 + i * 0.5
            d.line([cx + s * t, cy - s, cx + s * t, cy - s * 1.35], fill=INK, width=3)
            d.line([cx + s * t, cy + s, cx + s * t, cy + s * 1.35], fill=INK, width=3)
            d.line([cx - s, cy + s * t, cx - s * 1.35, cy + s * t], fill=INK, width=3)
            d.line([cx + s, cy + s * t, cx + s * 1.35, cy + s * t], fill=INK, width=3)
        d.line([X(.58), Y(.42), X(.94), Y(.42)], fill=ORANGE, width=max(4, int(h * .07)))
        d.polygon([(X(.98), Y(.42)), (X(.88), Y(.32)), (X(.88), Y(.52))], fill=ORANGE)
        d.text((X(.6), Y(.6)), "FLAT", font=F(SANSB, h * .2), fill=INK)
    elif kind == "court":
        sky(d, box, (220, 230, 242), (248, 248, 246))
        columns_bldg(d, [X(.05), Y(.18), X(.72), Y(.96)], roof=(52, 64, 96))
        gx, gy = X(.82), Y(.62)
        d.line([gx - w * .1, gy + h * .3, gx + w * .05, gy - h * .05], fill=(122, 72, 32), width=max(4, int(h * .07)))
        d.rounded_rectangle([gx - w * .04, gy - h * .22, gx + w * .14, gy - h * .02], 4, fill=(150, 92, 40))
        d.rectangle([X(.68), Y(.9), X(.98), Y(.96)], fill=(122, 72, 32))
    elif kind == "sub":
        sky(d, box, (16, 70, 110), (8, 42, 78))
        d.rectangle([x0, Y(.3), x1, y1], fill=(10, 62, 102))
        for i in range(5):
            yy = Y(.38 + i * .13)
            d.arc([X(.03 + (i % 2) * .5), yy, X(.48 + (i % 2) * .5), yy + h * .09], 0, 180, fill=(110, 190, 225), width=2)
        d.rounded_rectangle([X(.08), Y(.52), X(.9), Y(.78)], max(2, int(h * .09)), fill=(34, 40, 52))
        d.polygon([(X(.88), Y(.52)), (X(.99), Y(.4)), (X(.99), Y(.9)), (X(.88), Y(.78))], fill=(34, 40, 52))
        d.rectangle([X(.36), Y(.36), X(.55), Y(.54)], fill=(34, 40, 52))
        d.line([X(.46), Y(.36), X(.46), Y(.2)], fill=(34, 40, 52), width=5)
        d.line([X(.46), Y(.2), X(.56), Y(.2)], fill=(34, 40, 52), width=5)
        for i in range(5):
            d.ellipse([X(.16 + i * .13), Y(.61), X(.16 + i * .13) + 7, Y(.61) + 7], fill=GOLD)
        for i in range(7):
            bx, by = X(.14 + i * .12), Y(.42 - (i % 3) * .07)
            d.ellipse([bx, by, bx + 6, by + 6], outline=(190, 230, 250), width=2)
    elif kind == "missile":
        sky(d, box, (24, 30, 58), (84, 72, 96))
        for i, bh in enumerate([.3, .46, .36, .58, .4, .3]):
            bx = X(.04 + i * .16)
            d.rectangle([bx, Y(1 - bh), bx + w * .12, y1], fill=(18, 20, 34))
            for r in range(3):
                d.rectangle([bx + 4, Y(1 - bh) + 6 + r * h * .1, bx + 9, Y(1 - bh) + 11 + r * h * .1], fill=GOLD)
        d.arc([X(.08), Y(.02), X(.92), Y(.78)], 200, 335, fill=(255, 210, 150), width=3)
        flame(d, X(.62), Y(.2), h * .17); smoke(d, X(.56), Y(.3), h * .15, col=(150, 146, 160))
        for a in range(0, 360, 30):
            d.line([X(.62), Y(.2), X(.62) + h * .22 * math.cos(math.radians(a)), Y(.2) + h * .22 * math.sin(math.radians(a))], fill=GOLD, width=3)

LAND = [
    [(.02,.2),(.06,.1),(.14,.06),(.22,.05),(.28,.09),(.3,.16),(.27,.22),(.29,.3),(.25,.37),(.21,.4),(.18,.35),(.13,.38),(.09,.33),(.05,.3),(.03,.25)],
    [(.19,.47),(.26,.45),(.31,.52),(.3,.63),(.27,.78),(.24,.9),(.21,.78),(.18,.6),(.17,.52)],
    [(.43,.2),(.46,.12),(.52,.09),(.57,.12),(.56,.19),(.52,.22),(.53,.27),(.49,.25),(.47,.29),(.44,.26)],
    [(.44,.36),(.52,.33),(.58,.37),(.59,.47),(.56,.62),(.52,.76),(.48,.72),(.45,.56),(.43,.44)],
    [(.57,.12),(.7,.06),(.85,.06),(.94,.12),(.93,.2),(.87,.27),(.83,.26),(.82,.35),(.78,.31),(.74,.38),(.7,.33),(.66,.37),(.62,.3),(.58,.24),(.56,.17)],
    [(.67,.39),(.73,.39),(.71,.53),(.68,.47)],
    [(.77,.42),(.83,.42),(.82,.54),(.79,.58),(.77,.5)],
    [(.82,.68),(.92,.66),(.96,.74),(.92,.84),(.85,.82),(.81,.75)],
    [(.89,.28),(.93,.21),(.95,.27),(.91,.36)],
    [(.425,.14),(.445,.1),(.46,.15),(.44,.2)],
    [(.75,.59),(.83,.57),(.9,.6),(.94,.63),(.88,.66),(.78,.64)],
    [(.6,.32),(.65,.31),(.66,.4),(.62,.44),(.59,.38)],
]
PINS = {1:(.93,.62), 2:(.645,.35), 3:(.17,.3), 4:(.59,.17), 5:(.555,.25), 6:(.575,.33),
        7:(.455,.21), 8:(.7,.45), 9:(.36,.42), 10:(.075,.3), 11:(.845,.35),
        12:(.875,.28), 13:(.61,.43)}

def draw_map(d, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.rounded_rectangle(box, 8, fill=(92, 140, 152), outline=ORANGE_L, width=2)
    for poly in LAND:
        d.polygon([(x0 + w * px, y0 + h * py) for px, py in poly], fill=(244, 226, 178), outline=(150, 116, 72))
    for n, (px, py) in PINS.items():
        num_dot(d, x0 + w * px, y0 + h * py, n, r=9, bg=ORANGE if n > 3 else RED)

HEROES = [
    (1, "papua", "INDONESIA · PAPUA", "PAPUA UNREST TOLL REACHES 64",
     "Police said Friday: 62 dead in Papua + 2 in Kendari; 69 hurt, 11,111 displaced. Main unrest was 1–2 Dec; Wamena recorded 39 dead. Reuters · AP"),
    (2, "hormuz", "IRAN · HORMUZ — CLAIM", "IRGC CLAIMS 3 TANKERS HIT MINES",
     "Claim Friday: 3 tankers burned overnight — 2 north of Khasab, 1 near Musandam. No names or casualties given; not independently verified. AP · Arab News"),
    (3, "jobs", "UNITED STATES · JOBS", "U.S. PAYROLLS FALL BY 6,000",
     "November payrolls -6,000 vs +90,000 expected; jobless rate 4.1% to 4.0% as workforce shrank. October revised to +144,000. Reuters · BLS"),
]
CARDS = [
    (4, "sarov", "RUSSIA · SAROV", "5 KILLED AT SAROV ARMS SITE",
     "Thu-night blast disclosed Fri. Gunpowder self-detonated; radiation normal. Reuters · AP"),
    (5, "plant", "UKRAINE · WAR", "UKRAINE HITS EXPLOSIVES PLANT",
     "Sverdlov plant, Dzerzhinsk, hit overnight to Fri; 2 sites drone-damaged. Reuters · Ukr. GS"),
    (6, "gaza", "GAZA · AID", "GAZA CAMPS: 'DISASTER ZONES'",
     "Fri: move to higher ground. Thu count: 22,500 tents flooded/damaged. Anadolu · ANTARA"),
    (7, "transcript", "RUSSIA · UK/FRANCE", "BURNHAM–MACRON TRANSCRIPT ROW",
     "UK envoy Casey Fri: transcript fake. France summoned Russian official. Reuters · AP"),
    (8, "rbi", "INDIA · RATES", "INDIA RAISES RATES TO 6.00%",
     "+50bp from 5.50%, vote 5–1. Oct inflation 6.09%, above 6% cap. RBI · Reuters"),
    (9, "btc", "MARKETS · CRYPTO", "BITCOIN TESTS $50,000",
     "Fri snapshot ~$51,100, lowest since Aug 2024; ETFs lost $715.6m Thu. CoinDesk · Reuters"),
    (10, "openai", "TECH · OPENAI", "OPENAI REVENUE FLAT ~$50BN",
     "WSJ Fri: ~$50bn annualised to end-Nov, flat 2 months, ~20% under Q4 target. WSJ"),
    (11, "court", "SOUTH KOREA · COURTS", "YOON CUT: 30 → 23 YEARS",
     "Seoul appeals court Fri, N.Korea drone case; Kim 23 yrs, Yeo 10. Reuters · Yonhap"),
    (12, "sub", "NORTH KOREA · SUBMARINE", "8,700-TON SUB: FINAL STAGE",
     "S.Korea intel Fri: exterior in final construction; reactor unclear. Reuters · Yonhap"),
    (13, "missile", "SAUDI ARABIA · HOUTHI", "SAUDI INTERCEPTS HOUTHI MISSILE",
     "Cruise missile toward Riyadh intercepted Fri, 2nd night. Thu debris hurt 4. AJ · SPA"),
]
ALSO = [
    "OECD: global growth 3.2% in 2026, 3.3% after · OECD",
    "EU duties: China tyres 23.89–24.01%, paper 28.8–70.5% · Reuters",
    "Mercosur meets Montevideo; Milei–Lula tension · Reuters",
    "Abby Choi ex-husband + 2 ex-in-laws jailed for life · AP",
    "Ethiopia: amended constitution effective 8 Dec · Fana",
    "Paris: ~40 nations target Russia 'shadow fleet' · Reuters",
    "Estonia: would close Baltic if EU/NATO attacked · RND",
    "Kyiv mourning Fri; power sometimes 700/1,600 MW · Reuters",
    "Trump: Putin not expected at Florida G20 · AP",
    "Bolton hearing Fri; prosecutors seek 5 yrs, $2.25m · Reuters",
    "Japan weighs 70tn yen defence budget vs 43tn plan · Reuters",
    "6 EU public banks plan EUR500m+ defence funds · Reuters",
    "Kioxia: US listing draft; buyback up to 25% · Reuters",
    "Brent ~$93; gold ~$3,735/oz, Fri snapshot · Moneycontrol",
    "Verstappen fastest Abu Dhabi FP1, 1:26.381 · BBC",
    "M5.3 quake NW of Lata, Solomon Islands, Fri · USGS",
]
DATE_CHECK = [
    "González back in Venezuela — Thu 3 Dec",
    "Carney: Canada to miss 2030 emissions target — Thu",
    "Kyiv mall attack, 4 dead — Thu",
    "Nepal: 3,915 missing declared dead — Thu",
    "WMO strongest El Niño since 1950 warning — Thu",
    "1-tanker Hormuz claim — Thu (Fri claim: 3)",
    "Gaza 22,500 tents count — Thu; child drowned Wed",
    "Riyadh missile debris hurt 4 — Thu",
    "Jensen Huang Senate chip testimony — Thu",
]

def render(path="entry.png"):
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)
    # Masthead: black block across the top
    d.rectangle([0, 0, W, 84], fill=BLACK)
    d.rectangle([0, 84, W, 90], fill=ORANGE)
    d.text((18, 8), "WORLD NEWS · ONE PAGE", font=F(SANSB, 13), fill=ORANGE_L)
    d.text((16, 24), "FRIDAY 4 DECEMBER 2026", font=F(SERIF, 39), fill=WHITE)
    d.rounded_rectangle([812, 10, 1008, 74], 6, fill=ORANGE)
    d.text((910, 24), "29 STORIES", font=F(SANSB, 25), fill=BLACK, anchor="ma")
    d.text((910, 52), "13 SCENES · 16 ALSO", font=F(SANSB, 13), fill=BLACK, anchor="ma")
    # Left wine panel: map + DATE CHECK
    d.rectangle([0, 90, 286, 962], fill=WINE)
    d.rectangle([286, 90, 292, 962], fill=ORANGE)
    d.text((14, 98), "WHERE IT HAPPENED", font=F(SANSB, 16), fill=WHITE)
    d.text((272, 100), "PINS 1–13", font=F(SANSB, 11), fill=GOLD, anchor="ra")
    draw_map(d, [12, 122, 274, 388])
    d.rounded_rectangle([12, 400, 274, 706], 8, fill=PAPER, outline=GOLD, width=2)
    d.rectangle([12, 400, 274, 438], fill=BLACK)
    d.text((22, 407), "DATE CHECK", font=F(SANSB, 21), fill=GOLD)
    d.text((264, 412), "3 DEC", font=F(SANSB, 13), fill=WHITE, anchor="ra")
    d.text((22, 444), "Held back — Thursday, not Friday news:", font=F(CONDB, 13.5), fill=RED)
    y = 468
    for item in DATE_CHECK:
        d.ellipse([22, y + 5, 28, y + 11], fill=ORANGE)
        y = text_block(d, (34, y), item, F(COND, 13.5), INK, 228, 16, 2) + 3
    d.rounded_rectangle([12, 718, 274, 950], 8, fill=WINE_D, outline=ORANGE_L, width=2)
    d.text((22, 728), "HOW TO READ THIS PAGE", font=F(SANSB, 14.5), fill=GOLD)
    y = text_block(d, (22, 752),
                   "29 stories with a Friday development, each checked in two sources. Earlier events keep their real date.",
                   F(COND, 14.5), WHITE, 242, 18, 4)
    y = text_block(d, (22, y + 6),
                   "CLAIM = reported claim, not independently verified. Numbers keep their exact meaning.",
                   F(CONDB, 14.5), (255, 214, 170), 242, 18, 4)
    d.text((22, 916), "Scenes 1–13 · Also 14–29", font=F(SANSB, 13), fill=WHITE)
    d.rectangle([292, 90, W, 962], fill=(248, 230, 196))
    # Right grid: 3 big heroes
    for i, (n, kind, tag, head, deck) in enumerate(HEROES):
        x = 300 + i * 242; y0, y1 = 98, 360
        d.rounded_rectangle([x, y0, x + 234, y1], 8, fill=(30, 24, 28), outline=ORANGE, width=3)
        scene(d, kind, [x + 5, y0 + 5, x + 229, y0 + 126])
        num_dot(d, x + 24, y0 + 24, n, r=13, bg=RED)
        if n == 2:
            badge(d, x + 142, y0 + 10, "CLAIM", bg=RED, size=14)
        d.text((x + 10, y0 + 132), tag, font=F(SANSB, 11.5), fill=GOLD)
        hy = text_block(d, (x + 10, y0 + 148), head, F(SANSB, 20.5), WHITE, 214, 23, 3)
        text_block(d, (x + 10, max(hy + 2, y0 + 196)), deck, F(COND, 13.5), (240, 232, 220), 214, 16.5, 4)
    # 10 scene cards, 2 columns x 5 rows
    for i, (n, kind, tag, head, deck) in enumerate(CARDS):
        col, row = i % 2, i // 2
        x = 300 + col * 366; y0 = 368 + row * 82
        dark = (col == 0)
        d.rounded_rectangle([x, y0, x + 358, y0 + 80], 7,
                            fill=(38, 30, 36) if dark else PAPER, outline=LGREY, width=2)
        scene(d, kind, [x + 5, y0 + 5, x + 103, y0 + 75])
        num_dot(d, x + 20, y0 + 20, n, r=11)
        tx = x + 112
        d.text((tx, y0 + 4), tag, font=F(SANSB, 10.5), fill=GOLD if dark else ORANGE)
        hy = text_block(d, (tx, y0 + 17), head, F(SANSB, 16), WHITE if dark else INK, 238, 18, 2)
        text_block(d, (tx, hy + 1), deck, F(COND, 12),
                   (238, 230, 218) if dark else (62, 56, 50), 238, 14, 2)
    # ALSO strip: 16 one-liners, 2 columns
    ay = 782
    d.rounded_rectangle([296, ay - 4, 1020, 958], 8, fill=(24, 18, 20))
    d.rectangle([300, ay, 1016, ay + 26], fill=ORANGE)
    d.text((310, ay + 4), "ALSO FRIDAY — 16 MORE STORIES (14–29)", font=F(SANSB, 15), fill=BLACK)
    for i, item in enumerate(ALSO):
        col, row = i % 2, i // 2
        x = 300 + col * 366; y = ay + 32 + row * 18.5
        num_dot(d, x + 10, y + 7, 14 + i, r=8.5, bg=ORANGE)
        f = fit_font(d, item, COND, 12.5, 330)
        d.text((x + 24, y), item, font=f, fill=WHITE)
    # Bottom ticker
    d.rectangle([0, 962, W, H], fill=ORANGE)
    d.rectangle([0, 962, 118, H], fill=BLACK)
    d.text((59, 978), "TICKER", font=F(SANSB, 19), fill=GOLD, anchor="ma")
    ticker = "BTC ~$51,100 Fri  •  BRENT ~$93  •  GOLD ~$3,735/OZ  •  U.S. PAYROLLS −6,000  •  RBI 6.00%  •  OECD 2026: 3.2%"
    d.text((130, 980), ticker, font=fit_font(d, ticker, SANSB, 17, 880), fill=BLACK)
    img.save(path, optimize=True)
    return path

if __name__ == "__main__":
    print(render())
