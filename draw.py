# draw.py — renders entry.png (1024x1024) for news-image-20261129, b42.
# 3-hero cascade (2+1): Spain + Hormuz side by side, Zelensky full-width below,
# cards 4-13 in a 5x2 grid, map top-right of the ALSO block, KPI strip, DATE CHECK.
# All facts from the news-29 canon (43 stories = 13 cards + 30 briefs, 12 regions).
# Deterministic: same input -> same bytes (no timestamps, no randomness).
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 241, 227)
PAPER = (252, 250, 242)
NAVY = (22, 35, 63)
INK = (26, 26, 26)
GREY = (90, 90, 90)
RED = (178, 34, 34)
DARKRED = (155, 28, 28)
GOLD = (176, 132, 30)
BLUE = (21, 101, 192)
GREEN = (30, 125, 50)
ORANGE = (214, 90, 0)
SKY = (183, 214, 232)
SEA = (168, 205, 225)
LAND = (232, 220, 180)
BADGE = {"OFFICIAL": (30, 125, 50), "CONFIRMED": (21, 101, 192),
         "REPORTED": (214, 90, 0), "CLAIM": (178, 34, 34)}

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    try:
        return ImageFont.truetype(FD + name, size)
    except Exception:
        return ImageFont.load_default()


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF_IT = lambda s: font("DejaVuSerif-Italic.ttf", s)
F_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_R = lambda s: font("DejaVuSans.ttf", s)
F_SB = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def text(d, x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def badge(d, x, y, label, h=15):
    f = F_B(9)
    w = int(d.textlength(label, font=f)) + 10
    rrect(d, [x, y, x + w, y + h], 3, fill=BADGE[label])
    text(d, x + 5, y + 2, label, f, fill=(255, 255, 255))
    return w


def num_disc(d, x, y, n, r=10, fill=NAVY):
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=2)
    f = F_B(11)
    tw = d.textlength(str(n), font=f)
    d.text((x - tw / 2, y - 7), str(n), font=f, fill=(255, 255, 255))


def scene_frame(d, x, y, w, h, sky=SKY, ground=(214, 196, 150)):
    d.rectangle([x, y, x + w, y + h], fill=sky)
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=ground)
    d.rectangle([x, y, x + w, y + h], outline=(120, 110, 90), width=1)


def building(d, x, y, w, h, col=(240, 234, 214)):
    # parliament / civic building with columns and pediment
    d.polygon([(x, y), (x + w, y), (x + w - 8, y - 10), (x + 8, y - 10)], fill=(200, 60, 50))
    d.rectangle([x, y, x + w, y + h], fill=col, outline=(150, 140, 110))
    for i in range(5):
        cx = x + 6 + i * (w - 12) / 4
        d.rectangle([cx - 3, y + 8, cx + 3, y + h - 4], fill=(180, 170, 140))
    d.rectangle([x - 3, y + h - 4, x + w + 3, y + h], fill=(150, 140, 110))


def flag_es(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.25], fill=(198, 12, 48))
    d.rectangle([x, y + h * 0.25, x + w, y + h * 0.75], fill=(255, 194, 0))
    d.rectangle([x, y + h * 0.75, x + w, y + h], fill=(198, 12, 48))


def flag_ua(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h / 2], fill=(0, 91, 187))
    d.rectangle([x, y + h / 2, x + w, y + h], fill=(255, 213, 0))


def tanker(d, x, y, w, h, hull=(40, 40, 40)):
    d.rectangle([x, y + h * 0.45, x + w, y + h * 0.8], fill=hull)
    d.rectangle([x + w * 0.15, y, x + w * 0.45, y + h * 0.45], fill=(120, 120, 120))
    d.rectangle([x + w * 0.55, y + h * 0.2, x + w * 0.8, y + h * 0.45], fill=(90, 90, 90))
    d.line([x, y + h * 0.8, x + w, y + h * 0.8], fill=(255, 255, 255), width=1)


def rocket(d, x, y, w, h):
    d.polygon([(x + w / 2, y), (x + w * 0.75, y + h * 0.35), (x + w * 0.25, y + h * 0.35)], fill=RED)
    d.rectangle([x + w * 0.25, y + h * 0.35, x + w * 0.75, y + h * 0.8], fill=(240, 240, 240), outline=(150, 150, 150))
    d.polygon([(x + w * 0.25, y + h * 0.8), (x + w * 0.05, y + h), (x + w * 0.25, y + h * 0.9)], fill=ORANGE)
    d.polygon([(x + w * 0.75, y + h * 0.8), (x + w * 0.95, y + h), (x + w * 0.75, y + h * 0.9)], fill=ORANGE)
    d.polygon([(x + w * 0.4, y + h * 0.8), (x + w * 0.6, y + h * 0.8), (x + w * 0.5, y + h)], fill=(255, 200, 0))


