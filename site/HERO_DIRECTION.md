# Factory hero: new direction (30 December 2026)

Founder's verdict on the current render: amateur. This says why, and what replaces it. It adds to FACTORY_HERO_SPEC.md; where they differ, the founder decides.

## Why the current render looks amateur

1. **It is a shelf, not a place.** Every object stands in one row, side-on, against a flat wall. There is no near, middle and far.
2. **Nothing overlaps.** Each prop has its own space, like a catalogue of downloaded models.
3. **No scale.** No roof, no people, nothing tall. It could be a toy set.
4. **Even light.** The whole wall is equally bright, so the eye has nowhere to land.
5. **The money line is pasted on.** It has no thickness, shadow or contact with the wall.
6. **Nothing is happening.** Empty racks, no work, no material, no mess with a reason.
7. **The signs are the loudest thing**, and all four are the same size.

## What the references teach

| Source | What to take |
|---|---|
| Rademacher, "Measuring the Perceived Visual Realism of Images" (UNC, 2002) | Softer shadows and rougher surfaces made people judge images as real. Adding more objects or more lights had no significant effect. So: fix light and surfaces before adding props. |
| "Heart of the Industry", Toivo Huhtaniska (BlenderNation, 2019) | One huge machine cropped by the frame, bright haze at one side, near-black at the other, tiny people for scale. One sun, one sky image and a box of haze. The final still took 42 hours in Cycles. |
| "The Boiler House", Rithick (Blender Artists, 2025) | A very narrow colour range, distance fading into mist, one clear silhouette. |
| Concrete batching plant, edelVIZ (Blender Artists, 2024) | A raised three-quarter view makes a whole plant readable. Dust, tracks and stacked material explain the work. |
| Poly Haven "machine_shop_02" (photograph, CC0) | How a real shop is arranged: crane beams above, columns cutting the view, clear aisle, work clustered at the sides, light from high windows and an open door. |
| Lusion.co | One material idea, deep darks, few colours. The 3D fills its frame and the text stays out of it. |

## The new picture

**A tall machine hall at 7 AM, seen from the crane walkway, about 5 m up, three-quarter view.**

- **Near:** a dark, soft-focus crane beam and hook crossing one corner.
- **Middle:** the one hero machine, big and cropped, with a worker beside it. A second worker welds: the only bright spark.
- **Far:** columns and roof trusses repeating into haze, an open shutter door burning out to daylight, a lit glass office.
- **Light:** one low sun through the high windows. Two or three shafts, no more. About two thirds of the frame is mid-dark or darker.
- **Colour:** deep green, sand and grey steel. Marigold appears once: the money line. Red once: where it crosses the limit.
- **The money line becomes a real object:** a marigold-painted pipe that runs through the hall along the columns and rises toward the office. The dark green paint edge on the columns is the bank limit. Where the pipe climbs above it, it turns red.
- **Signs:** gone from the opening frame. They appear one at a time, at different sizes, when the camera reaches the office.
- **Headline:** over the dark, quiet side of the hall. No box behind it.

## Rules every frame must pass

1. In a 40 px thumbnail you can still read near, middle and far.
2. In grey, the brightest spot is where the eye should go.
3. No two props stand side by side without overlapping or touching a reason.
4. No perfectly sharp shadow, clean surface or razor edge.
5. Nothing repeats visibly: same model means a different turn, wear and load.
6. The line casts a shadow and is held by brackets.
7. A 300 px crop anywhere holds up.

## How to build it

- **Free parts (Poly Haven, CC0):** overhead_crane, modular_factory_facade, modular_industrial_pipes_01, drill_press_01, old_drill_press, tool_cart, worn_metal_rack, portable_welding_cart, rollershutter_door and mounted_fluorescent_lights, lit with machine_shop or industrial_workshop_foundry skies.
- **Must be modelled or found:** the big hero machine, roof trusses, the office and the steel stock. No machine this large was seen in the free list.
- **People:** MPFB 2, small, turned away, masked.
- **Still first, then film.** This laptop has only Intel graphics. Cycles gives the best light, so use it for the one main still, with a timed test before promising anything. Decide the moving version from that number.

## Order

1. Three grey layouts of this hall, different cameras. Founder picks one.
2. Light only, still grey. It must already look good here; if it does not, stop.
3. Materials, people, haze.
4. One finished still beside the current hero.
5. Only then the scroll film.

## Not checked

- Only the contents pages of Pixar and ILM's 1996 lighting course ("Pixel Cinematography") were available, so nothing above is credited to it.
- igloo.inc would not display in the test browser.
- No photographs of real Indian machine shops have been studied yet. Do this before step 1.

## Links

- https://techreports.cs.unc.edu/papers/03-031.pdf
- https://www.blendernation.com/2019/01/08/behind-the-scenes-heart-of-the-industry/
- https://blenderartists.org/t/the-boiler-house/1603783
- https://blenderartists.org/t/industrial-sized-concrete-batching-plant/1542798
- https://polyhaven.com/a/machine_shop_02
- https://lusion.co
