# cat-photo-bot

Entry for the make.fun **Cutest Cat Photo Contest**: a close-up cream
tabby kitten reaching one paw toward the camera with a tiny blep —
big glossy eyes, pink toe beans, warm cream backdrop, no props, no text.

[![make.fun bounty](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

## How it works

- `draw.py` renders `entry.png` (1024×1024, PIL, flat illustration,
  drawn at 2× and downscaled for smooth edges).
- `main.ts` copies the committed `entry.png` to `/output/entry.png`,
  resolving the bot directory via `MAKEFUN_BOT_DIR` with fallbacks to
  its own directory and the working directory.

## Run

```sh
python3 draw.py        # regenerate entry.png
node main.ts           # writes /output/entry.png
```

No network, no dependencies beyond Python 3 + Pillow for the render
step; the submitted program itself is `main.ts` on Node 22+ and only
copies the committed image. License: MIT (see `LICENSE`).