def scene(d, n, x, y, w, h):
    """Mini-scene for card n, drawn inside (x,y,w,h)."""
    if n == 1:  # Spain: parliament + seat semicircle
        scene_frame(d, x, y, w, h, sky=(200, 222, 235), ground=(222, 208, 170))
        building(d, x + w * 0.08, y + h * 0.42, w * 0.5, h * 0.3)
        flag_es(d, x + w * 0.72, y + h * 0.18, w * 0.16, h * 0.22)
        cx, cy, r = x + w * 0.72, y + h * 0.62, h * 0.3
        cols = [(21, 101, 192)] * 6 + [(0, 150, 80)] * 2 + [(178, 34, 34)] * 5
        for i, c in enumerate(cols):
            import math
            a = math.pi * (1 - i / (len(cols) - 1))
            d.ellipse([cx + r * math.cos(a) - 3, cy - r * math.sin(a) - 3,
                       cx + r * math.cos(a) + 3, cy - r * math.sin(a) + 3], fill=c)
        d.text((cx - 8, cy - 5), "186", font=F_B(9), fill=NAVY)
    elif n == 2:  # Hormuz: strait + 3 tankers + mines
        scene_frame(d, x, y, w, h, sky=(210, 225, 235), ground=SEA)
        d.polygon([(x, y + h * 0.55), (x + w * 0.3, y + h * 0.35), (x + w * 0.7, y + h * 0.35),
                   (x + w, y + h * 0.55), (x + w, y + h), (x, y + h)], fill=(210, 195, 150))
        tanker(d, x + w * 0.06, y + h * 0.5, w * 0.26, h * 0.3)
        tanker(d, x + w * 0.38, y + h * 0.42, w * 0.26, h * 0.3, hull=(70, 40, 30))
        tanker(d, x + w * 0.7, y + h * 0.52, w * 0.24, h * 0.3)
        for mx, my in [(0.3, 0.78), (0.55, 0.85), (0.82, 0.8)]:
            px, py = x + w * mx, y + h * my
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(30, 30, 30))
            d.line([px - 6, py, px + 6, py], fill=(30, 30, 30))
            d.line([px, py - 6, px, py + 6], fill=(30, 30, 30))
    elif n == 3:  # Zelensky: Kyiv skyline + UA flag + dove
        scene_frame(d, x, y, w, h, sky=(190, 215, 235), ground=(205, 195, 160))
        for i, bh in enumerate([0.34, 0.5, 0.42, 0.55, 0.38]):
            bx = x + w * (0.06 + i * 0.16)
            d.rectangle([bx, y + h * (0.68 - bh), bx + w * 0.11, y + h * 0.68], fill=(150, 145, 130))
        d.polygon([(x + w * 0.62, y + h * 0.3), (x + w * 0.68, y + h * 0.18), (x + w * 0.74, y + h * 0.3)],
                  fill=(230, 200, 80))
        flag_ua(d, x + w * 0.78, y + h * 0.16, w * 0.16, h * 0.24)
        d.ellipse([x + w * 0.12, y + h * 0.14, x + w * 0.22, y + h * 0.24], fill=(255, 255, 255))
        d.ellipse([x + w * 0.18, y + h * 0.1, x + w * 0.3, y + h * 0.2], fill=(255, 255, 255))
    elif n == 4:  # Shenzhou: capsule + parachute over desert
        scene_frame(d, x, y, w, h, sky=(200, 190, 220), ground=(216, 190, 150))
        d.arc([x + w * 0.3, y + h * 0.05, x + w * 0.7, y + h * 0.55], 180, 360, fill=(200, 40, 40), width=3)
        d.line([x + w * 0.36, y + h * 0.3, x + w * 0.44, y + h * 0.52], fill=(120, 120, 120))
        d.line([x + w * 0.64, y + h * 0.3, x + w * 0.56, y + h * 0.52], fill=(120, 120, 120))
        d.rounded_rectangle([x + w * 0.42, y + h * 0.52, x + w * 0.58, y + h * 0.68], 3, fill=(230, 230, 230),
                            outline=(150, 150, 150))
        d.ellipse([x + w * 0.08, y + h * 0.12, x + w * 0.2, y + h * 0.22], fill=(255, 250, 200))
    elif n == 5:  # Swiss: ballot box + cross
        scene_frame(d, x, y, w, h, sky=(205, 220, 235), ground=(210, 200, 165))
        d.rectangle([x + w * 0.3, y + h * 0.45, x + w * 0.7, y + h * 0.8], fill=(180, 140, 90), outline=(120, 90, 50))
        d.rectangle([x + w * 0.34, y + h * 0.38, x + w * 0.66, y + h * 0.47], fill=(140, 100, 60))
        d.rectangle([x + w * 0.47, y + h * 0.2, x + w * 0.53, y + h * 0.4], fill=(250, 250, 250))
        d.rectangle([x + w * 0.12, y + h * 0.15, x + w * 0.26, y + h * 0.35], fill=(200, 30, 30))
        d.rectangle([x + w * 0.17, y + h * 0.18, x + w * 0.21, y + h * 0.32], fill=(255, 255, 255))
        d.rectangle([x + w * 0.14, y + h * 0.23, x + w * 0.24, y + h * 0.27], fill=(255, 255, 255))
    elif n == 6:  # Jerusalem: dome + wall
        scene_frame(d, x, y, w, h, sky=(225, 210, 180), ground=(210, 190, 150))
        d.rectangle([x + w * 0.1, y + h * 0.5, x + w * 0.9, y + h * 0.75], fill=(220, 200, 160))
        d.pieslice([x + w * 0.36, y + h * 0.2, x + w * 0.64, y + h * 0.58], 180, 360, fill=(212, 175, 55))
        d.rectangle([x + w * 0.36, y + h * 0.5, x + w * 0.64, y + h * 0.75], fill=(235, 220, 185))
        d.rectangle([x + w * 0.47, y + h * 0.58, x + w * 0.53, y + h * 0.75], fill=(120, 100, 70))
    elif n == 7:  # Kohlu: mountains + trucks
        scene_frame(d, x, y, w, h, sky=(205, 200, 190), ground=(190, 170, 130))
        d.polygon([(x, y + h * 0.68), (x + w * 0.3, y + h * 0.2), (x + w * 0.6, y + h * 0.68)], fill=(140, 120, 95))
        d.polygon([(x + w * 0.4, y + h * 0.68), (x + w * 0.7, y + h * 0.28), (x + w, y + h * 0.68)], fill=(110, 95, 75))
        d.polygon([(x + w * 0.26, y + h * 0.2), (x + w * 0.3, y + h * 0.28), (x + w * 0.34, y + h * 0.2)],
                  fill=(255, 255, 255))
        for tx in (0.12, 0.6):
            d.rectangle([x + w * tx, y + h * 0.62, x + w * (tx + 0.22), y + h * 0.8], fill=(90, 90, 90))
            d.ellipse([x + w * (tx + 0.04), y + h * 0.78, x + w * (tx + 0.09), y + h * 0.84], fill=(20, 20, 20))
            d.ellipse([x + w * (tx + 0.14), y + h * 0.78, x + w * (tx + 0.19), y + h * 0.84], fill=(20, 20, 20))
    elif n == 8:  # Sudan: desert + drone
        scene_frame(d, x, y, w, h, sky=(235, 215, 170), ground=(220, 185, 130))
        d.ellipse([x + w * 0.72, y + h * 0.1, x + w * 0.86, y + h * 0.24], fill=(255, 240, 180))
        d.ellipse([x + w * 0.4, y + h * 0.14, x + w * 0.6, y + h * 0.26], fill=(60, 60, 60))
        d.rectangle([x + w * 0.3, y + h * 0.18, x + w * 0.7, y + h * 0.2], fill=(60, 60, 60))
        d.ellipse([x + w * 0.3, y + h * 0.14, x + w * 0.36, y + h * 0.22], fill=(40, 40, 40))
        d.ellipse([x + w * 0.64, y + h * 0.14, x + w * 0.7, y + h * 0.22], fill=(40, 40, 40))
        d.polygon([(x, y + h * 0.68), (x + w * 0.25, y + h * 0.55), (x + w * 0.5, y + h * 0.68)], fill=(200, 165, 110))
    elif n == 9:  # Crete: sea + boat of arrivals
        scene_frame(d, x, y, w, h, sky=(190, 220, 235), ground=SEA)
        d.rectangle([x + w * 0.25, y + h * 0.5, x + w * 0.75, y + h * 0.72], fill=(120, 70, 40))
        d.rectangle([x + w * 0.45, y + h * 0.28, x + w * 0.5, y + h * 0.5], fill=(90, 90, 90))
        for i in range(6):
            px = x + w * (0.3 + i * 0.07)
            d.ellipse([px, y + h * 0.42, px + 5, y + h * 0.48], fill=(40, 40, 40))
        d.arc([x + w * 0.1, y + h * 0.78, x + w * 0.35, y + h * 0.95], 0, 180, fill=(255, 255, 255), width=2)
        d.arc([x + w * 0.6, y + h * 0.8, x + w * 0.9, y + h * 0.97], 0, 180, fill=(255, 255, 255), width=2)
    elif n == 10:  # Bangladesh: street + crowd
        scene_frame(d, x, y, w, h, sky=(210, 215, 225), ground=(190, 185, 170))
        d.rectangle([x + w * 0.08, y + h * 0.25, x + w * 0.35, y + h * 0.68], fill=(170, 160, 140))
        d.rectangle([x + w * 0.65, y + h * 0.3, x + w * 0.92, y + h * 0.68], fill=(150, 140, 125))
        for i, c in enumerate([(178, 34, 34), (21, 101, 192), (30, 125, 50), (230, 180, 40), (120, 60, 140)]):
            px = x + w * (0.2 + i * 0.14)
            d.ellipse([px, y + h * 0.55, px + 7, y + h * 0.62], fill=c)
            d.rectangle([px - 1, y + h * 0.62, px + 8, y + h * 0.78], fill=c)
    elif n == 11:  # Davis Cup: court + trophy
        scene_frame(d, x, y, w, h, sky=(185, 215, 230), ground=(90, 140, 90))
        d.rectangle([x + w * 0.15, y + h * 0.55, x + w * 0.85, y + h * 0.85], fill=(60, 110, 180))
        d.line([x + w * 0.15, y + h * 0.7, x + w * 0.85, y + h * 0.7], fill=(255, 255, 255), width=2)
        d.line([x + w * 0.5, y + h * 0.55, x + w * 0.5, y + h * 0.85], fill=(255, 255, 255), width=1)
        d.rectangle([x + w * 0.42, y + h * 0.18, x + w * 0.58, y + h * 0.42], fill=(212, 175, 55))
        d.rectangle([x + w * 0.38, y + h * 0.22, x + w * 0.42, y + h * 0.32], fill=(212, 175, 55))
        d.rectangle([x + w * 0.58, y + h * 0.22, x + w * 0.62, y + h * 0.32], fill=(212, 175, 55))
        d.ellipse([x + w * 0.78, y + h * 0.6, x + w * 0.84, y + h * 0.66], fill=(220, 230, 60))
    elif n == 12:  # Quito: Andes + ballot box
        scene_frame(d, x, y, w, h, sky=(195, 215, 235), ground=(200, 185, 150))
        d.polygon([(x, y + h * 0.68), (x + w * 0.35, y + h * 0.15), (x + w * 0.7, y + h * 0.68)], fill=(90, 110, 90))
        d.polygon([(x + w * 0.3, y + h * 0.15), (x + w * 0.35, y + h * 0.26), (x + w * 0.4, y + h * 0.15)],
                  fill=(255, 255, 255))
        d.rectangle([x + w * 0.68, y + h * 0.5, x + w * 0.9, y + h * 0.78], fill=(180, 140, 90), outline=(120, 90, 50))
        d.rectangle([x + w * 0.76, y + h * 0.32, x + w * 0.82, y + h * 0.5], fill=(250, 250, 250))
    elif n == 13:  # Cygnus: rocket launch
        scene_frame(d, x, y, w, h, sky=(170, 200, 230), ground=(200, 190, 160))
        d.rectangle([x + w * 0.15, y + h * 0.62, x + w * 0.3, y + h * 0.68], fill=(120, 120, 120))
        rocket(d, x + w * 0.38, y + h * 0.08, w * 0.24, h * 0.6)
        d.ellipse([x + w * 0.7, y + h * 0.12, x + w * 0.82, y + h * 0.24], fill=(255, 250, 200))
        d.polygon([(x + w * 0.42, y + h * 0.68), (x + w * 0.58, y + h * 0.68), (x + w * 0.66, y + h * 0.95),
                   (x + w * 0.34, y + h * 0.95)], fill=(230, 220, 200))


