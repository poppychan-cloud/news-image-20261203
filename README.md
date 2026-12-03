# The World in One Day — Thursday, 3 December 2026

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/poppychan-cloud/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/poppychan-cloud/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-image newspaper for 3 December 2026: 45 stories across 8 regions and
9 fields — 3 photo leads (Kim heads home after the Xi summit; Kyiv toll
climbs to 25; UN war-crimes report on Lebanon), 10 illustrated cards, 32
briefs, a numbered world map, a big-number stat strip, and a full-width
UTC timeline. Every story carries a source badge (OFFICIAL / REPORTED /
CONFIRMED / CLAIM / ONGOING), and a DATE CHECK footer names the stale
stories that were excluded.

## Layout

- `main.py` — stdlib-only entry point. Validates `entry.png` (PNG,
  1024×1024, ≤1 MiB) and copies it to `MAKEFUN_OUTPUT_DIR`.
- `draw.py` — PIL renderer that composites the newspaper from
  `stories.json` and the lead photos in `assets/`. Deterministic: no
  clock, no randomness, no network. Prints a TRIM/OVERFLOW report.
- `stories.json` — the 45 stories, stat strip, timeline, legend,
  DATE CHECK and sources lines.
- `assets/lead-*.png` — generated text-free lead illustrations.
- `entry.png` — the rendered 1024×1024 image shipped to the grader.

## Rebuild

```
python3 draw.py   # writes entry.png, expects TRIMS 0 OVERFLOWS 0
python3 main.py   # validates and copies entry.png to the output dir
```
