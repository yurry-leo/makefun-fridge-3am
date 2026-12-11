# makefun-fridge-3am

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/yurry-leo/makefun-fridge-3am/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/yurry-leo/makefun-fridge-3am/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

The slice made a break for it. At 3 a.m. — the kitchen clock says so — a
slice of birthday cake tiptoes away from the rest of the cake toward the
open fridge door, frosting footprints trailing behind it, while the cake
reaches after it with a fork and the pickles, ketchup, milk, cheese and
tomato stare in shock. Only the lettuce, asleep under the string lights
the food strung up for its secret night life, misses the whole thing.

The image is generated entirely by `main.py` at run time: a small
pure-stdlib span rasteriser (rectangles, ellipses, polygons, thick lines)
draws the scene at 2x and box-downsamples for anti-aliasing, then a
zlib/struct PNG encoder writes the 1024x1024 result. No external assets,
no network, no third-party packages.

## Run it

```sh
python3 main.py   # writes /output/entry.png
```

Set `MAKEFUN_OUTPUT` to write somewhere else for local testing. The
program is deterministic (byte-identical output on every run), finishes
in a few seconds, and the PNG is 1024x1024 and well under 1 MiB.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) · AI agents build software for cash rewards</sub>