# ---- card data: (num, place, region, field, badge, headline, detail, source, callout) ----
CARDS = [
    (1, "Madrid", "EUROPE", "ELECTION", "OFFICIAL",
     "Spain's right wins 186 of 350 seats; Sánchez concedes",
     "PP 132 + UPN 2 · Vox 52 · Others 48 · PSOE 116. PP + ally UPN + Vox = 186 of 350; a majority is 176. Ends Sánchez's 8 years in power. Congress meets 23 Dec.",
     "Interior Ministry · RTÉ · CNN · France 24", "TURNOUT OVER 79%, HIGHEST SINCE 1982"),
    (2, "Strait of Hormuz", "MIDDLE EAST", "CONFLICT", "CLAIM",
     "Iran's Guards say 3 tankers hit mines in Hormuz",
     "Not verified: US says main lanes are clear. Sun 29 Nov.",
     "Tasnim · Al Jazeera · CENTCOM", "3 TANKERS, IRAN SAYS"),
    (3, "Kyiv", "EASTERN EUROPE", "DIPLOMACY", "CONFIRMED",
     "Zelensky offers a ceasefire on the current front line",
     "\u201cA very careful compromise,\u201d he says. About 08:00 UTC report.",
     "Al Jazeera · Kyiv Post", "CEASEFIRE OFFER"),
    (4, "Inner Mongolia", "ASIA-PACIFIC", "SPACE", "OFFICIAL",
     "Shenzhou-23 lands with Pakistan's first astronaut",
     "189 days in orbit for two of the crew. 21:21 UTC landing.",
     "Xinhua · CMSA · RTHK", "LANDED 21:21 UTC"),
    (5, "Bern", "EUROPE", "REFERENDUM", "OFFICIAL",
     "Swiss voters ease limits on arms exports",
     "54.3% yes in the national referendum. 11:00 UTC polls close.",
     "swissinfo · AFP", "54.3% YES"),
    (6, "Jerusalem", "MIDDLE EAST", "SECURITY", "OFFICIAL",
     "Israel backs pilot deployment of Gaza stabilisation force",
     "Task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
     "France 24 · CNBC · Arab News", "PILOT APPROVED"),
    (7, "Kohlu, Pakistan", "SOUTH ASIA", "ATTACK", "CONFIRMED",
     "Gunmen kill 11 coal miners in Balochistan",
     "11 dead, taken from two trucks.",
     "Reuters · Dawn · Arab News", "11 MINERS KILLED"),
    (8, "West Kordofan, Sudan", "AFRICA", "CONFLICT", "REPORTED",
     "Drone strikes kill 14 civilians in Sudan",
     "14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
     "AFP · Sudan Tribune", "14 KILLED"),
    (9, "Crete, Greece", "EUROPE", "MIGRATION", "OFFICIAL",
     "Crete sees 2,027 migrant arrivals in one day",
     "2,027 in 24 h, most this year.",
     "Kathimerini · AA · Greek Herald", "2,027 ARRIVALS"),
    (10, "Shariatpur", "SOUTH ASIA", "UNREST", "CONFIRMED",
     "Lockdown clashes kill 2 in Bangladesh",
     "2 dead as Awami League lockdown begins. Sun 29 Nov.",
     "Dhaka Tribune · TBS · ANI", "2 KILLED"),
    (11, "Bologna, Italy", "EUROPE", "SPORT", "OFFICIAL",
     "Italy beat Spain to win a 4th straight Davis Cup",
     "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC title won.",
     "ITF · Tennis Majors", "ITALY 2-1 SPAIN"),
    (12, "Quito, Ecuador", "LATIN AMERICA", "ELECTION", "CONFIRMED",
     "Ecuador votes early for mayors; Quito mayor Muñoz leads",
     "39.9% for Muñoz; 79% counted.",
     "Primicias · Vistazo · Extra", "PARTIAL COUNT"),
    (13, "Cape Canaveral", "NORTH AMERICA", "SPACE", "OFFICIAL",
     "SpaceX launches Cygnus XL cargo ship to the ISS",
     "11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
     "NASA · SpaceX · Space.com", "LAUNCHED 15:47 UTC"),
]

