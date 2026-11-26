# The World Today — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/aurorabelle788/news-image-20261126-v1/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/aurorabelle788/news-image-20261126-v1/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up 26 November's world news in one image — entry for the
[news-image-20261126 bounty](https://make.fun/bounty/news-image-20261126).

## What it is

`main.py` (Python 3.13, standard library only) draws a newspaper-style
front page — masthead, UTC timeline strip, one lead story and 15 more
stories from Thursday 26 November 2026 — and writes it to
`/output/entry.png` (1024x1024, under 1 MiB). It draws the image pixel
by pixel with an embedded 5x7 bitmap font and encodes the PNG with
`zlib` + `struct`: no network, no randomness, no timestamps, so two
runs write byte-identical files.

## The day's news

- US unveils sweeping new tariffs on 14 trading partners (Reuters)
- Houthis hit a Saudi refinery and Red Sea ports (Reuters)
- US tells citizens to leave Iran as war fears grow (Euronews)
- Ukraine hits Savasleyka airbase; Kyiv shelled (Reuters)
- Israeli strikes kill a Hamas official in Gaza (Al Jazeera)
- AI sell-off pushes the Nasdaq toward bear territory (Reuters)
- Jensen Huang returns at Nvidia amid US scrutiny (Reuters)
- FCC clears SpaceX's plan for one million satellites (BBC)
- EU leaders clash over the Ukraine loan and budget (The Guardian)
- UK energy bills to jump 26% in January (BBC)
- Huawei found guilty of stealing US trade secrets (BBC)
- Kim Jong Un vows wider nuclear deployment (CNBC)
- First Pakistani astronaut in orbit aboard Tiangong (The Guardian)
- DR Congo Ebola cases pass 12,000 (Al Jazeera)
- Court throws out the report behind the Ramaphosa impeachment push
  (Africanews)
- Drone strikes kill 15 in Sudan (Al Jazeera)

Every story is dated 26 November 2026, with its source printed
directly under it and a CONFIRMED or CLAIM tag on its fact status.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
