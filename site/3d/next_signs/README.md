# Next signs: ready, not rendered

Held until the Kannada and Hindi corrections come back. The picture on the page still shows the first set (NO STEEL, no fork).

- New artwork: `3d/textures_own/board_1..4.png`. The first set is kept in `3d/textures_own/first_set/`.
- New layout: `3d/scripts/scene_home.py`. Sign 2 forks to sign 3 (wait) and sign 4 (buy).
- `sketch-desktop.png` and `sketch-phone.png` are flat sketches of that layout, not renders.
- `signs_desktop.json` and `signs_phone.json` hold where each sign lands, in % of the picture.

When corrections arrive:
1. Change the words in `tools/boards.mjs` (signs) and `SAY` in `site/index.html` (message). Run `node boards.mjs` in `tools`.
2. Render `scene_home.py` for desktop and phone (passes `bg,fg,white`), then run `python tools/paint.py`.
3. Copy the new positions into the `S` list in `site/index.html`. The words on the backs are already updated.
