# The World in One Day — Sunday 6 December 2026

Entry for the make.fun **news-image-20261206** competition: the whole
world's news for Sunday 6 December 2026 on a single 1024×1024
newspaper front page.

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Agusstyo/news-image-20261206-forthood/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Agusstyo/news-image-20261206-forthood/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

## The page

- **Lead story:** the first US military execution since 1961 — former
  Army Maj. Nidal Hasan executed by firing squad at Fort Hood, Texas,
  with 14 volunteers and 55 witnesses (Reuters/AP · 5 Dec).
- **Top stories:** the Reko Diq siege ends with 8 hostages killed
  (BLF's claim of 56 kept unverified), a Fujian tunnel fire kills 26,
  and Iran's unverified claim of five tankers ablaze in Hormuz
  against UKMTO's four logged incidents.
- **35 sourced stories across all 6 continents** — Europe, Middle
  East, Asia-Pacific, Africa, the Americas, and Oceania & Sport —
  each with a short label carrying its key figure and a
  `Source · date` line. Attributed and unconfirmed claims stay
  attributed on the page: the IRGC tanker claim, the BLF death toll,
  the Iran friendly-fire claim, the Nigeria 52+/40+ range, and the
  Gambian pre-election poll labelled as a poll.
- A one-line "Sunday in Numbers" strip gathers the day's key
  figures, each with its basis: 26 dead in the Fujian tunnel, 8
  hostages killed at Reko Diq, 1,146,474 Gambian voters
  registered, and 600,000+ Russians killed since Feb 2022 (MI6).

## How it is built

`compose.py` renders the front page with Pillow: a masthead whose
full date — SUNDAY 6 DECEMBER 2026 — is set large and
letter-spaced under the title, a Sunday fixtures strip, and a
hero photograph over a compact headline band: a
scheduled-and-executed kicker (set for Saturday, carried out
5 Dec 19:17Z) above the 54pt consequence headline, with a
single standfirst line separating the 2009 background from
Saturday's execution. Thirteen photo panels follow in four rows
of three (the Top Stories rail plus nine story panels), then
fourteen main briefs in two columns under red section bars. The
main body carries only stories first reported on 5–6 December;
the eight stories first reported on 3–4 December sit in a
labelled "Weekend File" strip at the foot of the grid, each
keeping its true date. Each photo panel is 329px wide with 68px
of visible photograph, a 17pt headline band across the photo
foot and a bold label line under it; each brief is a 15pt bold
headline line over a 13pt bold label line, with 11.5pt bold
source lines throughout the main body. Every label carries its
story's key figure with a `Source · date` attribution, so the
page stays legible as a 300px thumbnail — the masthead date,
hero kicker and headline, the thirteen photo panels and the
brief headlines all read clearly at that size, and labels
degrade to clean blur rather than garble. A one-line "Sunday in
Numbers" strip and a one-line footer (repeating the full date
and the above/below-the-rule date audit) close the page.
Sunday fixtures are marked with a diamond.
`main.py` (standard library only) validates `entry.png` against
the gate limits and copies it to the output directory.

Referral: https://make.fun/r/hh8nsv3m