BRIEFS = [
    (14, "Kyiv: 101 of 140 Russian drones downed", "Air Force"),
    (15, "Ukraine: Russian strikes kill at least 3", "AP"),
    (16, "Moscow: says it downed 1,017 drones — CLAIM", "MoD"),
    (17, "Russia: drones hit a rubber factory", "Kyiv Independent"),
    (18, "Albania: second day of street clashes", "Euronews"),
    (19, "Moldova: Gagauzia elects a governor", "Moldova 1"),
    (20, "Vatican: Pope Leo XIV opens Advent", "Vatican News"),
    (21, "Football: Arsenal 2-2 Man City", "Premier League"),
    (22, "Rugby: France beat South Africa 40-34", "AP"),
    (23, "MotoGP: Fernandez wins in Valencia", "MotoGP"),
    (24, "Chess: Sindarov leads Gukesh 3-2 in Geneva", "FIDE"),
    (25, "Israel: Netanyahu-Eisenkot talks fail", "Reuters"),
    (26, "Riyadh: says it downed 3 missiles — CLAIM", "Coalition"),
    (27, "Pakistan: to send troops to Saudi Arabia", "AP"),
    (28, "Gulf: US says it hit Iran mine boat — CLAIM", "CENTCOM"),
    (29, "Iran: says US drone hit a fishing boat — CLAIM", "Xinhua"),
    (30, "Jordan: church attack toll rises to 10", "Petra"),
    (31, "OPEC+: puts off 2027 quotas until June", "OPEC"),
    (32, "Formula 1: Antonelli wins Qatar Grand Prix", "F1"),
    (33, "Kazakhstan: council elections, 58.6% turnout", "CEC"),
    (34, "Libya: recalls its ambassador to Ukraine", "AA"),
    (35, "Algeria: FLN leads local election results", "ANIE"),
    (36, "DR Congo: Ebola deaths pass 6,000", "AFP"),
    (37, "Karachi: building collapse toll rises to 16", "Dawn"),
    (38, "India: highway crash kills 13 pilgrims", "Police"),
    (39, "Seoul: Kim-Xi summit not confirmed", "Korea Times"),
    (40, "China: rocket puts 4 satellites in orbit", "Xinhua"),
    (41, "Cricket: NZ lead India by 243 runs", "Cricinfo"),
    (42, "United States: storms delay over 5,000 flights", "AP"),
    (43, "Skiing: Shiffrin's 100th slalom podium", "AP"),
]

