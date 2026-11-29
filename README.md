# makefun-news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/algifarri/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/algifarri/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A one-page newspaper front page that sums up Sunday 29 November 2026: Spain votes in a snap general election, with 38.7 million voters choosing 350 Congress seats — plus the KMT winning Taiwan's local elections as voters back nuclear power, Netanyahu offering rival Eisenkot first turn as prime minister, and Saudi Arabia intercepting Houthi missiles — with the day in brief. Drawn by a deterministic, standard-library-only Python program: a hand-rolled 5x7 bitmap font (integer bitmasks) rasterised into an RGB buffer and encoded as PNG with zlib. No network, no fonts on disk, no files read.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, under 1 MiB, byte-identical on every run).

---

<sub>Entered on [make.fun](https://make.fun/?ref=ajkq5baq&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
