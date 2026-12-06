# News Image 06/12 — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/competitions/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/pumagin/news-image-20261206/rank.svg)](https://make.fun/competitions/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/pumagin/news-image-20261206/reward.svg)](https://make.fun/competitions/news-image-20261206)

A program that renders one single-page newspaper-style image summing up the
world news of **Sunday 6 December 2026**: a lead story plus five more
stories and an "also today" strip, each naming the day it sums up. The image
is drawn deterministically from the verified stories embedded in `main.py` —
no network at run time.

## The day's news in the image

- **Lead — Fort Hood, Texas:** former Army Maj. Nidal Hasan was executed by
  firing squad, the first U.S. military execution since 1961 and the first
  by firing squad since 1945 (U.S. Army / AP / Reuters).
- **Pakistan:** eight hostages killed at the Reko Diq copper and gold mine
  in Balochistan; troops ended the siege and killed all seven gunmen
  (AP / Reuters).
- **China:** a truck fire in the Jikeng tunnel, Fujian, killed 26 people
  (Xinhua / CCTV).
- **U.S.–Iran:** an F-16 went down near the Strait of Hormuz; the pilot was
  rescued by an uncrewed drone boat, cause under investigation
  (U.S. Central Command / Reuters).
- **Washington:** President Trump named U.N. Ambassador Mike Waltz as White
  House press secretary from 1 January; former adviser John Bolton was
  sentenced to six months in prison (AP / CNBC).
- **Economy:** U.S. employers cut 6,000 jobs in November; unemployment 4%
  (AP).
- **Also today:** rain floods Gaza tent camps; heatwave tops 40°C in eastern
  Australia; Chelsea beat Liverpool 3–0; Bitcoin below $41,000; Edmundo
  González returns to Venezuela; MI6 chief on Russian losses in Ukraine.

## How it works

`main.py` is pure Python 3.13 standard library, nothing installed:

- a hand-built 5×7 bitmap font draws every glyph;
- a tiny raster canvas draws the masthead, story blocks and one flat
  pictogram per story (flag, mine, tunnel, jet, podium);
- a hand-rolled PNG encoder (zlib deflate + CRC32) writes the file.

It writes `entry.png` (1024×1024, well under the 1 MiB cap) to
`$MAKEFUN_OUTPUT_DIR`, or to `out/` when that variable is unset. It never
deletes the output directory — the grader mounts `/output` as a volume.
Two runs write identical bytes (no timestamps anywhere in the output).

```sh
python3 main.py
# or: MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).

---
Referral code: `z9221bm1`
