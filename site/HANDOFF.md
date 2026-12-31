# Hand-off, website

**This is the round 3 hand-off, kept for its facts. The website has been rebuilt since, in the valley look. Start with `../HANDOFF.md`. Scores are in `AUDIT.md`.**

## Round 3

22 December 2026. Branch `finish/v5` in `ripple-app-v5`. Round 3 is committed, and pushed to GitHub since. Round 4 is in progress and not committed: see `../STATUS.md`.

See it: run `python start.py` in `ripple-app-v5`. Watch it: `stills/r4-final/scroll-20s.mp4`.

## What changed

**The website**

- The hero is now a film. As you scroll, the camera walks along the factory wall, the days pass from 14 to 27 January, and the cash line climbs over the limit and comes back.
- One marigold line runs from the hero to the footer. On tablets it is hidden, because it had no clean path.
- The four signs swing, turn over when tapped, and cast shadows in the same light as the wall.
- Two new sections: the three Tally reports Ripple reads, and what Ripple will not do.
- How it works has a sentence you can type your own numbers into.
- The font is Anek, your pick.
- On a slow phone line the largest picture appears in 1.4 seconds. It was 12.3.

**The app: your nine fixes**

All nine are done, and two test files fail if the first four come back. Causes are in `DECISIONS.md`, pictures in `stills/nine-fixes/`.

## Still sample

- Every figure, buyer, order and bill on the site and in the demo is a sample, and is labelled so.
- The three report rows on the site are the sample factory's own. A test compares them.

## Not proven, or not built

- **Not yet tested on a real factory's file.**
- No CA has checked the stock statement, and it has not been compared with a bank's own form.
- WhatsApp does not send by itself. The owner presses send.
- There is no live link to Tally. Ripple reads a Tally export.
- Safari, Firefox and a real phone have not been tried. Phone results come from Chrome imitating one.
- Nobody has listened to the site with a screen reader.

## Known and left open

- On a laptop screen only 630 px high, "Show me" starts just below the first view of its section.
- In three of four timed scrolls, the imitated slow phone paused once for about half a second. Two traced scrolls did not show it, so the cause is not known. Check this first on a real phone.
- The phone film uses 72 pictures where the laptop uses 144. Each is slid between places, so it still moves on every frame.

## What I need from you

1. **Read the new wording below.** Kannada and Hindi are mine and have not been read by you. Tamil has not been read by anyone.
2. **A WhatsApp number for "Join the pilot".** The button stays hidden until there is one. It goes in `WHATSAPP` in `web/src/config.ts`.
3. **The order of the signs on the chains.** Sign 2, "Steel due", carries both sign 3, "Wait", and sign 4, "Buy". That is because the steel is what forces the choice. Tell me if you want another order; it needs a new render.
4. **A real Tally export**, when you can get one. It is the one thing that would let the page say more.

## New wording to read

### Website

One sentence changed in each language, in the answer after "Hold". Nothing on the signs changed.

| Language | Text |
|---|---|
| English | {money} comes in on {buy} January, so the steel fits that day. {order} was promised for 23 January and now leaves on 25 January. |
| Kannada | ಜನವರಿ {buy} ರಂದು {money} ಬರುತ್ತದೆ, ಆ ದಿನ ಸ್ಟೀಲ್ ಖರೀದಿಸಬಹುದು. {order} ಜನವರಿ 23 ರ ಬದಲು ಜನವರಿ 25 ರಂದು ಹೊರಡುತ್ತದೆ. |
| Hindi | {buy} जनवरी को {money} आएँगे, इसलिए उस दिन स्टील खरीद सकते हैं। {order} 23 की जगह 25 जनवरी को जाएगा। |

Words in curly brackets are filled in by the page. All website wording is in `web/src/i18n/strings.json`.

### App

