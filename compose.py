#!/usr/bin/env python3
"""Front page for Sunday 6 December 2026: 'The World in One Day'.

Renders a 1024x1024 newspaper front page from the verified story
slate: black masthead, Fort Hood hero photograph with a serif
headline band on its foot, a three-panel Top Stories rail, then a
three-column measured grid carrying the remaining stories under red
section bars. Photo panels put the headline on a solid band across
the foot of the photo; every story gets a short label (ten words at
most, carrying its key figure) and a Source · date line, all sized
to stay readable when the page is shrunk to a 300px thumbnail.
Column breaks are picked by minimising the tallest column. The
finished page is palette-quantised to at most 1 MiB.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
SCENE_DIR = os.path.join(BASE, "..", "news-image-20261206-scenes")
OUT_PATH = os.path.join(BASE, "entry.png")

PAGE = 1024
EDGE = 10
GAP = 8
COLS = 3
COL_W = (PAGE - 2 * EDGE - (COLS - 1) * GAP) // COLS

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


F_TITLE = load_font(SERIF_BOLD, 31)
F_SUBTITLE = load_font(COND_BOLD, 13)
F_STAND = load_font(COND_REG, 14.5)
F_HEROSRC = load_font(COND_REG, 10.5)
F_STATS = load_font(COND_BOLD, 12.5)
F_SECTION = load_font(COND_BOLD, 11.5)
F_HEAD = load_font(COND_BOLD, 15)
F_LABEL = load_font(COND_REG, 11.5)
F_SOURCE = load_font(COND_REG, 10)
F_NUMBERS = load_font(COND_BOLD, 9.8)
F_FOOTER = load_font(COND_BOLD, 10.5)

HEAD_LH = 15.2
LABEL_LH = 11.5
SOURCE_LH = 9.5
STORY_PAD = 1.5
BAR_H = 12
BAR_GAP = 1.5

PHOTO_H = 72          # grid/rail photo block, headline band included
BAND_H = 19           # headline band across the photo foot
MAST_H = 42
HERO_H = 164
HERO_BAND_H = 46
STAND_H = 20
STAT_H = 16
NUMBERS_H = 15
FOOTER_H = 14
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
# Each story: (headline, label of <=10 words with key figure,
#              "Source · date", scene name or None, photo focus_y)

RAIL = [
    ("REKO DIQ SIEGE: 8 HOSTAGES KILLED",
     "8 killed, 7 attackers dead; BLF claims 56 — unverified",
     "AP/Reuters · 5 Dec", "rekodiq", 0.45),
    ("FUJIAN TUNNEL FIRE KILLS 26",
     "Truck fire Fri 11:50pm; 22 dead at scene, 4 hospital",
     "CCTV/Xinhua · 5 Dec", "fujian-tunnel", 0.4),
    ("HORMUZ: FIVE TANKERS ABLAZE?",
     "Iran claims 5 ablaze — unverified; UKMTO logs 4 incidents",
     "Al Jazeera/UKMTO · 6 Dec", "hormuz-tanker", 0.45),
]

SECTIONS = [
    ("EUROPE", [
        ("KYIV HOMES HIT AGAIN",
         "Saturday missile strike; fifth straight day of strikes",
         "AP · 5 Dec", "kyiv", 0.42),
        ("MI6: 600,000+ RUSSIANS KILLED",
         ">1.6M casualties; Russia took just over 0.3% this year",
         "AP · 5 Dec", None, 0.5),
        ("MIAMI TALKS SEEK UKRAINE DEAL",
         "Dmitriev meets Witkoff, Kushner Saturday; no Kyiv–Moscow meet",
         "AP/Reuters · 6 Dec", None, 0.5),
        ("SAROV BLAST KILLS FIVE",
         "Munitions-shop blast Thu; officials say no radiation release",
         "AP · 4 Dec", None, 0.5),
        ("ITALY STRIKE STOPS TRAINS",
         "24-hour general strike Friday over wages, living costs",
         "Independent · 4 Dec", None, 0.5),
        ("CHINA FIRED SATELLITE WEAPON",
         "October test hit Earth-launched missile; three sources say",
         "Reuters · 5 Dec", None, 0.5),
    ]),
    ("MIDDLE EAST", [
        ("DOHA: HORMUZ-FOR-ENRICHMENT",
         "Guterres: reopen Hormuz, accept inspected 3.75% enrichment",
         "Guardian/AP · 5 Dec", "doha", 0.35),
        ("MISSILE HITS FARASAN PORT",
         "Pier hit Sat, no casualties; Sanaa raids: 12 hurt, attributed",
         "Reuters/SPA · 5 Dec", "farasan", 0.45),
        ("EISENKOT DEADLINE SUNDAY",
         "Mandate expires midnight; blocs 53–48–19, 61 needed",
         "Al Jazeera · 5 Dec", None, 0.5),
        ("GAZA TENT CAMPS FLOODED",
         "22,000 tents flooded; ~1.4M displaced; 570+ meningitis cases",
         "WHO · 5 Dec", "gaza", 0.4),
        ("EIGHT KILLED IN GAZA STRIKES",
         "Overnight strikes hit Gaza City, Deir al-Balah",
         "AP · 5 Dec", None, 0.5),
        ("F-16 DOWN NEAR HORMUZ",
         "Pilot rescued by drone boat; Iran claims friendly fire",
         "CENTCOM/AP · 5 Dec", None, 0.5),
    ]),
    ("ASIA-PACIFIC", [
        ("SARA DUTERTE TESTIFIES",
         "Day 49: VP answers on wealth; vote tentatively Dec 17",
         "ABS-CBN · 4 Dec", None, 0.5),
        ("INDIA HIKES RATES TO 6%",
         "Half-point rise 5.50 to 6.00%; sixth hike, highest since 2019",
         "RBI · 4 Dec", None, 0.5),
        ("YOON TERM CUT TO 23 YEARS",
         "Appeals court cuts ex-president's 30-year drone-case term",
         "Yonhap · 4 Dec", None, 0.5),
        ("SINGAPORE–MALAYSIA RETREAT",
         "13th retreat: waters deal exchanged; RTS Link early 2027",
         "PMO Singapore · 5 Dec", None, 0.5),
        ("TSMC BREAKS GROUND IN ARIZONA",
         "Fifth fab: $265B invested; 40,000 construction jobs",
         "Reuters · 5 Dec", None, 0.5),
        ("ODISHA BOOTLEG LIQUOR: 15 DEAD",
         "15 dead from suspected bootleg liquor",
         "PTI · 5 Dec", None, 0.5),
    ]),
    ("AFRICA", [
        ("GAMBIA VOTES WITH MARBLES",
         "1,146,474 voters, 7 drums; poll: Barrow 37.9%, Darboe 24.2%",
         "Reuters · 5 Dec", "gambia", 0.45),
        ("CONGO EBOLA: 12,550 CASES",
         "6,209 deaths by Dec 2; trial vaccines began Nov 30",
         "WHO · 4 Dec", None, 0.5),
        ("NIGERIA REPRISALS KILL 52+",
         "AFP 52+ dead, Reuters 40+; ~200 homes burned",
         "AFP/Reuters · 4 Dec", None, 0.5),
        ("EL FASHER EMPTIES",
         "Fewer than 70,000 people remain in El Fasher",
         "UN · 3 Dec", None, 0.5),
    ]),
    ("AMERICAS", [
        ("TRUMP DEFENDS IRAN WAR",
         "First sitting president at Reagan forum; seeks $1.5T package",
         "AP · 5 Dec", None, 0.5),
        ("WALTZ TO PRESS SECRETARY",
         "UN ambassador named press secretary from Jan 1",
         "AP · 5 Dec", None, 0.5),
        ("US PAYROLLS FALL 6,000",
         "November -6,000 vs +90,000 expected; jobless 4.0%",
         "BLS/AP · 5 Dec", None, 0.5),
        ("BITCOIN $43,317; NVIDIA PROBED",
         "BTC low $40,833; Nvidia -7.8% to $138.81 Friday",
         "Finnhub/Reuters · 6 Dec", "bitcoin", 0.4),
        ("BOLTON JAILED SIX MONTHS",
         "Ex-adviser gets 6 months plus $2.25M fine",
         "AP · 5 Dec", None, 0.5),
        ("STONES THROWN AT MACHADO",
         "Convoy hit Saturday; no injuries; González joined pilgrimage",
         "Reuters · 5 Dec", "venezuela", 0.4),
    ]),
    ("OCEANIA & SPORT", [
        ("BOUGAINVILLE BID REJECTED 81–25",
         "PNG refused ratify 2019 vote: 97.7% for independence",
         "Guardian/ABC · 5 Dec", None, 0.5),
        ("HADJAR TAKES MAIDEN F1 POLE",
         "1:23.956 in Abu Dhabi; champion Antonelli second, +0.117",
         "FIA · 5 Dec", "f1", 0.5),
        ("CHESS GAME 10 ON SUNDAY",
         "Sindarov leads Gukesh 5½–3½; Game 10, 15:00 Geneva",
         "FIDE · 6 Dec", "chess", 0.42),
    ]),
]

HERO_HEADLINE = "FIRST US MILITARY EXECUTION SINCE 1961"
HERO_STAND = ("Former Army Maj. Nidal Hasan was executed by firing squad Saturday "
              "at Fort Hood, Texas — the first US military execution in 65 years.")
HERO_SOURCE = "Reuters/AP · 5 Dec"
HERO_STATS = ("1:17 PM CST SATURDAY  ·  14 VOLUNTEERS  ·  55 WITNESSES  ·  "
              "13 KILLED, 32 WOUNDED IN 2009")
NUMBERS_LINE = ("SUNDAY IN NUMBERS — 65 years since last US military execution · "
                "26 dead in Fujian tunnel · 8 hostages killed at Reko Diq · "
                "5 tankers ablaze — Iran claims, unverified · BTC $43,317 · "
                "1,146,474 Gambian voters · 600,000+ Russian troops killed (MI6)")
FOOTER_LINE = ("Every story dated 3–6 December 2026; weekend events first reported "
               "5–6 December. Attributed claims kept attributed.")


# -------------------------------------------------------------- measure
def story_height(draw, story):
    head, label, source, scene, _fy = story
    h = (len(wrap_lines(draw, label, F_LABEL, COL_W)) * LABEL_LH
         + len(wrap_lines(draw, source, F_SOURCE, COL_W)) * SOURCE_LH
         + STORY_PAD)
    if scene:
        return PHOTO_H + 1 + h
    return len(wrap_lines(draw, head, F_HEAD, COL_W)) * HEAD_LH + h


def plan_grid(draw):
    """Split the flattened section list into three columns, keeping
    reading order, so the tallest column is as short as possible."""
    flat = [(name, s) for name, stories in SECTIONS for s in stories]
    heights = [story_height(draw, s) for _n, s in flat]

    def segment(a, b):
        total, prev = 0.0, None
        for k in range(a, b):
            if flat[k][0] != prev:
                total += BAR_H + BAR_GAP
                prev = flat[k][0]
            total += heights[k]
        return total

    best = None
    for i in range(1, len(flat) - 1):
        for j in range(i + 1, len(flat)):
            hs = [segment(0, i), segment(i, j), segment(j, len(flat))]
            if best is None or max(hs) < best[0]:
                best = (max(hs), i, j, hs)
    _mx, i, j, hs = best
    seen = [set(), {flat[k][0] for k in range(i)},
            {flat[k][0] for k in range(j)}]
    bounds = [(0, i), (i, j), (j, len(flat))]
    cols = []
    for c, (a, b) in enumerate(bounds):
        col, prev = [], None
        for k in range(a, b):
            name, s = flat[k]
            col.append((name, name in seen[c] and name != prev, s))
            prev = name
        cols.append(col)
    return cols, hs


# ----------------------------------------------------------------- draw
def draw_photo_panel(img, draw, story, x, y):
    head, label, source, scene, fy = story
    img.paste(fill_crop(scene_image(scene), COL_W, PHOTO_H, fy), (x, int(y)))
    draw = ImageDraw.Draw(img)
    band_y = y + PHOTO_H - BAND_H
    draw.rectangle([x, band_y, x + COL_W, y + PHOTO_H], fill=INK)
    assert draw.textlength(head, font=F_HEAD) <= COL_W - 12, \
        "panel headline too wide: " + head
    draw.text((x + 7, band_y + 1), head, font=F_HEAD, fill=WHITE)
    ty = y + PHOTO_H + 1
    for line in wrap_lines(draw, label, F_LABEL, COL_W):
        draw.text((x, ty), line, font=F_LABEL, fill=BODY)
        ty += LABEL_LH
    for line in wrap_lines(draw, source, F_SOURCE, COL_W):
        draw.text((x, ty), line, font=F_SOURCE, fill=RED)
        ty += SOURCE_LH
    return draw


def draw_text_story(draw, story, x, y):
    head, label, source, _scene, _fy = story
    lines = wrap_lines(draw, head, F_HEAD, COL_W)
    assert len(lines) == 1, "headline wraps: " + head
    draw.text((x, y), lines[0], font=F_HEAD, fill=INK)
    ty = y + HEAD_LH
    for line in wrap_lines(draw, label, F_LABEL, COL_W):
        draw.text((x, ty), line, font=F_LABEL, fill=BODY)
        ty += LABEL_LH
    for line in wrap_lines(draw, source, F_SOURCE, COL_W):
        draw.text((x, ty), line, font=F_SOURCE, fill=RED)
        ty += SOURCE_LH
    return draw


def draw_column(img, draw, col, x, y, avail):
    own, prev = 0.0, None
    for name, _cont, s in col:
        if name != prev:
            own += BAR_H + BAR_GAP
            prev = name
        own += story_height(draw, s)
    extra = min(8, max(0, int(avail - own) // max(1, len(col))))
    prev = None
    for name, cont, s in col:
        if name != prev:
            draw.rectangle([x, y, x + COL_W, y + BAR_H], fill=DEEPRED)
            draw.text((x + 6, y), name + (" (CONT.)" if cont else ""),
                      font=F_SECTION, fill=WHITE)
            y += BAR_H + BAR_GAP
            prev = name
        if s[3]:
            draw = draw_photo_panel(img, draw, s, x, y)
        else:
            draw = draw_text_story(draw, s, x, y)
        y += story_height(draw, s)
        draw.line([x, y + 2.5, x + COL_W, y + 2.5], fill=RULE, width=1)
        y += extra
    return draw, y


def draw_rail(img, draw, y):
    draw.rectangle([EDGE, y, PAGE - EDGE, y + BAR_H], fill=DEEPRED)
    draw.text((EDGE + 6, y), "TOP STORIES", font=F_SECTION, fill=WHITE)
    y += BAR_H + BAR_GAP
    rail_h = PHOTO_H + 1 + LABEL_LH + SOURCE_LH + STORY_PAD
    for idx, story in enumerate(RAIL):
        x = EDGE + idx * (COL_W + GAP)
        draw = draw_photo_panel(img, draw, story, x, y)
        draw.line([x, y + rail_h + 1, x + COL_W, y + rail_h + 1],
                  fill=RULE, width=1)
        if idx < 2:
            vx = x + COL_W + GAP // 2
            draw.line([vx, y, vx, y + rail_h], fill=RULE, width=1)
    return draw, y + rail_h + 4


def fit_serif(draw, text, max_w, start=56, floor=46):
    size = start
    while size > floor and draw.textlength(text, font=load_font(SERIF_COND_BOLD, size)) > max_w:
        size -= 2
    return load_font(SERIF_COND_BOLD, size), size


def build_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)

    total = 1 + len(RAIL) + sum(len(s[1]) for s in SECTIONS)
    panels = 1 + len(RAIL) + sum(1 for sec in SECTIONS for s in sec[1] if s[3])
    print("stories=%d panels=%d" % (total, panels))
    assert total == 35 and panels == 13, (total, panels)
    for story in RAIL + [s for sec in SECTIONS for s in sec[1]]:
        assert len(story[1].split()) <= 10, "label over 10 words: " + story[0]
        assert len(wrap_lines(draw, story[0], F_HEAD, COL_W)) == 1, \
            "headline not one line: " + story[0]
        assert len(wrap_lines(draw, story[1], F_LABEL, COL_W)) == 1, \
            "label wraps: " + story[0]
        assert len(wrap_lines(draw, story[2], F_SOURCE, COL_W)) == 1, \
            "source wraps: " + story[0]

    cols, col_heights = plan_grid(draw)
    rail_total = BAR_H + BAR_GAP + PHOTO_H + 1 + LABEL_LH + SOURCE_LH + STORY_PAD + 4
    grid_top = MAST_H + 3 + HERO_H + STAND_H + STAT_H + rail_total
    avail = GRID_FLOOR - grid_top
    print("column heights:", [round(h, 1) for h in col_heights],
          "avail:", round(avail, 1))
    assert max(col_heights) <= avail, "grid too tall"

    # masthead
    draw.rectangle([0, 0, PAGE, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((PAGE - tw) / 2, 0), title, font=F_TITLE, fill=WHITE)
    sub = "SUNDAY 6 DECEMBER 2026 · 35 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = draw.textlength(sub, font=F_SUBTITLE)
    assert sw <= PAGE - 30
    draw.text(((PAGE - sw) / 2, 28), sub, font=F_SUBTITLE, fill=(230, 230, 230))
    draw.rectangle([0, MAST_H, PAGE, MAST_H + 3], fill=RED)

    # hero
    hy = MAST_H + 3
    img.paste(fill_crop(scene_image("forthood-hero"), PAGE - 2 * EDGE, HERO_H, 0.62),
              (EDGE, hy))
    draw = ImageDraw.Draw(img)
    tag = "LEAD STORY · FORT HOOD, TEXAS"
    tag_w = draw.textlength(tag, font=F_SECTION) + 16
    draw.rectangle([EDGE + 10, hy + 9, EDGE + 10 + tag_w, hy + 28], fill=RED)
    draw.text((EDGE + 18, hy + 11), tag, font=F_SECTION, fill=WHITE)
    band_y = hy + HERO_H - HERO_BAND_H
    draw.rectangle([0, band_y, PAGE, band_y + HERO_BAND_H], fill=INK)
    f_hl, hl_size = fit_serif(draw, HERO_HEADLINE, PAGE - 32)
    print("hero headline pt:", hl_size)
    hw = draw.textlength(HERO_HEADLINE, font=f_hl)
    draw.text(((PAGE - hw) / 2, band_y + (HERO_BAND_H - hl_size) / 2 - 4),
              HERO_HEADLINE, font=f_hl, fill=WHITE)

    # standfirst with source beside it
    sy = hy + HERO_H + 3
    stand_lines = wrap_lines(draw, HERO_STAND, F_STAND, PAGE - 2 * EDGE)
    assert len(stand_lines) == 1, "standfirst wraps"
    stand_w = draw.textlength(stand_lines[0], font=F_STAND)
    src_w = draw.textlength(HERO_SOURCE, font=F_HEROSRC)
    assert stand_w + 16 + src_w <= PAGE - 2 * EDGE, "standfirst + source too wide"
    draw.text((EDGE, sy), stand_lines[0], font=F_STAND, fill=INK)
    draw.text((PAGE - EDGE - src_w, sy + 3), HERO_SOURCE, font=F_HEROSRC, fill=RED)

    # hero stat strip
    sty = hy + HERO_H + STAND_H
    draw.rectangle([0, sty, PAGE, sty + STAT_H], fill=RED)
    stw = draw.textlength(HERO_STATS, font=F_STATS)
    assert stw <= PAGE - 20, "stat strip too wide"
    draw.text(((PAGE - stw) / 2, sty + 2), HERO_STATS, font=F_STATS, fill=WHITE)

    # rail + grid
    gy = sty + STAT_H
    draw, gy = draw_rail(img, draw, gy)
    print("columns top:", round(gy, 1), "floor:", GRID_FLOOR)
    for i, col in enumerate(cols):
        x = EDGE + i * (COL_W + GAP)
        draw, y_end = draw_column(img, draw, col, x, gy, GRID_FLOOR - gy)
        print("col %d ends %.1f" % (i, y_end))
        assert y_end <= GRID_FLOOR + 2, "column overflow"
        if i < COLS - 1:
            vx = x + COL_W + GAP // 2
            draw.line([vx, gy, vx, GRID_FLOOR - 2], fill=RULE, width=1)

    # numbers strip + footer
    draw.rectangle([0, GRID_FLOOR, PAGE, GRID_FLOOR + NUMBERS_H], fill=STRIP)
    draw.line([0, GRID_FLOOR, PAGE, GRID_FLOOR], fill=RED, width=2)
    nw = draw.textlength(NUMBERS_LINE, font=F_NUMBERS)
    assert nw <= PAGE - 16, "numbers line too wide: %d" % nw
    draw.text(((PAGE - nw) / 2, GRID_FLOOR + 2), NUMBERS_LINE,
              font=F_NUMBERS, fill=INK)
    draw.rectangle([0, GRID_FLOOR + NUMBERS_H, PAGE, PAGE], fill=INK)
    fw = draw.textlength(FOOTER_LINE, font=F_FOOTER)
    assert fw <= PAGE - 16, "footer too wide"
    draw.text(((PAGE - fw) / 2, GRID_FLOOR + NUMBERS_H + 2), FOOTER_LINE,
              font=F_FOOTER, fill=WHITE)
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
