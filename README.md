# Solid Core 90

A 90-day calisthenics plan with a built-in 90-minute personal trainer, in a single web page.

- 13-week plan in three phases (Foundation, Build, Strength) with lighter weeks 4, 8 and 13
- Weekly split: Push & Core, Legs & Core, Pull & Core, Full Body, Mobility & Zone 2, plus rest days
- Session trainer: animated exercise demos, timers, rest countdowns, paced rep counter, voice cues and beeps
- A short safety cue for every exercise
- Progress bar and finish-time estimate for each day
- Baseline test on day 1 and a re-test on day 88
- Progress saved in the browser, with save and load to a single progress file
- Works offline and installs to the phone home screen

## Files

| Path | What it is |
|---|---|
| `index.html` | The app source (one file: plan data, trainer, animations, styles) |
| `build_deploy.py` | Builds a deployable copy into `deploy/` |
| `deploy/` | Ready-to-upload static site |
| `DEPLOY.md` | How to host it and install it on a phone |

## Build

```bash
python3 build_deploy.py
```

Needs Python 3 with Pillow (`pip install pillow`) for the icons.

## Disclaimer

This is a general fitness plan, not medical advice. Stop any exercise that causes sharp or joint pain, and check with a doctor before starting if you have an injury or health condition.
