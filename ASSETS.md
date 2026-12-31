# What Ripple uses, and on what terms

Added in round 4. Pictures and models from earlier rounds are listed in `site/ITERATIONS.md`.

## Fonts

All are SIL Open Font License 1.1: free for a website and an app, the licence must travel with the files, and the fonts cannot be sold on their own. The website uses Google Sans. The app still carries Ripple Sans, and Anek for Kannada, Devanagari and Tamil, until its new look is built. The rest stay in `design/fonts/` for comparing. Both licence files are beside the fonts in the website, the app and the PDF maker.

| File in `design/fonts/` | From | Changed by us |
| --- | --- | --- |
| GoogleSans | github.com/google/fonts, ofl/googlesans | The website's font since 31 December 2026, for English, Kannada and Hindi. Cut to the letters used. Google's name must not be used as if they back Ripple |
| AnekLatin | github.com/EkType/Anek | Cut to the letters used |
| BigShoulders | github.com/xotypeco/big_shoulders | Cut |
| Archivo | github.com/Omnibus-Type/Archivo | Cut |
| Fraunces | github.com/undercasetype/Fraunces | Cut |
| Schibsted | github.com/schibsted/schibsted-grotesk | Cut. Commas and full stops back to their own width |
| Bricolage | github.com/ateliertriay/bricolage | Cut |
| MonaSans | github.com/github/mona-sans | Cut. Plain zero at equal width. Named "Ripple Sans" inside, because "Mona" is a reserved name |
| Piazzolla | github.com/huertatipografica/piazzolla | Cut |
| Unbounded | github.com/googlefonts/unbounded | Cut |

The name in the logo is cut from Anek (Latin, Kannada, Devanagari) and redrawn as shapes.

## Pictures

The bill, steel, bank book and bracket in `design/today/img/` are modelled and rendered by us in Blender (`site/3d/scripts/scene_objects.py`). They are stand-ins until the layout is picked.

## 3D valley, 30 December 2026

Textures from Poly Haven, all CC0: aerial_grass_rock, aerial_asphalt_01, leafy_grass, corrugated_iron (new), and box_profile_metal_sheet, concrete_floor_worn_001 (already here). Buildings, trees and roads are our own shapes. Listed in `site/3d/polyhaven/MANIFEST.json`.

Second version (`design/valley/`): the same Poly Haven textures aerial_grass_rock and leafy_grass, CC0. The highway, railway, train, solar park, wind turbines, offices, houses, vehicles and leafy trees are all our own shapes. No new downloads and no real brand, train or road sign is copied.

## Tools

None of these is in what a visitor downloads.

| Tool | Version | Licence | Used for |
| --- | --- | --- | --- |
| Agentation | 3.1.2 | PolyForm Shield 1.0.0. Free unless you build a product that competes with it | Notes on the page while developing |
| Impeccable | 4.13.22 | Apache 2.0 | Finding design faults. Run offline |
| Dembrandt | see its own report | MIT | Measuring drift from the brand |
| fontTools | 4.63.0 | MIT | Cutting and fixing fonts |
| uharfbuzz | 0.57.0 | Apache 2.0 | Shaping Kannada and Hindi in the logo |
| skia-pathops | 0.9.2 | BSD 3-Clause | Joining shapes in the logo |

## Design tools downloaded to the kit, 30 December 2026

They sit in `Ripple_Round4_Kit/installed_tools/`, for study. One small function from SmoothUI (MIT) is used in the third Desk screen; every part of that screen is listed in `design/desk3/PARTS.md`. The ten-websites version uses the same packages and no SmoothUI code; see `design/desk4/PARTS.md` and `design/desk5/PARTS.md`. The money-lines version uses Rozha One and Archivo (both OFL 1.1); see `design/desk6/PARTS.md`.

- MIT: bencho, cult-ui, diceui, fancy, hallmark, interface-design, kokonutui, magicui, oil-ui, orbui, smoothui, ui
- MIT with Commons Clause (may be used, not resold): animate-ui, react-bits
- Vercel licence file, check before copying code: ai-elements
- Licence file has no title line, check before copying code: motion-primitives

Nothing was bought.
