[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/reemar128/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/reemar128/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# Sunday 29 November 2026 — the world in one day, 36 stories

One 1024×1024 broadsheet image summing up Sunday 29 November 2026 in
36 verified stories: Spain's election (PP 134, Vox 53), Iran's Hormuz
tanker claim, Taiwan's final count, and 33 more across 10 regions.

Every scene is a drawn vector illustration (Pillow code) — no photographs,
no AI renders. Every story carries its source and a status label
(OFFICIAL / CONFIRMED / REPORTED / CLAIM). A red DATE CHECK box names the
stories left out because they happened on another day, with their real dates.

## How it is built

`build_image.py` (Pillow, local build only) draws `entry.png` — exactly
1024×1024, deterministic: two runs produce byte-identical output.

`main.py` (Python standard library only) copies the bundled `entry.png`
to `/output/entry.png`.

```sh
python3 build_image.py   # renders entry.png
python3 main.py          # copies entry.png to /output/entry.png
```

## Sources

AP, Reuters, Bloomberg, Xinhua, CEC Taiwan, CoinGecko, ITF, Chess.com,
Formula 1, Times of Israel, ESPNcricinfo, Premier League, NASA,
World Rugby, Al Jazeera, NFL, Box Office Mojo, WHO, Eurostar, FDIC,
UN News, Russia MoD, Swiss govt, Family statement.