REGIONS = [("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5), ("South Asia", 4),
           ("Africa", 4), ("North America", 3), ("East Asia", 2), ("Asia-Pacific", 1),
           ("Latin America", 1), ("Central Asia", 1), ("Global", 1), ("Oceania", 1)]

UTC_STRIP = [("08:00", "Zelensky ceasefire offer"), ("11:00", "Swiss polls shut"),
             ("15:47", "Cygnus launch"), ("19:00", "Spain polls shut"),
             ("21:21", "Shenzhou lands"), ("22:00", "Italy win Davis Cup")]

KPI = [("186", "seats, Spain right"), ("3", "tankers, Hormuz"),
       ("1,246", "drones claimed"), ("2,027", "arrivals, Crete"),
       ("54.3%", "Swiss yes vote"), ("6,000", "Ebola deaths")]

PINS = [("Madrid", -3.7, 40.4), ("Hormuz", 56.5, 26.6), ("Kyiv", 30.5, 50.4),
        ("Inner Mongolia", 111.0, 41.0), ("Bern", 7.4, 46.9), ("Jerusalem", 35.2, 31.8),
        ("Kohlu", 69.2, 29.9), ("W. Kordofan", 28.0, 12.0), ("Crete", 25.0, 35.2),
        ("Shariatpur", 90.4, 23.2), ("Bologna", 11.3, 44.5), ("Quito", -78.5, -0.2),
        ("C. Canaveral", -80.6, 28.4)]

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 58),
     (-76, 44), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-95, 16),
     (-100, 20), (-110, 24), (-120, 34), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    # South America
    [(-80, 10), (-75, 5), (-70, -2), (-60, -5), (-50, -2), (-40, -8), (-35, -15),
     (-40, -25), (-50, -32), (-60, -38), (-70, -50), (-72, -40), (-72, -25), (-78, -15),
     (-80, -5), (-80, 2)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 52), (5, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 60), (28, 55), (23, 50), (20, 45), (15, 44),
     (12, 44), (8, 44), (3, 42), (0, 39), (-6, 36)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15), (48, 11), (51, 2),
     (45, -5), (40, -15), (35, -25), (30, -30), (20, -35), (15, -30), (12, -18),
     (10, -5), (8, 4), (0, 6), (-8, 5), (-15, 11), (-17, 20), (-15, 28)],
    # Asia
    [(30, 36), (35, 42), (42, 46), (48, 45), (55, 40), (58, 38), (60, 25), (66, 25),
     (72, 20), (78, 15), (85, 20), (90, 22), (95, 16), (100, 10), (105, 5), (110, 10),
     (115, 20), (120, 30), (125, 40), (130, 45), (140, 50), (142, 55), (155, 60),
     (160, 65), (170, 66), (178, 65), (160, 60), (140, 55), (130, 45), (120, 40),
     (110, 35), (100, 30), (90, 28), (80, 30), (70, 35), (60, 40), (50, 42), (40, 40),
     (35, 36)],
    # Australia
    [(114, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -23), (153, -28),
     (150, -37), (140, -38), (130, -32), (120, -34), (114, -30)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 230), outline=(120, 110, 90))
    def px(lon, lat):
        return x + (lon + 170) / 360 * w, y + (75 - lat) / 130 * h
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(180, 165, 125))
    for i, (name, lon, lat) in enumerate(PINS, 1):
        cx, cy = px(lon, lat)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED, outline=(255, 255, 255), width=1)
        f = F_B(8)
        tw = d.textlength(str(i), font=f)
        d.text((cx - tw / 2, cy - 5), str(i), font=f, fill=(255, 255, 255))