| Key | English | Kannada | Hindi | Tamil |
|---|---|---|---|---|
| `day` | Looking at {{day}} | {{day}} ತೋರಿಸಲಾಗುತ್ತಿದೆ | {{day}} दिख रहा है | {{day}} காட்டப்படுகிறது |
| `engineUnreachable` | Could not load the forecast. | ಮುನ್ನೋಟ ತೆರೆಯಲಾಗಲಿಲ್ಲ. | पूर्वानुमान लोड नहीं हुआ। | முன்கணிப்பை ஏற்ற முடியவில்லை. |
| `engineLoading` | Working out the forecast | ಮುನ್ನೋಟ ಲೆಕ್ಕ ಹಾಕಲಾಗುತ್ತಿದೆ | पूर्वानुमान निकाला जा रहा है | முன்கணிப்பு கணக்கிடப்படுகிறது |
| `openEngine` | Open day by day | ದಿನದಿಂದ ದಿನಕ್ಕೆ ತೆರೆಯಿರಿ | दिन-ब-दिन खोलें | நாள்தோறும் திற |
| `firstShortfall` | First shortfall <b>{{amount}}</b> on {{date}}. | ಮೊದಲ ಕೊರತೆ <b>{{amount}}</b>, {{date}} ರಂದು. | पहली कमी <b>{{amount}}</b>, {{date}} को। | முதல் பற்றாக்குறை <b>{{amount}}</b>, {{date}} அன்று. |
| `riskUnavailable` | Risk is not available right now. The plan above still stands. | ಅಪಾಯದ ಲೆಕ್ಕ ಈಗ ಸಿಗುತ್ತಿಲ್ಲ. ಮೇಲಿನ ಯೋಜನೆ ಹಾಗೆಯೇ ಇದೆ. | जोखिम अभी उपलब्ध नहीं। ऊपर की योजना फिर भी सही है। | அபாயக் கணிப்பு இப்போது கிடைக்கவில்லை. மேலுள்ள திட்டம் அப்படியே செல்லும். |
| `tryInEngine` | See it day by day | ದಿನದಿಂದ ದಿನಕ್ಕೆ ನೋಡಿ | दिन-ब-दिन देखें | நாள்தோறும் பார் |
| `nav.engine` | Day by day | ದಿನದಿಂದ ದಿನಕ್ಕೆ | दिन-ब-दिन | நாள்தோறும் |
| `dayOf` | Day {{day}} of {{total}} | {{total}} ರಲ್ಲಿ {{day}} ತೋರಿಸಲಾಗುತ್ತಿದೆ | not changed | not changed |
| `go.searchWhy` | A party or a screen | ಪಾರ್ಟಿ ಅಥವಾ ಪರದೆ | पार्टी या स्क्रीन | நபர் அல்லது திரை |
| `go.advanced` | Advanced | ಹೆಚ್ಚಿನ ವಿವರ | विस्तृत | மேம்பட்டவை |
| `go.seeStock` | See stock | ಸ್ಟಾಕ್ ನೋಡಿ | स्टॉक देखें | சரக்கைப் பார் |
| `answers.moneyIn` | {{amount}} comes in on {{date}}. | {{date}} ರಂದು {{amount}} ಬರುತ್ತದೆ. | {{date}} को {{amount}} आएँगे। | {{date}} அன்று {{amount}} வரும். |
| `answers.needBy` | Due {{date}}. You need it by {{by}}. | {{date}} ಕ್ಕೆ ಬಾಕಿ. ನಿಮಗೆ {{by}} ಒಳಗೆ ಬೇಕು. | {{date}} को देय। आपको {{by}} तक चाहिए। | செலுத்த வேண்டிய நாள் {{date}}. உங்களுக்கு {{by}} க்குள் தேவை. |
| `answers.overdueAlone` | Overdue, but not enough on its own | ಬಾಕಿ ಮೀರಿದೆ, ಆದರೆ ಇದೊಂದೇ ಸಾಕಾಗದು | बकाया है, पर अकेले काफ़ी नहीं | தவணை கடந்தது, ஆனால் இது மட்டும் போதாது |
| `answers.fixesWork` | Each of these is enough on its own | ಇವುಗಳಲ್ಲಿ ಯಾವುದಾದರೂ ಒಂದೇ ಸಾಕು | इनमें से हर एक अकेला काफ़ी है | இவற்றில் ஏதேனும் ஒன்றே போதும் |
| `answers.fixesHelp` | Helps, but not enough | ಸಹಾಯವಾಗುತ್ತದೆ, ಆದರೆ ಸಾಕಾಗದು | मदद करता है, पर काफ़ी नहीं | உதவும், ஆனால் போதாது |
| `answers.fixesNone` | No single fix here is enough on its own. | ಇಲ್ಲಿ ಯಾವ ಒಂದು ಪರಿಹಾರವೂ ಸಾಕಾಗದು. | यहाँ कोई एक उपाय अकेला काफ़ी नहीं है। | இங்கே எந்த ஒரு தீர்வும் மட்டும் போதாது. |
| `bank.dailyUsual` | Each day, if buyers pay as late as they usually do | ಪ್ರತಿ ದಿನ, ಖರೀದಿದಾರರು ಎಂದಿನಂತೆ ತಡವಾಗಿ ಪಾವತಿಸಿದರೆ | हर दिन, अगर खरीदार हमेशा की तरह देर से दें | ஒவ்வொரு நாளும், வாங்குபவர்கள் வழக்கம்போல் தாமதமாகச் செலுத்தினால் |
| `bank.payUsual` | As buyers usually pay | ಎಂದಿನಂತೆ ಪಾವತಿಸಿದರೆ | जैसे खरीदार देते हैं | வழக்கம்போல் செலுத்தினால் |
| `bank.payOnTime` | Every bill on time | ಎಲ್ಲಾ ಬಿಲ್ ಸಮಯಕ್ಕೆ | हर बिल समय पर | எல்லா பில்லும் நேரத்தில் |
| `bank.onTimeHolds` | If every bill is paid on time, the limit holds. The tightest day is {{date}}, with {{room}} left. | ಎಲ್ಲಾ ಬಿಲ್ ಸಮಯಕ್ಕೆ ಪಾವತಿಯಾದರೆ ಮಿತಿ ಮೀರುವುದಿಲ್ಲ. ಅತ್ಯಂತ ಬಿಗಿ ದಿನ {{date}}, {{room}} ಉಳಿಯುತ್ತದೆ. | अगर हर बिल समय पर चुके तो लिमिट नहीं टूटेगी। सबसे तंग दिन {{date}} है, {{room}} बचेंगे। | எல்லா பில்லும் நேரத்தில் செலுத்தினால் வரம்பு தாண்டாது. மிக நெருக்கடியான நாள் {{date}}, {{room}} மீதம். |
| `bank.onTimeBreaks` | Even if every bill is paid on time, the limit breaks on {{date}}, by {{over}}. | ಎಲ್ಲಾ ಬಿಲ್ ಸಮಯಕ್ಕೆ ಪಾವತಿಯಾದರೂ {{date}} ರಂದು ಮಿತಿ {{over}} ಮೀರುತ್ತದೆ. | हर बिल समय पर चुके तब भी {{date}} को लिमिट {{over}} से टूटेगी। | எல்லா பில்லும் நேரத்தில் செலுத்தினாலும் {{date}} அன்று வரம்பு {{over}} தாண்டும். |

These are in `frontend/src/lib/words.ts`, `i18n.ts` and `kn.ts`.
