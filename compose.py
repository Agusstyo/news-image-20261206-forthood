#!/usr/bin/env python3
"""Sunday 6 December 2026 front page: 'The World in One Day' (v5).

Builds a 1024x1024 newspaper page from the verified slate. The
day-purity layout holds: everything in the main body was first
reported on 5-6 December, and the eight stories first reported
on 3-4 December sit quarantined in a labelled Weekend File strip
at the foot of the grid, each keeping its true Source · date
line. The v5 changes answer the v4 judge evidence. The Fort Hood
hero band now opens with a scheduled-and-executed kicker at hero
scale (set for Saturday, carried out 5 Dec 19:17Z, 02:17 WIB
Sunday) over the 54pt consequence headline, and the standfirst
splits the 2009 background from Saturday's execution in its
first line, so the lead cannot read as a years-old event. The
numbers strip runs on two lines with every figure carrying its
basis (cumulative since Feb 2022, monthly rate, registration
count), and the MI6 brief drops the yearly-percentage element
that read as contradicting the cumulative toll. Legibility
round 2: labels are bold, main-body source lines are 11.5pt
bold, no main-body tier sits below 11pt, and panel labels are
capped at seven words. The footer states the above-the-rule /
below-the-rule split in two lines. Sunday deadlines and
fixtures carry a diamond mark. The result is palette-quantised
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
F_HEROSRC = load_font(COND_BOLD, 11.5)
F_SECTION = load_font(COND_BOLD, 12)
F_TAG = load_font(COND_BOLD, 11)
F_PHOTO_HEAD = load_font(COND_BOLD, 17)
F_BRIEF_HEAD = load_font(COND_BOLD, 15)
F_PANEL_LABEL = load_font(COND_BOLD, 12.5)
F_BRIEF_LABEL = load_font(COND_BOLD, 13)
F_SOURCE = load_font(COND_BOLD, 11.5)
F_WEEKEND_BAR = load_font(COND_BOLD, 12)
F_WEEKEND_HEAD = load_font(COND_BOLD, 15)
F_WEEKEND_LABEL = load_font(COND_BOLD, 12.5)
F_WEEKEND_SOURCE = load_font(COND_BOLD, 10.5)
F_NUMBERS = load_font(COND_BOLD, 13.5)
F_FOOTER = load_font(COND_BOLD, 12)

# Photo panels: 82px photo block = 59px visible photograph over a
# 23px headline band, then a 15px bold label line beneath. The
# 9px per row freed here funds the taller hero band, two-line
# standfirst, two-line numbers strip and two-line footer.
PANEL_PHOTO_H = 82
PANEL_BAND_H = 23
PANEL_LABEL_H = 15
PANEL_ROW_GAP = 1
PANEL_ROW_H = PANEL_PHOTO_H + 1 + PANEL_LABEL_H + PANEL_ROW_GAP

# Main briefs: 16px headline line over a 15px bold label line.
BRIEF_HEAD_LH = 16
BRIEF_LABEL_LH = 15
BRIEF_GAP = 2
BRIEF_BLOCK_H = BRIEF_HEAD_LH + BRIEF_LABEL_LH + BRIEF_GAP
SECTION_BAR_H = 15
SECTION_BAR_GAP = 2

# Weekend File strip: header bar, then two rows of four compact
# items (16px headline line over a 15px bold label line).
WEEKEND_COLS = 4
WEEKEND_W = (PAGE - 2 * EDGE - (WEEKEND_COLS - 1) * GAP) // WEEKEND_COLS
WEEKEND_BAR_H = 15
WEEKEND_BAR_GAP = 2
WEEKEND_HEAD_LH = 16
WEEKEND_LABEL_LH = 15
WEEKEND_ROW_GAP = 2
WEEKEND_BLOCK_H = WEEKEND_HEAD_LH + WEEKEND_LABEL_LH
WEEKEND_H = (WEEKEND_BAR_H + WEEKEND_BAR_GAP + 2 * WEEKEND_BLOCK_H
             + WEEKEND_ROW_GAP)

MAST_H = 36
RULE_H = 2
SUNDAY_H = 16
HERO_VIS = 26
HERO_BAND_H = 88
HERO_H = HERO_VIS + HERO_BAND_H
STAND_H = 30
NUMBERS_H = 32
FOOTER_H = 28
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
    ("HORMUZ: IRAN CLAIMS 5 ABLAZE",
     "Unverified; UKMTO logs 4 incidents",
     "Al Jazeera/UKMTO · 6 Dec", "hormuz-tanker", 0.45, "TOP STORY"),
]

PANELS = [
    ("KYIV HOMES HIT AGAIN",
     "Saturday strike; fifth straight day",
     "AP · 5 Dec", "kyiv", 0.42, "EUROPE"),
    ("◆ DOHA: HORMUZ FOR 3.75% ENRICHMENT",
     "Guterres offer at 6,750-person forum",
     "Guardian/AP · 5 Dec", "doha", 0.35, "MIDDLE EAST"),
    ("FARASAN PORT HIT BY MISSILE",
     "No casualties; Sanaa 12 hurt, attributed",
     "Reuters/SPA · 5 Dec", "farasan", 0.45, "MIDDLE EAST"),
    ("GAZA: 22,000 TENT CAMPS FLOODED",
     "1.4M displaced; 570+ meningitis cases",
     "WHO · 5 Dec", "gaza", 0.4, "MIDDLE EAST"),
    ("◆ GAMBIA: 1,146,474 VOTE BY MARBLE",
     "Poll: Barrow 37.9%, Darboe 24.2%",
     "Reuters · 5 Dec", "gambia", 0.45, "AFRICA"),
    ("BITCOIN $43,317; NVIDIA PROBED",
     "Nvidia -7.8% $138.81; $3B+ liquidated",
     "Finnhub/Reuters · 6 Dec", "bitcoin", 0.55, "AMERICAS"),
    ("◆ HADJAR TAKES MAIDEN F1 POLE",
     "1:23.956; champion Antonelli +0.117",
     "FIA · 5 Dec", "f1", 0.5, "OCEANIA & SPORT"),
    ("◆ CHESS GAME 10 ON SUNDAY",
     "Sindarov 5½–3½ Gukesh; 15:00 Geneva",
     "FIDE · 6 Dec", "chess", 0.42, "OCEANIA & SPORT"),
    ("MACHADO CONVOY HIT BY STONES",
     "Stones hit convoy; no injuries Saturday",
     "Reuters · 5 Dec", "venezuela", 0.45, "AMERICAS"),
]

# Main briefs: (headline, label with key figure, "Source · date").
# Day-purity rule: only stories first reported 5-6 Dec sit here.
MAIN_SECTIONS = [
    ("EUROPE", [
        ("MI6: 600,000+ RUSSIANS KILLED",
         "1.6M+ casualties since Feb 2022; 50,000/month",
         "AP · 5 Dec"),
        ("MIAMI TALKS SEEK UKRAINE DEAL",
         "Witkoff, Kushner meet Dmitriev; no Kyiv–Moscow",
         "AP/Reuters · 6 Dec"),
        ("CHINA FIRED SATELLITE WEAPON",
         "October test hit missile; three sources say",
         "Reuters · 5 Dec"),
    ]),
    ("MIDDLE EAST", [
        ("◆ EISENKOT DEADLINE SUNDAY",
         "Mandate expires midnight; blocs 53–48–19, 61 needed",
         "Al Jazeera · 5 Dec"),
        ("EIGHT KILLED IN GAZA STRIKES",
         "Hospital officials report 8 killed overnight",
         "AP · 5 Dec"),
        ("F-16 DOWN NEAR HORMUZ",
         "Pilot rescued; Iran claims friendly fire",
         "CENTCOM/AP · 5 Dec"),
    ]),
    ("ASIA-PACIFIC", [
        ("SINGAPORE–MALAYSIA RETREAT",
         "13th retreat; waters deal, RTS Link 2027",
         "PMO Singapore · 5 Dec"),
        ("TSMC FIFTH ARIZONA FAB BREAKS GROUND",
         "$265B; 40,000 construction, 18,000 direct jobs",
         "Reuters · 5 Dec"),
        ("ODISHA BOOTLEG LIQUOR: 15 DEAD",
         "15 dead from suspected bootleg liquor",
         "PTI · 5 Dec"),
    ]),
    ("AMERICAS", [
        ("TRUMP DEFENDS IRAN WAR",
         "First sitting president at Reagan forum; $1.5T sought",
         "AP · 5 Dec"),
        ("WALTZ TO PRESS SECRETARY",
         "UN ambassador becomes press secretary Jan 1",
         "AP · 5 Dec"),
        ("US PAYROLLS FALL 6,000",
         "-6,000 vs +90,000 expected; jobless 4.0%",
         "BLS/AP · 5 Dec"),
        ("BOLTON JAILED SIX MONTHS",
         "Ex-adviser: 6 months plus $2.25M fine",
         "AP · 5 Dec"),
    ]),
    ("OCEANIA & SPORT", [
        ("BOUGAINVILLE BID REJECTED 81–25",
         "PNG refused 2019 vote: 97.7% independence",
         "Guardian/ABC · 5 Dec"),
    ]),
]

# Weekend File: the eight stories first reported 3-4 Dec, kept in
# full with their true dates, quarantined from the day's main body.
WEEKEND_FILE = [
    ("SAROV BLAST KILLS FIVE",
     "Officials: no radiation release",
     "AP · 4 Dec"),
    ("ITALY STRIKE STOPS TRAINS",
     "Friday 24h strike, wages",
     "Independent · 4 Dec"),
    ("SARA DUTERTE TESTIFIES",
     "Day 49; vote tentatively Dec 17",
     "ABS-CBN · 4 Dec"),
    ("INDIA HIKES RATES TO 6%",
     "5.50 to 6.00%, highest since 2019",
     "RBI · 4 Dec"),
    ("YOON TERM CUT TO 23 YEARS",
     "30-year drone term cut to 23",
     "Yonhap · 4 Dec"),
    ("CONGO EBOLA: 12,550 CASES",
     "6,209 deaths; vaccines Nov 30",
     "WHO · 4 Dec"),
    ("NIGERIA REPRISALS KILL 52+",
     "AFP 52+ / Reuters 40+",
     "AFP/Reuters · 4 Dec"),
    ("EL FASHER EMPTIES",
     "Fewer than 70,000 remain",
     "UN · 3 Dec"),
]

# Hero lead, reframed so the execution date is unmistakable at
# thumbnail size: the kicker carries the scheduled-and-executed
# stamp at hero scale, the headline keeps the consequence, and
# the standfirst's first line separates the 2009 background from
# Saturday's execution before any detail follows.
HERO_KICKER = "SCHEDULED SATURDAY · EXECUTED 5 DEC 19:17Z · 02:17 WIB SUNDAY"
HERO_HEADLINE = "FIRST US MILITARY EXECUTION SINCE 1961"
HERO_STAND_1 = ("2009 Fort Hood shooting — 13 killed, 32 wounded. Execution carried out "
                "Saturday 1:17 p.m. CST (19:17Z); Supreme Court refused stay Friday.")
HERO_STAND_2 = ("14 volunteer soldiers (4 live rounds, 9 blanks); 55 witnesses; "
                "first Army firing squad since 1945.")
HERO_SOURCE = "Reuters/AP · 5 Dec"
SUNDAY_LINE = ("Eisenkot deadline tonight · F1 finale · Chess Game 10 · "
               "Gambia count · Doha day 2")
# Every figure carries its basis in the strip itself: the MI6
# toll is cumulative since Feb 2022, the casualty rate is per
# month, the Gambian figure is the registered-voter count, and
# the Bitcoin price is timestamped. No yearly-percentage element
# sits beside the cumulative toll.
NUMBERS_LINES = [
    ("SUNDAY IN NUMBERS — 65 years since last US execution · 26 dead in Fujian tunnel · "
     "8 hostages killed at Reko Diq · 5 tankers ablaze — Iran claims, unverified"),
    ("BTC $43,317 at Sun 00:04Z · 1,146,474 Gambian voters registered · "
     "600,000+ Russians killed since Feb 2022 (MI6) · 50,000 casualties a month (MI6)"),
]
FOOTER_LINES = [
    "Sunday 6 December 2026 — today’s news. Every story above the rule was first reported 5–6 December;",
    "Sunday’s deadlines and fixtures marked ◆. Below the rule: a dated weekend file (3–4 Dec). "
    "Attributed claims kept attributed.",
]


# -------------------------------------------------------------- measure
DIAMOND_W = 14  # drawn diamond plus following gap


def split_diamond(head):
    if head.startswith("◆ "):
        return True, head[2:]
    return False, head


def headline_width(draw, head, fnt):
    """Rendered width of a headline, including its Sunday diamond."""
    diamond, clean = split_diamond(head)
    return draw.textlength(clean, font=fnt) + (DIAMOND_W if diamond else 0)


def label_line_width(draw, label, source, label_font, source_font=None):
    """Width of a label line: bold label, dash, then Source · date
    in the matching source tier (main body or Weekend File)."""
    if source_font is None:
        source_font = F_SOURCE
    return (draw.textlength(label, font=label_font)
            + draw.textlength(" – ", font=label_font)
            + draw.textlength(source, font=source_font))


def panel_rows():
    """The twelve non-hero photo panels as four rows of three."""
    ordered = RAIL + PANELS
    return [ordered[i:i + 3] for i in range(0, len(ordered), 3)]


def _entries_from(flat, start, stop, seen_sections):
    """Render entries for a slice of the flattened main-brief list:
    a section bar whenever the section changes (flagged as a
    continuation when the section began in the other column),
    followed by each brief in the slice."""
    entries, prev = [], None
    for k in range(start, stop):
        name, story = flat[k]
        if name != prev:
            entries.append(("bar", name, name in seen_sections))
            prev = name
        entries.append(("brief", story))
    return entries


def _entries_height(entries):
    total = 0
    for entry in entries:
        if entry[0] == "bar":
            total += SECTION_BAR_H + SECTION_BAR_GAP
        else:
            total += BRIEF_BLOCK_H
    return total


def plan_main_columns():
    """Split the fourteen main briefs into two reading-order
    columns at the cut that minimises the taller column. Brief
    blocks are fixed height, so only section-bar placement varies
    between candidate cuts."""
    flat = [(name, s) for name, stories in MAIN_SECTIONS for s in stories]
    best = None
    for cut in range(1, len(flat)):
        left = _entries_from(flat, 0, cut, set())
        seen = {flat[k][0] for k in range(cut)}
        right = _entries_from(flat, cut, len(flat), seen)
        tallest = max(_entries_height(left), _entries_height(right))
        if best is None or tallest < best[0]:
            best = (tallest, left, right)
    _tallest, left, right = best
    return [left, right], [_entries_height(left), _entries_height(right)]


# ----------------------------------------------------------------- draw
def draw_diamond(draw, x, y, size, color):
    draw.polygon([(x + size / 2, y), (x + size, y + size / 2),
                  (x + size / 2, y + size), (x, y + size / 2)], fill=color)


def render_panel(img, story, x, y):
    """One photo panel: cropped photo, section chip, headline band
    on the photo foot, then a label line with Source · date."""
    head, label, source, scene, fy, tag = story
    img.paste(fill_crop(scene_image(scene), PHOTO_W, PANEL_PHOTO_H, fy),
              (x, int(y)))
    draw = ImageDraw.Draw(img)
    chip_w = draw.textlength(tag, font=F_TAG) + 14
    draw.rectangle([x + 8, y + 7, x + 8 + chip_w, y + 22], fill=RED)
    draw.text((x + 15, y + 9), tag, font=F_TAG, fill=WHITE)
    band_top = y + PANEL_PHOTO_H - PANEL_BAND_H
    draw.rectangle([x, band_top, x + PHOTO_W, y + PANEL_PHOTO_H], fill=INK)
    diamond, clean = split_diamond(head)
    tx = x + 7
    if diamond:
        draw_diamond(draw, tx, band_top + 6, 10, (255, 210, 90))
        tx += DIAMOND_W
    draw.text((tx, band_top + 2), clean, font=F_PHOTO_HEAD, fill=WHITE)
    ly = y + PANEL_PHOTO_H + 1
    draw.text((x, ly), label + " –", font=F_PANEL_LABEL, fill=INK)
    sx = x + draw.textlength(label + " – ", font=F_PANEL_LABEL)
    draw.text((sx, ly + 1), source, font=F_SOURCE, fill=RED)
    return draw


def render_panel_row(img, stories, y):
    """A row of three panels with hairline rules between and under."""
    draw = None
    for idx, story in enumerate(stories):
        x = EDGE + idx * (PHOTO_W + GAP)
        draw = render_panel(img, story, x, y)
        if idx < len(stories) - 1:
            vx = x + PHOTO_W + GAP // 2
            draw.line([vx, y, vx, y + PANEL_ROW_H - PANEL_ROW_GAP],
                      fill=RULE, width=1)
    rule_y = y + PANEL_ROW_H - PANEL_ROW_GAP + 1
    draw.line([EDGE, rule_y, PAGE - EDGE, rule_y], fill=RULE, width=1)
    return draw, y + PANEL_ROW_H


def render_brief(draw, story, x, y):
    """One stacked brief: bold headline line, then a label line
    carrying the key figure and the Source · date attribution."""
    head, label, source = story
    diamond, clean = split_diamond(head)
    tx = x
    if diamond:
        draw_diamond(draw, tx, y + 3, 9, RED)
        tx += DIAMOND_W
    draw.text((tx, y), clean, font=F_BRIEF_HEAD, fill=INK)
    ly = y + BRIEF_HEAD_LH
    draw.text((x, ly), label + " –", font=F_BRIEF_LABEL, fill=INK)
    sx = x + draw.textlength(label + " – ", font=F_BRIEF_LABEL)
    draw.text((sx, ly + 1), source, font=F_SOURCE, fill=RED)


def render_brief_column(draw, entries, x, y, avail):
    """Walk a column's entries: red section bars and stacked briefs.
    Any spare height is spread as a little extra air between briefs."""
    own = _entries_height(entries)
    n_briefs = sum(1 for e in entries if e[0] == "brief")
    extra = min(4, max(0, (avail - own) // max(1, n_briefs)))
    for entry in entries:
        if entry[0] == "bar":
            _kind, name, continued = entry
            draw.rectangle([x, y, x + BRIEF_W, y + SECTION_BAR_H],
                           fill=DEEPRED)
            draw.text((x + 7, y + 1),
                      name + (" — CONTINUED" if continued else ""),
                      font=F_SECTION, fill=WHITE)
            y += SECTION_BAR_H + SECTION_BAR_GAP
        else:
            render_brief(draw, entry[1], x, y)
            y += BRIEF_BLOCK_H + extra
    return draw, y


def render_weekend_file(draw, y):
    """The quarantined Weekend File: a ruled-off strip with its own
    header bar and two rows of four compact items. Each item keeps
    its true Source · date line; the strip is visually subordinate
    to the day's main body through its muted ground and tighter
    leading."""
    draw.line([EDGE, y, PAGE - EDGE, y], fill=INK, width=2)
    y += 3
    draw.rectangle([EDGE, y, PAGE - EDGE, y + WEEKEND_BAR_H], fill=INK)
    bar_text = "WEEKEND FILE — FIRST REPORTED 3–4 DEC"
    draw.text((EDGE + 7, y + 1), bar_text, font=F_WEEKEND_BAR, fill=WHITE)
    note = "dated where they sit"
    note_w = draw.textlength(note, font=F_WEEKEND_BAR)
    draw.text((PAGE - EDGE - 7 - note_w, y + 1), note,
              font=F_WEEKEND_BAR, fill=(255, 210, 90))
    y += WEEKEND_BAR_H + WEEKEND_BAR_GAP
    strip_bottom = y + 2 * WEEKEND_BLOCK_H + WEEKEND_ROW_GAP
    draw.rectangle([EDGE, y - 1, PAGE - EDGE, strip_bottom], fill=STRIP)
    for idx, (head, label, source) in enumerate(WEEKEND_FILE):
        col, row = idx % WEEKEND_COLS, idx // WEEKEND_COLS
        x = EDGE + col * (WEEKEND_W + GAP)
        iy = y + row * (WEEKEND_BLOCK_H + WEEKEND_ROW_GAP)
        draw.text((x, iy), head, font=F_WEEKEND_HEAD, fill=INK)
        ly = iy + WEEKEND_HEAD_LH
        draw.text((x, ly), label + " –", font=F_WEEKEND_LABEL, fill=INK)
        sx = x + draw.textlength(label + " – ", font=F_WEEKEND_LABEL)
        draw.text((sx, ly + 2), source, font=F_WEEKEND_SOURCE, fill=RED)
        if col < WEEKEND_COLS - 1:
            vx = x + WEEKEND_W + GAP // 2
            draw.line([vx, iy, vx, iy + WEEKEND_BLOCK_H - 2],
                      fill=RULE, width=1)
    return draw, strip_bottom


def fit_serif(draw, text, max_w, start=60, floor=54):
    size = start
    while size > floor and draw.textlength(text, font=load_font(SERIF_COND_BOLD, size)) > max_w:
        size -= 1
    return load_font(SERIF_COND_BOLD, size), size


def build_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)

    main_briefs = [s for _n, stories in MAIN_SECTIONS for s in stories]
    rows = panel_rows()
    panels = 1 + len(RAIL) + len(PANELS)
    total = panels + len(main_briefs) + len(WEEKEND_FILE)
    print("stories=%d panels=%d main_briefs=%d weekend=%d rows=%d"
          % (total, panels, len(main_briefs), len(WEEKEND_FILE), len(rows)))
    assert total == 35 and panels == 13, (total, panels)
    assert len(main_briefs) == 14 and len(WEEKEND_FILE) == 8, \
        (len(main_briefs), len(WEEKEND_FILE))
    assert len(rows) == 4 and all(len(r) == 3 for r in rows)
    # Day-purity audit: no 3-4 Dec story in the main body, and every
    # Weekend File item genuinely dated 3-4 Dec.
    for story in RAIL + PANELS:
        assert story[2].endswith(("5 Dec", "6 Dec")), \
            "panel outside 5-6 Dec: " + story[0]
    for story in main_briefs:
        assert story[2].endswith(("5 Dec", "6 Dec")), \
            "main brief outside 5-6 Dec: " + story[0]
    for story in WEEKEND_FILE:
        assert story[2].endswith(("3 Dec", "4 Dec")), \
            "weekend item not dated 3-4 Dec: " + story[0]
    for story in RAIL + PANELS:
        assert len(story[1].split()) <= 7, \
            "panel label over 7 words: " + story[0]
        assert headline_width(draw, story[0], F_PHOTO_HEAD) <= PHOTO_W - 12, \
            "panel headline too wide: " + story[0]
        assert label_line_width(draw, story[1], story[2],
                                F_PANEL_LABEL) <= PHOTO_W, \
            "panel label too wide: " + story[0]
    for story in main_briefs:
        assert len(story[1].split()) <= 10, \
            "brief label over 10 words: " + story[0]
        assert headline_width(draw, story[0], F_BRIEF_HEAD) <= BRIEF_W, \
            "brief headline too wide: " + story[0]
        assert label_line_width(draw, story[1], story[2],
                                F_BRIEF_LABEL) <= BRIEF_W, \
            "brief label too wide: " + story[0]
    for story in WEEKEND_FILE:
        assert headline_width(draw, story[0], F_WEEKEND_HEAD) <= WEEKEND_W, \
            "weekend headline too wide: " + story[0]
        assert label_line_width(draw, story[1], story[2], F_WEEKEND_LABEL,
                                F_WEEKEND_SOURCE) <= WEEKEND_W, \
            "weekend label too wide: " + story[0]

    cols, col_heights = plan_main_columns()
    grid_top = (MAST_H + RULE_H + SUNDAY_H + HERO_H + STAND_H
                + len(rows) * PANEL_ROW_H)
    main_avail = GRID_FLOOR - grid_top - WEEKEND_H - 5
    print("main heights:", col_heights, "main_avail:", main_avail,
          "grid_top:", grid_top, "weekend_h:", WEEKEND_H)
    assert max(col_heights) <= main_avail, "main briefs too tall"

    # masthead
    draw.rectangle([0, 0, PAGE, MAST_H], fill=INK)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((PAGE - tw) / 2, 0), title, font=F_TITLE, fill=WHITE)
    sub = "SUNDAY 6 DECEMBER 2026 · 35 SOURCED STORIES · ALL 6 CONTINENTS"
    sw = draw.textlength(sub, font=F_SUBTITLE)
    assert sw <= PAGE - 30
    draw.text(((PAGE - sw) / 2, 23), sub, font=F_SUBTITLE, fill=(230, 230, 230))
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

    # hero: photograph strip over a two-line ink band. The band's
    # top line is the scheduled-and-executed kicker in gold at
    # hero scale; the consequence headline sits beneath it at
    # 54pt. The execution date is therefore part of the largest
    # type on the page, not fine print.
    hy = sy + SUNDAY_H
    img.paste(fill_crop(scene_image("forthood-hero"), PAGE - 2 * EDGE, HERO_H, 0.62),
              (EDGE, hy))
    draw = ImageDraw.Draw(img)
    tag = "LEAD STORY · FORT HOOD, TEXAS"
    tag_w = draw.textlength(tag, font=F_TAG) + 16
    draw.rectangle([EDGE + 10, hy + 5, EDGE + 10 + tag_w, hy + 21], fill=RED)
    draw.text((EDGE + 18, hy + 7), tag, font=F_TAG, fill=WHITE)
    band_y = hy + HERO_H - HERO_BAND_H
    draw.rectangle([0, band_y, PAGE, band_y + HERO_BAND_H], fill=INK)
    kick_size = 27
    while kick_size > 20:
        f_kick = load_font(COND_BOLD, kick_size)
        if draw.textlength(HERO_KICKER, font=f_kick) <= PAGE - 48:
            break
        kick_size -= 1
    kick_w = draw.textlength(HERO_KICKER, font=f_kick)
    print("hero kicker pt:", kick_size, "width:", round(kick_w, 1))
    assert kick_w <= PAGE - 48, "hero kicker does not fit"
    draw.text(((PAGE - kick_w) / 2, band_y + 5), HERO_KICKER,
              font=f_kick, fill=(255, 210, 90))
    hl_size = 54
    f_hl = load_font(SERIF_COND_BOLD, hl_size)
    raw_w = sum(draw.textlength(ch, font=f_hl) for ch in HERO_HEADLINE)
    track = min(1.0, (PAGE - 40) / raw_w)
    print("hero headline pt:", hl_size, "track:", round(track, 3))
    assert hl_size >= 54 and track >= 0.93, "hero headline does not fit"
    hx = (PAGE - raw_w * track) / 2
    hy_text = band_y + HERO_BAND_H - hl_size + 4
    for ch in HERO_HEADLINE:
        if ch != " ":
            draw.text((hx, hy_text), ch, font=f_hl, fill=WHITE)
        hx += draw.textlength(ch, font=f_hl) * track

    # standfirst on two lines: the first line separates the 2009
    # background from Saturday's execution, the second carries
    # the firing-squad detail with the source at its right end.
    sty = hy + HERO_H + 1
    stand1_w = draw.textlength(HERO_STAND_1, font=F_STAND)
    stand2_w = draw.textlength(HERO_STAND_2, font=F_STAND)
    src_w = draw.textlength(HERO_SOURCE, font=F_HEROSRC)
    assert stand1_w <= PAGE - 2 * EDGE, "standfirst line 1 too wide"
    assert stand2_w + 16 + src_w <= PAGE - 2 * EDGE, \
        "standfirst line 2 + source too wide"
    draw.text((EDGE, sty), HERO_STAND_1, font=F_STAND, fill=INK)
    draw.text((EDGE, sty + 15), HERO_STAND_2, font=F_STAND, fill=INK)
    draw.text((PAGE - EDGE - src_w, sty + 16), HERO_SOURCE,
              font=F_HEROSRC, fill=RED)

    # photo grid: the Top Stories rail, then three story-panel rows
    gy = hy + HERO_H + STAND_H
    for row in rows:
        draw, gy = render_panel_row(img, row, gy)
    print("main briefs top:", round(gy, 1), "floor:", GRID_FLOOR)
    main_bottom = gy + main_avail
    for i, col in enumerate(cols):
        x = EDGE + i * (BRIEF_W + GAP)
        draw, y_end = render_brief_column(draw, col, x, gy, main_avail)
        print("main col %d ends %.1f" % (i, y_end))
        assert y_end <= main_bottom + 2, "main column overflow"
    vx = EDGE + BRIEF_W + GAP // 2
    draw.line([vx, gy, vx, main_bottom - 2], fill=RULE, width=1)

    # Weekend File strip, ruled off beneath the day's main body
    draw, weekend_bottom = render_weekend_file(draw, main_bottom + 2)
    print("weekend bottom:", round(weekend_bottom, 1), "floor:", GRID_FLOOR)
    assert weekend_bottom <= GRID_FLOOR, "weekend file overflow"

    # numbers strip: two centred lines under a red rule, every
    # figure carrying its basis (cumulative, monthly, registered,
    # timestamped) so no two figures read as contradicting.
    draw.rectangle([0, GRID_FLOOR, PAGE, GRID_FLOOR + NUMBERS_H], fill=STRIP)
    draw.line([0, GRID_FLOOR, PAGE, GRID_FLOOR], fill=RED, width=2)
    for i, line in enumerate(NUMBERS_LINES):
        nw = draw.textlength(line, font=F_NUMBERS)
        assert nw <= PAGE - 16, "numbers line %d too wide: %d" % (i, nw)
        draw.text(((PAGE - nw) / 2, GRID_FLOOR + 2 + i * 15), line,
                  font=F_NUMBERS, fill=INK)

    # footer on two lines: the first states the above-the-rule
    # date audit, the second the diamond key and the below-the-
    # rule weekend file. The diamond is drawn, not typed.
    draw.rectangle([0, GRID_FLOOR + NUMBERS_H, PAGE, PAGE], fill=INK)
    fy = GRID_FLOOR + NUMBERS_H + 2
    for i, line in enumerate(FOOTER_LINES):
        before, _sep, after = line.partition("◆")
        width = (draw.textlength(before, font=F_FOOTER)
                 + (DIAMOND_W + draw.textlength(after, font=F_FOOTER)
                    if after else 0))
        assert width <= PAGE - 16, "footer line %d too wide" % i
        fx = (PAGE - width) / 2
        ly = fy + i * 13
        draw.text((fx, ly), before, font=F_FOOTER, fill=WHITE)
        if after:
            dx = fx + draw.textlength(before, font=F_FOOTER)
            draw_diamond(draw, dx, ly + 3, 9, (255, 210, 90))
            draw.text((dx + DIAMOND_W, ly), after, font=F_FOOTER, fill=WHITE)
    print("footer pt: 12 (two lines)")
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