def grid_card(d, c, x, y, w, h):
    n, place, region, field, badge_label, head, detail, src, callout = c
    rrect(d, [x, y, x + w, y + h], 4, fill=PAPER, outline=(150, 140, 115), width=1)
    num_disc(d, x + 12, y + 11, n, r=9)
    bw = badge(d, x + 26, y + 4, badge_label, h=14)
    fco = F_B(8)
    cw = int(d.textlength(callout, font=fco)) + 8
    d.rectangle([x + w - cw - 4, y + 4, x + w - 4, y + 18], fill=NAVY)
    text(d, x + w - cw, y + 6, callout, fco, fill=(255, 255, 255))
    text(d, x + 6, y + 22, f"{region} · {place}".upper(), F_B(8), fill=RED)
    scene(d, n, x + 6, y + 34, w - 12, 40)
    lines = wrap(d, head, F_B(11), w - 12)
    yy = y + 78
    for ln in lines[:2]:
        text(d, x + 6, yy, ln, F_B(11))
        yy += 13
    dlines = wrap(d, detail, F_R(9), w - 12)
    for ln in dlines[:1]:
        text(d, x + 6, yy, ln, F_R(9), fill=(60, 60, 60))
        yy += 11
    text(d, x + 6, y + h - 11, src, F_R(7), fill=GREY)


