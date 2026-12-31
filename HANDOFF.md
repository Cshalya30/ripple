# Hand-off, round 4

31 December 2026. Branch `finish/v5`. Round 4 is on this computer only: not committed, not pushed, nothing deployed, nothing bought.

**See it:** run `python start.py` in this folder. It opens the website; "Open the app" there opens the app.
**Pictures:** `site/stills/r4-final/`, start with `00-look-here-first.jpg`. **Moving:** `site/stills/r4-final/scroll-20s.mp4`.

## What changed

**The website is finished in the valley look.** The highway, the train, solar parks and clean air. `SURFACES.md` lists every page and screen.

**The app has its new look, in light and dark.** On Today, thick wires join the late buyer, the bank, the steel and the order, so one late payment can be followed by eye. Orders, Ahead, Bank and Records have their own layouts. There are no pictures inside the app. The old look's files are kept in `design/old-valley-app/`.

**The website**
- It opens with a flight over the valley that follows your scroll: Buyer A does not pay, the bank limit breaks, Ripple gives three ways out.
- After that you asked for the 3D opening to be made as good as possible. Same flight, better pictures: a real Indian bank branch instead of a temple, mountains and sky where there was an empty block, money routes that pass behind buildings, and labels that no longer cover each other. The version before this is kept in `site/3d/renders/hero-before/`.
- You can guess what one late payment does, match a column of your records, answer the morning message, and move the guesses for the bank.
- New pages: "Everything Ripple does", and a proper page for a wrong address. "For CAs" is gone.
- A shared link shows the new picture and the browser tab shows the new logo.

**The factory with its roof off** (you said "Yes, animate it")
- In the middle of the opening flight the camera now flies down to the factory, the roof lifts off one bay at a time, and three labels arrive: the steel, the machine that waits for it, and the late order. Then the roof comes back and the flight goes on. Same sample figures as the rest of the page.
- People who turn motion off, or are on a slow connection, get one still picture of the inside instead.
- How it is made, and how to undo it: `site/3d/roof/README.md`. The opening as it was before: `site/archive/opening-before-roof/`.

**The app**
These stay whatever the new look is:
- Today is one screen: how much of the limit is used, the short day, and Chase, Cash or Hold.
- Every one of the 39 features is two taps or fewer from Today, and all are listed on one screen.
- New: "Ready to ask the bank", 12 months with your own guesses, and a two-page PDF to take along.
- "Bring your records" shows your columns wired to Ripple's.

## Must be redone when the app has its new look

1. Done on 31 December for the new look; do it again only if the app changes. The app pictures on the website: the section "The whole morning on one screen" and the phones on the Everything page. With the app's development server running, from `site/tools`: `node app_shots_v.mjs http://127.0.0.1:5199 <folder>`, then `python app_shots_v.py <folder> ../web/public/img/app`. Then rebuild the website.
2. The app pictures in `site/stills/r4-final/`: `node final_stills.mjs <address> <folder>`, then `python final_stills.py <folder>`.
3. Speed: on an imitated slow phone the app's screens need 6 to 8 seconds, and the Money screen jumps while it loads. Fix this with the new look, then run `e2e/audit-speed.mjs`.
4. The bank pack's first page, if the valley picture should go there too.

## What is still sample or not proven

- Every figure is from a made-up factory. **Ripple has not been tested with a real factory's records.**
- Being built, and says so on screen: PDF bills and other billing software, adding by speaking, calling a buyer.
- WhatsApp: Ripple writes the message. You press send.
- Kannada, Hindi and Tamil are drafts. Settings, Day by day, risk details, set-up, sign-in and the legal pages are English only.
- The 12-month plan is a guess from past bills. No bank has checked it. It does not count profit.

## Chosen for you, easy to change

| What | Now | Where |
| --- | --- | --- |
| Website font | Google Sans, picked by you on 31 December 2026 | `site/web/src/styles/site.css`, cut by `site/tools/fonts.py` |
| Logo | The stamp with the open band | `brand/draw_mark.py` |
| Assistant's name | Ask Ripple. "Muneem" was the other idea | `ASSISTANT` in `frontend/src/lib/words.ts` |

## What I still need from you

1. A real factory's records: a Tally export or an Excel sheet. This matters most for the final.
2. Your bank's own stock statement form.
3. The WhatsApp number for "Join the pilot". The button stays hidden until then.
4. Someone fluent to read the Kannada, Hindi and Tamil.
5. A yes or no on the font, the logo and the name above.
6. If the website goes online: its address, set as `PUBLIC_SITE_URL`, so shared links show the picture.

Nothing has to be bought.
