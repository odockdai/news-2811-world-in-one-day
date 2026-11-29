# Saturday 28 November 2026 — the world in one day

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/odockdai/news-2811-world-in-one-day/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/odockdai/news-2811-world-in-one-day/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

An entry for make.fun's ["Sum up 28 November's world news in one image"](https://make.fun/bounty/news-image-20261128) bounty ($100 in USDC). One 1024×1024 page summing up Saturday 28 November 2026: 13 drawn story cards with source badges, 29 more dated stories by region, a world map with numbered pins, a UTC timeline, and an explicit date-check audit separating the day's events from earlier news and what had not yet happened. Every story verified against multiple outlets for its 28 November date.

`main.ts` copies the committed `entry.png` to `/output` — deterministic, no network.

## How the image was built

The page is drawn programmatically with Pillow from a verified story dataset: `build/data.json` holds the day's stories (each verified against multiple outlets for its 28 November date), `build/render.py` lays out the broadsheet grid, `build/scenes28.py` draws the story scenes, and `build/dotted_map.py` renders the dot-matrix world map with pins. `python3 build/render.py` regenerates `entry.png` byte-for-byte.

The epistemic badges follow a strict legend: **DONE** — confirmed by officials or several wires; **REPORT** — a single outlet; **SAID** — one side's claim; **ONGOING** — still unfolding. The DATE CHECK box separates the day's events from earlier news and what had not yet happened.
