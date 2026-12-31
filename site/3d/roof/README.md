# The factory with its roof off

The still picture was approved on 31 December 2026, and is now a stretch of the website's opening flight: the camera comes in, the roof lifts off, three labels arrive, the roof comes back.

- Pictures: `site/stills/roof-off/`
- `people.py` builds the workers (needs the MPFB add-on, its people are free to use, CC0) and saves `people.blend`.
- `kit3d.py` holds the machines, racks and stock. `hall.py` is the floor plan. `hall.sh` builds `hall.blend`.
- `shoot_roof.py` opens the approved valley, never saves it, takes away the hall's shell and sets the inside in its place. `shoot.sh <folder> <w> <h> <samples> <wide,phone>` draws it into `site/3d/renders/roof/`.
- Colour: `python design/valley/grade.py`, the same as the opening picture.
- `label.mjs` pins the labels. Every figure comes from `site/web/src/lib/model.ts`.

Changed in this view only: the lamp post in front of the hall, two yard crates and posts on the back wall are left out, the yard forklift is a better one, and the office roof has coolers, a water tank and solar panels.
Style reference: the roof-off factory picture on tulip.co. Nothing of theirs is in it.

## The moving version

- `shoot_film.py` draws it: it leaves the old flight at one frame and meets it again a few frames later, so everything before and after is unchanged. The roof goes one bay at a time, the front wall sinks, and the small yard changes fade in with it.
- `film_all.sh` draws every picture, laptop and phone, and carries on where it stopped. It takes a few hours on this laptop. `film.sh` draws a few frames for a test, `sheet.py` puts them on one sheet.
- `join.py <wide|tall> <folder>` colours them and joins them to the old flight. Copy the result into `site/web/public/film/`.
- The scroll, and when each label is up: `site/web/src/scripts/film.ts`. The labels: `site/web/src/components/Hero.astro`.
- To check it: `node site/tools/inside_check.mjs <address> <folder>`.
- The opening as it was before: `site/archive/opening-before-roof/`. Copy its files back to undo this.
