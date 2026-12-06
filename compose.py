#!/usr/bin/env python3
"""Front page for Sunday 6 December 2026: 'The World in One Day'.

Renders a 1024x1024 newspaper front page from the verified story
slate: black masthead with a Sunday dateline strip, Fort Hood hero
photograph with a large serif headline band, three big Top Stories
photo panels, two rows of tall photo panels, then headline-led
briefs in two wide columns under red section bars. Photo panels
are 329px wide with a 90px photo and a 17pt headline band; every
story carries a label of at most eight words with its key figure
and a Source · date attribution, sized to stay readable when the
page is shrunk to a 300px thumbnail. Sunday deadlines and fixtures
are marked with a diamond. The finished page is palette-quantised
to at most 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
SCENE_DIR = os.path.join(BASE, "..", "news-image-20261206-scenes")
OUT_PATH = os.path.join(BASE, "entry.png")

PAGE = 1024
EDGE = 8
GAP = 10
PHOTO_W = (PAGE - 2 * EDGE - 2 * GAP) // 3   # 329px photo panels
BRIEF_W = (PAGE - 2 * EDGE - GAP) // 2       # 499px brief columns

PAPER = (250, 247, 240)
INK = (20, 20, 20)
BODY = (56, 56, 60)
RED = (163, 31, 31)
DEEPRED = (122, 16, 22)
WHITE = (255, 255, 255)
RULE = (208, 200, 186)
STRIP = (238, 233, 221)

SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_COND_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-CondensedBold.ttf"
COND_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf"
COND_REG = "/usr/share/fonts/truetype/noto/NotoSans-Condensed.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = load_font(SERIF_BOLD, 29)
F_SUBTITLE = load_font(COND_BOLD, 11.5)
F_SUNDAY = load_font(COND_BOLD, 13)
F_STAND = load_font(COND_REG, 13.5)
F_HEROSRC = load_font(COND_REG, 10.5)
F_SECTION = load_font(COND_BOLD, 11.5)
F_TAG = load_font(COND_BOLD, 10)
F_PHOTO_HEAD = load_font(COND_BOLD, 17)
F_BRIEF_HEAD = load_font(COND_BOLD, 14)
F_LABEL = load_font(COND_REG, 12.5)
F_SOURCE = load_font(COND_REG, 10.5)
F_NUMBERS = load_font(COND_BOLD, 11.5)
F_FOOTER = load_font(COND_BOLD, 11)

BRIEF_LH = 15
BRIEF_PAD = 3
PHOTO_LABEL_LH = 15
BAR_H = 16
BAR_GAP = 3

PHOTO_H = 114         # photo block: 90px photo + 24px headline band
BAND_H = 24
MAST_H = 38
RULE_H = 2
SUNDAY_H = 18
HERO_VIS = 78
HERO_BAND_H = 64
HERO_H = HERO_VIS + HERO_BAND_H
STAND_H = 18
NUMBERS_H = 19
FOOTER_H = 19
GRID_FLOOR = PAGE - FOOTER_H - NUMBERS_H


def fill_crop(im, w, h, focus_y=0.5):
    """Scale and centre-crop an image so it exactly fills w x h."""
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    big = im.resize((round(im.width * scale), round(im.height * scale)),
                    Image.LANCZOS)
    left = (big.width - w) // 2
    top = min(max(round((big.height - h) * focus_y), 0), big.height - h)
    return big.crop((left, top, left + w, top + h))


def scene_image(name):
    return Image.open(os.path.join(SCENE_DIR, name + ".jpg"))


def wrap_lines(draw, text, fnt, max_w):
    lines, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textlength(candidate, font=fnt) <= max_w or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------- data
# Each story: (headline, label of <=8 words with key figure,
#              "Source · date", scene name or None, photo focus_y)
# Photo stories add a section tag as a sixth field. A leading
# diamond in a headline marks a Sunday deadline or fixture.

RAIL = [
    ("REKO DIQ SIEGE: 8 HOSTAGES KILLED",
     "7 attackers dead; BLF 56 unverified",
     "AP/Reuters · 5 Dec", "rekodiq", 0.45, "TOP STORY"),
    ("FUJIAN TUNNEL FIRE KILLS 26",
     "22 at scene, 4 hospital; fire 11:50pm",
     "CCTV/Xinhua · 5 Dec", "fujian-tunnel", 0.4, "TOP STORY"),
    ("HORMUZ: 5 ABLAZE? UKMTO LOGS 4",
     "Iran claim unverified; crews safe",
     "Al Jazeera/UKMTO · 6 Dec", "hormuz-tanker", 0.45, "TOP STORY"),
]

PHOTOS = [
    ("KYIV HOMES HIT AGAIN",
     "Saturday strike; fifth straight day",
     "AP · 5 Dec", "kyiv", 0.42, "EUROPE"),
    ("◆ DOHA: HORMUZ FOR 3.75% ENRICHMENT",
     "Guterres offer at 6,750-person forum",
     "Guardian/AP · 5 Dec", "doha", 0.35, "MIDDLE EAST"),
    ("GAZA: 22,000 TENT CAMPS FLOODED",
     "1.4M displaced; 570+ meningitis cases",
     "WHO · 5 Dec", "gaza", 0.4, "MIDDLE EAST"),
    ("◆ GAMBIA: 1,146,474 VOTE BY MARBLE",
     "Poll: Barrow 37.9%, Darboe 24.2%",
     "Reuters · 5 Dec", "gambia", 0.45, "AFRICA"),
    ("◆ HADJAR TAKES MAIDEN F1 POLE",
     "1:23.956; champion Antonelli +0.117",
     "FIA · 5 Dec", "f1", 0.5, "OCEANIA & SPORT"),
    ("◆ CHESS GAME 10 ON SUNDAY",
     "Sindarov 5½–3½ Gukesh; 15:00 Geneva",
     "FIDE · 6 Dec", "chess", 0.42, "OCEANIA & SPORT"),
]

SECTIONS = [
    ("EUROPE", [
        ("MI6: 600,000+ RUSSIANS KILLED",
         ">1.6M casualties; Russia took 0.3% yearly",
         "AP · 5 Dec", None, 0.5),
        ("MIAMI TALKS SEEK UKRAINE DEAL",
         "Witkoff, Kushner meet Dmitriev; no Kyiv–Moscow",
         "AP/Reuters · 6 Dec", None, 0.5),
        ("SAROV BLAST KILLS FIVE",
         "Munitions blast Thu; no radiation, officials say",
         "AP · 4 Dec", None, 0.5),
        ("ITALY STRIKE STOPS TRAINS",
         "24-hour strike Friday over wages, living costs",
         "Independent · 4 Dec", None, 0.5),
        ("CHINA FIRED SATELLITE WEAPON",
         "October test hit missile; three sources say",
         "Reuters · 5 Dec", None, 0.5),
    ]),
    ("MIDDLE EAST", [
        ("MISSILE HITS FARASAN PORT",
         "No casualties; Sanaa raids hurt 12, attributed",
         "Reuters/SPA · 5 Dec", None, 0.5),
        ("◆ EISENKOT DEADLINE SUNDAY",
         "Mandate expires midnight; blocs 53–48–19, 61 needed",
         "Al Jazeera · 5 Dec", None, 0.5),
        ("EIGHT KILLED IN GAZA STRIKES",
         "Hospital officials report 8 killed overnight",
         "AP · 5 Dec", None, 0.5),
        ("F-16 DOWN NEAR HORMUZ",
         "Pilot rescued; Iran claims friendly fire",
         "CENTCOM/AP · 5 Dec", None, 0.5),
    ]),
    ("ASIA-PACIFIC", [
        ("SARA DUTERTE TESTIFIES",
         "Day 49 on wealth; vote tentatively Dec 17",
         "ABS-CBN · 4 Dec", None, 0.5),
        ("INDIA HIKES RATES TO 6%",
         "5.50 to 6.00%; sixth hike, highest since 2019",
         "RBI · 4 Dec", None, 0.5),
        ("YOON TERM CUT TO 23 YEARS",
         "Appeals court cuts 30-year drone-case term",
         "Yonhap · 4 Dec", None, 0.5),
        ("SINGAPORE–MALAYSIA RETREAT",
         "13th retreat; waters deal, RTS Link 2027",
         "PMO Singapore · 5 Dec", None, 0.5),
        ("TSMC FIFTH ARIZONA FAB BREAKS GROUND",
         "$265B; 40,000 construction, 18,000 direct jobs",
         "Reuters · 5 Dec", None, 0.5),
        ("ODISHA BOOTLEG LIQUOR: 15 DEAD",
         "15 dead from suspected bootleg liquor",
         "PTI · 5 Dec", None, 0.5),
    ]),
    ("AFRICA", [
        ("CONGO EBOLA: 12,550 CASES",
         "6,209 deaths; trial vaccines Nov 30",
         "WHO · 4 Dec", None, 0.5),
        ("NIGERIA REPRISALS KILL 52+",
         "AFP 52+, Reuters 40+; ~200 homes burned",
         "AFP/Reuters · 4 Dec", None, 0.5),
        ("EL FASHER EMPTIES",
         "Fewer than 70,000 remain in El Fasher",
         "UN · 3 Dec", None, 0.5),
    ]),
    ("AMERICAS", [
        ("TRUMP DEFENDS IRAN WAR",
         "First sitting president at Reagan forum; $1.5T sought",
         "AP · 5 Dec", None, 0.5),
        ("WALTZ TO PRESS SECRETARY",
         "UN ambassador becomes press secretary Jan 1",
         "AP · 5 Dec", None, 0.5),
        ("US PAYROLLS FALL 6,000",
         "-6,000 vs +90,000 expected; jobless 4.0%",
         "BLS/AP · 5 Dec", None, 0.5),
        ("BITCOIN $43,317; NVIDIA PROBED",
         "Nvidia $138.81, -7.8%; $3B liquidated",
         "Finnhub/Reuters · 6 Dec", None, 0.5),
        ("BOLTON JAILED SIX MONTHS",
         "Ex-adviser: 6 months plus $2.25M fine",
         "AP · 5 Dec", None, 0.5),
        ("STONES THROWN AT MACHADO",
         "No injuries; González joined pilgrimage Saturday",
         "Reuters · 5 Dec", None, 0.5),
    ]),
    ("OCEANIA & SPORT", [
        ("BOUGAINVILLE BID REJECTED 81–25",
         "PNG refused 2019 vote: 97.7% independence",
         "Guardian/ABC · 5 Dec", None, 0.5),
    ]),
]

HERO_HEADLINE = "FIRST US MILITARY EXECUTION SINCE 1961"
HERO_STAND = ("Former Maj. Nidal Hasan executed Sat 1:17 p.m. CST — first in 65 years; "
              "14 volunteers, 55 witnesses; 13 killed, 32 wounded in 2009.")
HERO_SOURCE = "Reuters/AP · 5 Dec"
SUNDAY_LINE = ("Eisenkot deadline tonight · F1 finale · Chess Game 10 · "
               "Gambia count · Doha day 2")
NUMBERS_LINE = ("SUNDAY IN NUMBERS — 65 years · 26 Fujian dead · 8 Reko Diq hostages · "
                "Iran claims 5 tankers, unverified · BTC $43,317 · "
                "1,146,474 Gambian voters · 600,000+ Russian troops killed (MI6)")
FOOTER_TEXT = ("Weekend events first reported 5–6 December 2026; "
               "Sunday’s deadlines and fixtures marked ")


# -------------------------------------------------------------- measure
DIAMOND_W = 14  # drawn diamond plus following gap


def split_diamond(head):
    if head.startswith("◆ "):
        return True, head[2:]
    return False, head


def brief_tokens(story):
    head, label, source, _scene, _fy = story
    diamond, clean = split_diamond(head)
    tokens = []
    if diamond:
        tokens.append(("◆", F_BRIEF_HEAD, RED))
    tokens += [(w, F_BRIEF_HEAD, INK) for w in clean.split()]
    tokens.append(("—", F_LABEL, BODY))
    tokens += [(w, F_LABEL, BODY) for w in label.split()]
    tokens.append((source, F_SOURCE, RED))
    return tokens


def wrap_tokens(draw, tokens, max_w):
    lines, line, width = [], [], 0.0
    for word, fnt, color in tokens:
        if word == "◆":
            w = DIAMOND_W
        else:
            w = draw.textlength(word, font=fnt)
        space = draw.textlength(" ", font=fnt) if line else 0.0
        if line and width + space + w > max_w:
            lines.append(line)
            line, width = [(word, fnt, color, w)], w
        else:
            line.append((word, fnt, color, w))
            width += space + w
    if line:
        lines.append(line)
    return lines


def brief_height(draw, story):
    return len(wrap_tokens(draw, brief_tokens(story), BRIEF_W)) * BRIEF_LH + BRIEF_PAD


def photo_label_width(draw, story):
    _head, label, source, _scene, _fy, _tag = story
    return (draw.textlength(label, font=F_LABEL)
            + draw.textlength(" — ", font=F_LABEL)
            + draw.textlength(source, font=F_SOURCE))


def plan_briefs(draw):
    """Split the flattened brief list into two columns, keeping
    reading order, so the tallest column is as short as possible."""
    flat = [(name, s) for name, stories in SECTIONS for s in stories]
    heights = [brief_height(draw, s) for _n, s in flat]

    def segment(a, b):
        total, prev = 0.0, None
        for k in range(a, b):
            if flat[k][0] != prev:
                total += BAR_H + BAR_GAP
                prev = flat[k][0]
            total += heights[k]
        return total

    best = None
    for i in range(1, len(flat)):
        hs = [segment(0, i), segment(i, len(flat))]
        if best is None or max(hs) < best[0]:
            best = (max(hs), i, hs)
    _mx, i, hs = best
    seen_right = {flat[k][0] for k in range(i)}
    cols = []
    for a, b in [(0, i), (i, len(flat))]:
        col, prev = [], None
        for k in range(a, b):
            name, s = flat[k]
            cont = a > 0 and name in seen_right and name != prev
            col.append((name, cont, s))
            prev = name
        cols.append(col)
    return cols, hs


# ----------------------------------------------------------------- draw
def draw_diamond(draw, x, y, size, color):
    draw.polygon([(x + size / 2, y), (x + size, y + size / 2),
                  (x + size / 2, y + size), (x, y + size / 2)], fill=color)


def draw_photo_panel(img, draw, story, x, y):
    head, label, source, scene, fy, tag = story
    img.paste(fill_crop(scene_image(scene), PHOTO_W, PHOTO_H, fy), (x, int(y)))
    draw = ImageDraw.Draw(img)
    tag_w = draw.textlength(tag, font=F_TAG) + 14
    draw.rectangle([x + 8, y + 8, x + 8 + tag_w, y + 24], fill=RED)
    draw.text((x + 15, y + 10), tag, font=F_TAG, fill=WHITE)
    band_y = y + PHOTO_H - BAND_H
    draw.rectangle([x, band_y, x + PHOTO_W, y + PHOTO_H], fill=INK)
    diamond, clean = split_diamond(head)
    tx = x + 7
    if diamond:
        draw_diamond(draw, tx, band_y + 7, 10, (255, 210, 90))
        tx += DIAMOND_W
    assert draw.textlength(clean, font=F_PHOTO_HEAD) <= PHOTO_W - 12 - (DIAMOND_W if diamond else 0), \
        "panel headline too wide: " + head
    draw.text((tx, band_y + 2), clean, font=F_PHOTO_HEAD, fill=WHITE)
    ty = y + PHOTO_H + 1
    assert photo_label_width(draw, story) <= PHOTO_W, \
        "photo label too wide: " + head
    draw.text((x, ty), label + " —", font=F_LABEL, fill=BODY)
    sx = x + draw.textlength(label + " — ", font=F_LABEL)
    draw.text((sx, ty + 2), source, font=F_SOURCE, fill=RED)
    return draw


def draw_photo_row(img, draw, stories, y):
    row_h = PHOTO_H + 1 + PHOTO_LABEL_LH
    for idx, story in enumerate(stories):
        x = EDGE + idx * (PHOTO_W + GAP)
        draw = draw_photo_panel(img, draw, story, x, y)
        if idx < len(stories) - 1:
            vx = x + PHOTO_W + GAP // 2
            draw.line([vx, y, vx, y + row_h], fill=RULE, width=1)
    draw.line([EDGE, y + row_h + 2, PAGE - EDGE, y + row_h + 2],
              fill=RULE, width=1)
    return draw, y + row_h + 5


def draw_brief(draw, story, x, y):
    lines = wrap_tokens(draw, brief_tokens(story), BRIEF_W)
    assert len(lines) <= 2, "brief over two lines: " + story[0]
    ty = y
    for line in lines:
        tx = x
        for idx, (word, fnt, color, w) in enumerate(line):
            if idx:
                tx += draw.textlength(" ", font=fnt)
            if word == "◆":
                draw_diamond(draw, tx, ty + 3, 9, RED)
            else:
                dy = 2 if fnt is F_SOURCE else 0
                draw.text((tx, ty + dy), word, font=fnt, fill=color)
            tx += w
        ty += BRIEF_LH
    return draw


def draw_brief_column(draw, col, x, y, avail):
    own, prev = 0.0, None
    for name, _cont, s in col:
        if name != prev:
            own += BAR_H + BAR_GAP
            prev = name
        own += brief_height(draw, s)
    extra = min(6, max(0, int(avail - own) // max(1, len(col))))
    prev = None
    for name, cont, s in col:
        if name != prev:
            draw.rectangle([x, y, x + BRIEF_W, y + BAR_H], fill=DEEPRED)
            draw.text((x + 7, y + 2), name + (" (CONTINUED)" if cont else ""),
                      font=F_SECTION, fill=WHITE)
            y += BAR_H + BAR_GAP
            prev = name
        draw = draw_brief(draw, s, x, y)
        y += brief_height(draw, s) + extra
    return draw, y


def fit_serif(draw, text, max_w, start=60, floor=54):
    size = start
    while size > floor and draw.textlength(text, font=load_font(SERIF_COND_BOLD, size)) > max_w:
        size -= 1
    return load_font(SERIF_COND_BOLD, size), size


def build_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)

    briefs = [s for sec in SECTIONS for s in sec[1]]
    total = 1 + len(RAIL) + len(PHOTOS) + len(briefs)
    panels = 1 + len(RAIL) + len(PHOTOS)
    print("stories=%d panels=%d briefs=%d" % (total, panels, len(briefs)))
    assert total == 35 and panels == 10, (total, panels)
    for story in RAIL + PHOTOS + briefs:
        assert len(story[1].split()) <= 8, "label over 8 words: " + story[0]
    for story in RAIL + PHOTOS:
        _d, clean = split_diamond(story[0])
        assert draw.textlength(clean, font=F_PHOTO_HEAD) <= PHOTO_W - 12, \
            "panel headline too wide: " + story[0]
        assert photo_label_width(draw, story) <= PHOTO_W, \
            "photo label too wide: " + story[0]
    for story in briefs:
        assert len(wrap_tokens(draw, brief_tokens(story), BRIEF_W)) <= 2, \
            "brief over two lines: " + story[0]

    cols, col_heights = plan_briefs(draw)
    row_h = PHOTO_H + 1 + PHOTO_LABEL_LH + 5
    briefs_top = MAST_H + RULE_H + SUNDAY_H + HERO_H + STAND_H + 3 * row_h
    avail = GRID_FLOOR - briefs_top
    print("brief heights:", [round(h, 1) for h in col_heights],
          "avail:", round(avail, 1), "briefs_top:", round(briefs_top, 1))
    assert max(col_heights) <= avail, "briefs too tall"

    # masthead
    draw.rectangle([0, 0, PAGE, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((PAGE - tw) / 2, 0), title, font=F_TITLE, fill=WHITE)
    sub = "SUNDAY 6 DECEMBER 2026 · 35 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = draw.textlength(sub, font=F_SUBTITLE)
    assert sw <= PAGE - 30
    draw.text(((PAGE - sw) / 2, 25), sub, font=F_SUBTITLE, fill=(230, 230, 230))
    draw.rectangle([0, MAST_H, PAGE, MAST_H + RULE_H], fill=RED)

    # Sunday dateline strip
    sy = MAST_H + RULE_H
    draw.rectangle([0, sy, PAGE, sy + SUNDAY_H], fill=STRIP)
    sun_w = draw.textlength("SUNDAY", font=F_SUNDAY)
    rest_w = draw.textlength(" — " + SUNDAY_LINE, font=F_SUNDAY)
    assert sun_w + rest_w <= PAGE - 24, "Sunday strip too wide"
    sx = (PAGE - sun_w - rest_w) / 2
    draw.text((sx, sy + 2), "SUNDAY", font=F_SUNDAY, fill=RED)
    draw.text((sx + sun_w, sy + 2), " — " + SUNDAY_LINE, font=F_SUNDAY, fill=INK)

    # hero
    hy = sy + SUNDAY_H
    img.paste(fill_crop(scene_image("forthood-hero"), PAGE - 2 * EDGE, HERO_H, 0.62),
              (EDGE, hy))
    draw = ImageDraw.Draw(img)
    tag = "LEAD STORY · FORT HOOD, TEXAS"
    tag_w = draw.textlength(tag, font=F_TAG) + 16
    draw.rectangle([EDGE + 10, hy + 8, EDGE + 10 + tag_w, hy + 24], fill=RED)
    draw.text((EDGE + 18, hy + 10), tag, font=F_TAG, fill=WHITE)
    band_y = hy + HERO_H - HERO_BAND_H
    draw.rectangle([0, band_y, PAGE, band_y + HERO_BAND_H], fill=INK)
    hl_size = 54
    f_hl = load_font(SERIF_COND_BOLD, hl_size)
    raw_w = sum(draw.textlength(ch, font=f_hl) for ch in HERO_HEADLINE)
    track = min(1.0, (PAGE - 40) / raw_w)
    print("hero headline pt:", hl_size, "track:", round(track, 3))
    assert hl_size >= 54 and track >= 0.93, "hero headline does not fit"
    hx = (PAGE - raw_w * track) / 2
    hy_text = band_y + (HERO_BAND_H - hl_size) / 2 - 3
    for ch in HERO_HEADLINE:
        if ch != " ":
            draw.text((hx, hy_text), ch, font=f_hl, fill=WHITE)
        hx += draw.textlength(ch, font=f_hl) * track

    # standfirst with source beside it
    sty = hy + HERO_H + 2
    stand_w = draw.textlength(HERO_STAND, font=F_STAND)
    src_w = draw.textlength(HERO_SOURCE, font=F_HEROSRC)
    assert stand_w + 16 + src_w <= PAGE - 2 * EDGE, "standfirst + source too wide"
    draw.text((EDGE, sty), HERO_STAND, font=F_STAND, fill=INK)
    draw.text((PAGE - EDGE - src_w, sty + 3), HERO_SOURCE, font=F_HEROSRC, fill=RED)

    # photo rows: rail, then two picture rows
    gy = hy + HERO_H + STAND_H
    draw, gy = draw_photo_row(img, draw, RAIL, gy)
    draw, gy = draw_photo_row(img, draw, PHOTOS[0:3], gy)
    draw, gy = draw_photo_row(img, draw, PHOTOS[3:6], gy)
    print("briefs top:", round(gy, 1), "floor:", GRID_FLOOR)
    for i, col in enumerate(cols):
        x = EDGE + i * (BRIEF_W + GAP)
        draw, y_end = draw_brief_column(draw, col, x, gy, GRID_FLOOR - gy)
        print("brief col %d ends %.1f" % (i, y_end))
        assert y_end <= GRID_FLOOR + 2, "brief column overflow"
    vx = EDGE + BRIEF_W + GAP // 2
    draw.line([vx, gy, vx, GRID_FLOOR - 2], fill=RULE, width=1)

    # numbers strip + footer
    draw.rectangle([0, GRID_FLOOR, PAGE, GRID_FLOOR + NUMBERS_H], fill=STRIP)
    draw.line([0, GRID_FLOOR, PAGE, GRID_FLOOR], fill=RED, width=2)
    nw = draw.textlength(NUMBERS_LINE, font=F_NUMBERS)
    assert nw <= PAGE - 16, "numbers line too wide: %d" % nw
    draw.text(((PAGE - nw) / 2, GRID_FLOOR + 3), NUMBERS_LINE,
              font=F_NUMBERS, fill=INK)
    draw.rectangle([0, GRID_FLOOR + NUMBERS_H, PAGE, PAGE], fill=INK)
    fw = draw.textlength(FOOTER_TEXT, font=F_FOOTER) + DIAMOND_W + draw.textlength(".", font=F_FOOTER)
    assert fw <= PAGE - 16, "footer too wide"
    fx = (PAGE - fw) / 2
    fy = GRID_FLOOR + NUMBERS_H + 3
    draw.text((fx, fy), FOOTER_TEXT, font=F_FOOTER, fill=WHITE)
    dx = fx + draw.textlength(FOOTER_TEXT, font=F_FOOTER)
    draw_diamond(draw, dx, fy + 3, 9, (255, 210, 90))
    draw.text((dx + DIAMOND_W, fy), ".", font=F_FOOTER, fill=WHITE)
    return img


def save_within_cap(img):
    for colors in (256, 224, 192, 160, 128, 96):
        img.quantize(colors=colors, method=Image.MEDIANCUT).save(OUT_PATH, optimize=True)
        size = os.path.getsize(OUT_PATH)
        print("colors=%d bytes=%d" % (colors, size))
        if size <= 1048576:
            os.chmod(OUT_PATH, 0o644)
            return size
    raise SystemExit("entry.png still over 1 MiB")


if __name__ == "__main__":
    final_size = save_within_cap(build_page())
    print("wrote", OUT_PATH, final_size)