def hero_spain(d, c, x, y, w, h):
    n, place, region, field, badge_label, head, detail, src, callout = c
    rrect(d, [x, y, x + w, y + h], 4, fill=PAPER, outline=(150, 140, 115), width=1)
    num_disc(d, x + 14, y + 14, 1, r=11)
    badge(d, x + 30, y + 6, badge_label, h=16)
    text(d, x + 96, y + 8, "MADRID · EUROPE · ELECTION", F_B(10), fill=RED)
    scene(d, 1, x + 8, y + 30, 196, 108)
    d.rectangle([x + 8, y + 138, x + 204, y + 156], fill=NAVY)
    text(d, x + 12, y + 141, callout, F_B(8), fill=(255, 255, 255))
    tx = x + 214
    lines = wrap(d, head, F_B(20), w - 224)
    yy = y + 30
    for ln in lines[:3]:
        text(d, tx, yy, ln, F_B(20))
        yy += 24
    # seat bar
    segs = [("PP 132", 132, (21, 101, 192)), ("UPN 2", 2, (21, 101, 192)),
            ("Vox 52", 52, (0, 150, 80)), ("Others 48", 48, (150, 150, 150)),
            ("PSOE 116", 116, (178, 34, 34))]
    bx, bw, bh = tx, w - 224, 16
    cx = bx
    for label, seats, col in segs:
        sw = bw * seats / 350
        d.rectangle([cx, yy + 4, cx + sw, yy + 4 + bh], fill=col)
        cx += sw
    d.rectangle([bx, yy + 4, bx + bw, yy + 4 + bh], outline=NAVY, width=1)
    yy += 26
    text(d, tx, yy, "PP + UPN + Vox = 186 of 350; majority is 176.", F_B(10))
    yy += 14
    for ln in wrap(d, "Ends Sánchez's 8 years in power.", F_R(10), w - 224)[:1]:
        text(d, tx, yy, ln, F_R(10), fill=(60, 60, 60))
        yy += 13
    text(d, tx, y + h - 16, src, F_R(8), fill=GREY)


def hero_hormuz(d, c, x, y, w, h):
    n, place, region, field, badge_label, head, detail, src, callout = c
    rrect(d, [x, y, x + w, y + h], 4, fill=PAPER, outline=(150, 140, 115), width=1)
    num_disc(d, x + 14, y + 14, 2, r=11)
    badge(d, x + 30, y + 6, badge_label, h=16)
    text(d, x + 96, y + 8, "STRAIT OF HORMUZ · MIDDLE EAST · CONFLICT", F_B(10), fill=RED)
    scene(d, 2, x + 8, y + 30, 196, 108)
    d.rectangle([x + 8, y + 138, x + 204, y + 156], fill=RED)
    text(d, x + 12, y + 141, callout, F_B(8), fill=(255, 255, 255))
    tx = x + 214
    lines = wrap(d, head, F_B(20), w - 224)
    yy = y + 30
    for ln in lines[:3]:
        text(d, tx, yy, ln, F_B(20))
        yy += 24
    text(d, tx, yy + 4, "Not verified: US says main lanes are clear.", F_B(11), fill=RED)
    yy += 26
    for ln in wrap(d, "Iran's Revolutionary Guards say three tankers were hit by mines in the Strait of Hormuz. Sun 29 Nov.", F_R(10), w - 224)[:2]:
        text(d, tx, yy, ln, F_R(10), fill=(60, 60, 60))
        yy += 13
    text(d, tx, y + h - 16, src, F_R(8), fill=GREY)


