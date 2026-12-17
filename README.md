[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/tungviperls-rgb/deny-everything-golden-retriever/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/tungviperls-rgb/deny-everything-golden-retriever/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

# Deny Everything: The Golden Retriever Sofa (v6 — "Incognito")

An editorial cartoon drawn entirely in code: a golden retriever sits dead
centre of an exploded sofa — torn backrest, popped springs, white stuffing
drifting across the floor and still floating in the air — wearing oversized
round sunglasses and a fake handlebar moustache, one bead of sweat betraying
him. He has never seen this sofa before in his life. Nobody will recognise
the culprit.

## How to run

Pure Python 3 standard library, no network, deterministic (two runs produce
byte-identical output):

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # or choose the output dir
python3 main.py /tmp/out   # argv form also works
```

Output: a 1024×1024 PNG at `<output dir>/entry.png`. The PNG is encoded by
hand with `zlib`/`struct`; every shape is drawn with small raster primitives
(ellipses, polygons, thick strokes, stuffing blobs) defined in `main.py`.

## Bounty

https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f