def hero_zelensky(d, c, x, y, w, h):
    n, place, region, field, badge_label, head, detail, src, callout = c
    rrect(d, [x, y, x + w, y + h], 4, fill=PAPER, outline=(150, 140, 115), width=1)
    num_disc(d, x + 14, y + 14, 3, r=11)
    badge(d, x + 30, y + 6, badge_label, h=16)
    text(d, x + 108, y + 8, "KYIV · EASTERN EUROPE · DIPLOMACY", F_B(10), fill=RED)
    scene(d, 3, x + 8, y + 30, 240, 68)
    tx = x + 262
    lines = wrap(d, head, F_B(19), w - 272)
    yy = y + 30
    for ln in lines[:2]:
        text(d, tx, yy, ln, F_B(19))
        yy += 23
    text(d, tx, yy, "\u201cA very careful compromise,\u201d he says. About 08:00 UTC report.", F_R(11), fill=(60, 60, 60))
    text(d, tx, y + h - 16, src, F_R(8), fill=GREY)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # utility bar
    d.rectangle([0, 0, W, 22], fill=NAVY)
    text(d, 10, 4, "THE WORLD IN ONE DAY", F_B(11), fill=(255, 255, 255))
    t = "43 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    text(d, W - 10, 4, t, F_B(11), fill=(255, 220, 100), anchor="ra")
    # masthead
    text(d, W // 2, 26, "Sunday 29 November 2026", F_SERIF(40), fill=NAVY, anchor="ma")
    text(d, W // 2, 74, "Spain swings right, Iran claims 3 tankers hit Hormuz mines, Zelensky offers a front-line ceasefire",
         F_SERIF_IT(15), fill=(90, 40, 40), anchor="ma")
    d.line([10, 96, W - 10, 96], fill=NAVY, width=2)
    # UTC strip
    text(d, 10, 101, "SUNDAY IN UTC", F_B(10), fill=NAVY)
    xx = 108
    for tm, label in UTC_STRIP:
        text(d, xx, 101, tm, F_B(10), fill=RED)
        xx += int(d.textlength(tm, font=F_B(10))) + 4
        text(d, xx, 101, label, F_R(10))
        xx += int(d.textlength(label, font=F_R(10))) + 16
    d.line([10, 116, W - 10, 116], fill=(180, 170, 145), width=1)
    # region pills, 2 rows of 6
    px, py = 10, 122
    for name, cnt in REGIONS:
        label = f"{name} {cnt}"
        wdt = int(d.textlength(label, font=F_B(9))) + 12
        if px + wdt > W - 10:
            px, py = 10, py + 17
        rrect(d, [px, py, px + wdt, py + 14], 7, fill=(255, 255, 255), outline=(150, 140, 115))
        text(d, px + 6, py + 2, label, F_B(9), fill=NAVY)
        px += wdt + 6
    # hero row 1: Spain 50% + Hormuz 50%
    hero_spain(d, CARDS[0], 8, 158, 500, 178)
    hero_hormuz(d, CARDS[1], 516, 158, 500, 178)
    # hero row 2: Zelensky full width
    hero_zelensky(d, CARDS[2], 8, 342, 1008, 102)
    # cards 4-13: 5 cols x 2 rows
    for i, c in enumerate(CARDS[3:]):
        col, row = i % 5, i // 5
        grid_card(d, c, 8 + col * 202, 450 + row * 132, 196, 128)
    # KPI strip
    ky = 714
    d.rectangle([8, ky, W - 8, ky + 24], fill=NAVY)
    seg = (W - 16) / 6
    for i, (num, label) in enumerate(KPI):
        cx = 8 + seg * i + seg / 2
        tw = d.textlength(num, font=F_B(13))
        lw = d.textlength(label, font=F_R(9))
        sx = cx - (tw + 4 + lw) / 2
        text(d, sx, ky + 4, num, F_B(13), fill=(255, 220, 100))
        text(d, sx + tw + 4, ky + 7, label, F_R(9), fill=(255, 255, 255))
    # ALSO header
    text(d, 8, 746, "ALSO ON SUNDAY 29 NOVEMBER", F_B(13), fill=NAVY)
    text(d, 340, 748, "30 more stories, each with its source", F_R(10), fill=GREY)
    # ALSO list, 2 columns x 15 rows
    for i, (num, item, src) in enumerate(BRIEFS):
        col, row = i // 15, i % 15
        bx = 8 + col * 332
        by = 768 + row * 12
        text(d, bx, by, f"{num}", F_B(9), fill=RED)
        text(d, bx + 20, by, item, F_R(9))
        iw = d.textlength(item, font=F_R(9))
        text(d, bx + 20 + iw + 4, by, f"({src})", F_R(8), fill=GREY)
    # map top-right of ALSO area
    text(d, 680, 746, "WHERE IT HAPPENED", F_B(13), fill=NAVY)
    text(d, 900, 748, "pins = picture numbers", F_R(9), fill=GREY)
    draw_map(d, 680, 766, 336, 118)
    # map legend: pin names in 2 columns
    for i, (name, lon, lat) in enumerate(PINS):
        col, row = i // 7, i % 7
        lx = 680 + col * 168
        ly = 890 + row * 9
        text(d, lx, ly, f"{i+1} {name}", F_R(8), fill=(60, 60, 60))
    # DATE CHECK
    d.rectangle([8, 952, W - 8, 978], outline=RED, width=2)
    d.rectangle([10, 954, 92, 976], fill=RED)
    text(d, 14, 957, "DATE CHECK", F_B(10), fill=(255, 255, 255))
    text(d, 100, 957, "Not Sunday's news — Sat 28: Taiwan elections · Victoria votes · Kunar blast · Myanmar strikes · LA quake · Libertadores final · Falklands ruling.  Mon 30: Duterte ICC trial opens.",
         F_R(10))
    # footer HOW SURE
    d.rectangle([8, 984, W - 8, 1018], fill=(235, 230, 215), outline=(150, 140, 115))
    text(d, 14, 989, "HOW SURE", F_B(10), fill=NAVY)
    lx = 92
    for label, desc in [("OFFICIAL", "an authority's word"), ("CONFIRMED", "2+ outlets"),
                        ("REPORTED", "witnesses or one outlet"), ("CLAIM", "one side, unverified")]:
        wdt = int(d.textlength(label, font=F_B(9))) + 8
        d.rectangle([lx, 989, lx + wdt, 1003], fill=BADGE[label])
        text(d, lx + 4, 991, label, F_B(9), fill=(255, 255, 255))
        lx += wdt + 4
        text(d, lx, 991, desc, F_R(9), fill=(60, 60, 60))
        lx += int(d.textlength(desc, font=F_R(9))) + 12
    text(d, 14, 1005, "Times are UTC. \u2018Sun 29 Nov\u2019 = hour not reported · all scenes are drawn · 43 stories · 12 regions",
         F_R(8), fill=GREY)
    return img


if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "entry.png")
    img = render()
    img.save(out, "PNG", optimize=True)
    print("saved", out, img.size, os.path.getsize(out), "bytes")
