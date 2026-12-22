/**
 * Strings added with the bank limit, the three answers, the Tally import, the morning message and the stock statement.
 * One row per string, in the order English, Hindi, Kannada, Tamil, so a reviewer can read the four side by side.
 * Hindi, Kannada and Tamil are machine-assisted drafts and still need a fluent speaker's check.
 */
type Row = readonly [en: string, hi: string, kn: string, ta: string]
type Table = Record<string, Record<string, Row>>

export const words = {
  bank: {
    title: ['Bank and CA', 'बैंक और CA', 'ಬ್ಯಾಂಕ್ ಮತ್ತು CA', 'வங்கி மற்றும் CA'],
    freeOf: ['{{room}} free of {{limit}}', '{{limit}} में से {{room}} बाकी', '{{limit}} ರಲ್ಲಿ {{room}} ಉಳಿದಿದೆ', '{{limit}} இல் {{room}} மீதம்'],
    overNow: ['{{over}} over the limit today', 'आज लिमिट से {{over}} ज़्यादा', 'ಇಂದು ಮಿತಿಗಿಂತ {{over}} ಹೆಚ್ಚು', 'இன்று வரம்பை விட {{over}} அதிகம்'],
    breaks: ['The limit breaks on {{date}}, by {{over}}.', '{{date}} को लिमिट {{over}} से टूटेगी।', '{{date}} ರಂದು ಮಿತಿ {{over}} ಮೀರುತ್ತದೆ.', '{{date}} அன்று வரம்பு {{over}} தாண்டும்.'],
    holds: ['The limit holds for the next {{days}} days.', 'अगले {{days}} दिन लिमिट नहीं टूटेगी।', 'ಮುಂದಿನ {{days}} ದಿನ ಮಿತಿ ಮೀರುವುದಿಲ್ಲ.', 'அடுத்த {{days}} நாட்களுக்கு வரம்பு தாண்டாது.'],
    sanctioned: ['Sanctioned limit', 'मंज़ूर लिमिट', 'ಮಂಜೂರಾದ ಮಿತಿ', 'அனுமதித்த வரம்பு'],
    power: ['Drawing power', 'ड्रॉइंग पावर', 'ಡ್ರಾಯಿಂಗ್ ಪವರ್', 'டிராயிங் பவர்'],
    powerFrom: ['from the statement of {{date}}', '{{date}} के स्टेटमेंट से', '{{date}} ರ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ನಿಂದ', '{{date}} அறிக்கையிலிருந்து'],
    powerNone: ['no final statement yet', 'अभी कोई फ़ाइनल स्टेटमेंट नहीं', 'ಇನ್ನೂ ಅಂತಿಮ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಇಲ್ಲ', 'இறுதி அறிக்கை இன்னும் இல்லை'],
    usable: ['You can use', 'आप इस्तेमाल कर सकते हैं', 'ನೀವು ಬಳಸಬಹುದು', 'நீங்கள் பயன்படுத்தலாம்'],
    usableWhy: ['the lower of the two', 'दोनों में से कम', 'ಎರಡರಲ್ಲಿ ಕಡಿಮೆ', 'இரண்டில் குறைவானது'],
    used: ['Used today', 'आज इस्तेमाल', 'ಇಂದು ಬಳಕೆ', 'இன்று பயன்பாடு'],
    room: ['Room left', 'बाकी जगह', 'ಉಳಿದ ಮಿತಿ', 'மீதமுள்ள வரம்பு'],
    rate: ['Interest', 'ब्याज', 'ಬಡ್ಡಿ', 'வட்டி'],
    perYear: ['{{rate}}% a year', '{{rate}}% सालाना', 'ವರ್ಷಕ್ಕೆ {{rate}}%', 'ஆண்டுக்கு {{rate}}%'],
    daily: ['Each day, if every bill is paid on time', 'हर दिन, अगर हर बिल समय पर चुकाया जाए', 'ಪ್ರತಿ ದಿನ, ಎಲ್ಲಾ ಬಿಲ್ ಸಮಯಕ್ಕೆ ಪಾವತಿಸಿದರೆ', 'ஒவ்வொரு நாளும், எல்லா பில்லும் சரியான நேரத்தில் செலுத்தினால்'],
    chartAria: ['Amount used against a limit of {{limit}} for {{days}} days. {{answer}}', '{{days}} दिनों में {{limit}} की लिमिट में से इस्तेमाल। {{answer}}', '{{days}} ದಿನಗಳಲ್ಲಿ {{limit}} ಮಿತಿಯ ಬಳಕೆ. {{answer}}', '{{days}} நாட்களில் {{limit}} வரம்பில் பயன்பாடு. {{answer}}'],
    limitLine: ['Limit {{limit}}', 'लिमिट {{limit}}', 'ಮಿತಿ {{limit}}', 'வரம்பு {{limit}}'],
    over: ['{{over}} over', '{{over}} ज़्यादा', '{{over}} ಹೆಚ್ಚು', '{{over}} அதிகம்'],
    left: ['{{room}} left', '{{room}} बाकी', '{{room}} ಉಳಿದಿದೆ', '{{room}} மீதம்'],
    showDays: ['Show every day', 'हर दिन दिखाएँ', 'ಪ್ರತಿ ದಿನ ತೋರಿಸಿ', 'ஒவ்வொரு நாளும் காட்டு'],
    showChart: ['Show the chart', 'चार्ट दिखाएँ', 'ಚಾರ್ಟ್ ತೋರಿಸಿ', 'வரைபடம் காட்டு'],
    day: ['Day', 'दिन', 'ದಿನ', 'நாள்'],
    usedCol: ['Used', 'इस्तेमाल', 'ಬಳಕೆ', 'பயன்பாடு'],
    interestNote: ['Interest of {{amount}} is included in these days. It is charged at month end.', 'इन दिनों में {{amount}} ब्याज शामिल है। यह महीने के अंत में लगता है।', 'ಈ ದಿನಗಳಲ್ಲಿ {{amount}} ಬಡ್ಡಿ ಸೇರಿದೆ. ಅದನ್ನು ತಿಂಗಳ ಕೊನೆಯಲ್ಲಿ ಹಾಕಲಾಗುತ್ತದೆ.', 'இந்த நாட்களில் {{amount}} வட்டி சேர்க்கப்பட்டுள்ளது. மாத இறுதியில் வசூலிக்கப்படும்.'],
    change: ['Change bank settings', 'बैंक सेटिंग बदलें', 'ಬ್ಯಾಂಕ್ ಸೆಟ್ಟಿಂಗ್ ಬದಲಿಸಿ', 'வங்கி அமைப்பை மாற்று'],
    add: ['Add your bank limit', 'अपनी बैंक लिमिट जोड़ें', 'ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಮಿತಿ ಸೇರಿಸಿ', 'உங்கள் வங்கி வரம்பைச் சேர்'],
    addWhy: ['Ripple needs your limit and how much of it is used today. Then it can show the day it breaks.', 'Ripple को आपकी लिमिट और आज का इस्तेमाल चाहिए। फिर वह बता सकता है कि लिमिट किस दिन टूटेगी।', 'ನಿಮ್ಮ ಮಿತಿ ಮತ್ತು ಇಂದಿನ ಬಳಕೆ Ripple ಗೆ ಬೇಕು. ಆಗ ಅದು ಮಿತಿ ಮೀರುವ ದಿನವನ್ನು ತೋರಿಸುತ್ತದೆ.', 'உங்கள் வரம்பும் இன்றைய பயன்பாடும் Ripple-க்குத் தேவை. பிறகு வரம்பு தாண்டும் நாளைக் காட்டும்.'],
    name: ['Account name', 'खाते का नाम', 'ಖಾತೆಯ ಹೆಸರು', 'கணக்கின் பெயர்'],
    kind: ['Type', 'प्रकार', 'ವಿಧ', 'வகை'],
    cc: ['Cash credit', 'कैश क्रेडिट', 'ಕ್ಯಾಶ್ ಕ್ರೆಡಿಟ್', 'கேஷ் கிரெடிட்'],
    od: ['Overdraft', 'ओवरड्राफ्ट', 'ಓವರ್‌ಡ್ರಾಫ್ಟ್', 'ஓவர்டிராஃப்ட்'],
    usedHint: ['As your bank app shows it. Ripple adjusts the opening balance to match.', 'जैसा बैंक ऐप दिखाता है। Ripple शुरुआती बैलेंस उसी से मिला देता है।', 'ಬ್ಯಾಂಕ್ ಆ್ಯಪ್ ತೋರಿಸುವಂತೆ. Ripple ಆರಂಭಿಕ ಬಾಕಿಯನ್ನು ಅದಕ್ಕೆ ಹೊಂದಿಸುತ್ತದೆ.', 'வங்கி செயலி காட்டுவது போல. Ripple தொடக்க இருப்பை அதற்குப் பொருத்தும்.'],
    ratePct: ['Interest rate, % a year', 'ब्याज दर, % सालाना', 'ಬಡ್ಡಿ ದರ, ವರ್ಷಕ್ಕೆ %', 'வட்டி விகிதம், ஆண்டுக்கு %'],
    bankRules: ['Your bank’s rules', 'आपके बैंक के नियम', 'ನಿಮ್ಮ ಬ್ಯಾಂಕಿನ ನಿಯಮಗಳು', 'உங்கள் வங்கியின் விதிகள்'],
    bankRulesWhy: ['Banks differ. Copy these from your sanction letter.', 'हर बैंक अलग है। ये अपने सैंक्शन लेटर से लिखें।', 'ಬ್ಯಾಂಕ್‌ಗಳು ಬೇರೆ ಬೇರೆ. ನಿಮ್ಮ ಮಂಜೂರಾತಿ ಪತ್ರದಿಂದ ಬರೆಯಿರಿ.', 'வங்கிகள் வேறுபடும். அனுமதிக் கடிதத்திலிருந்து எழுதவும்.'],
    stockMargin: ['Stock margin, %', 'स्टॉक मार्जिन, %', 'ಸ್ಟಾಕ್ ಮಾರ್ಜಿನ್, %', 'சரக்கு மார்ஜின், %'],
    debtorMargin: ['Debtor margin, %', 'देनदार मार्जिन, %', 'ಸಾಲಗಾರರ ಮಾರ್ಜಿನ್, %', 'கடனாளி மார்ஜின், %'],
    ageLimit: ['Oldest debtor counted, days', 'सबसे पुराना देनदार, दिन', 'ಎಣಿಸುವ ಹಳೆಯ ಸಾಲ, ದಿನ', 'கணக்கிடும் பழைய கடன், நாட்கள்'],
    shelfLife: ['Statement is good for, months', 'स्टेटमेंट कितने महीने चलेगा', 'ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಎಷ್ಟು ತಿಂಗಳು ಮಾನ್ಯ', 'அறிக்கை எத்தனை மாதம் செல்லும்'],
    usePower: ['Hold me to drawing power', 'ड्रॉइंग पावर लागू करें', 'ಡ್ರಾಯಿಂಗ್ ಪವರ್ ಅನ್ವಯಿಸಿ', 'டிராயிங் பவரைப் பயன்படுத்து'],
    save: ['Save bank settings', 'बैंक सेटिंग सेव करें', 'ಬ್ಯಾಂಕ್ ಸೆಟ್ಟಿಂಗ್ ಉಳಿಸಿ', 'வங்கி அமைப்பைச் சேமி'],
    saved: ['Bank settings saved. The forecast is up to date.', 'बैंक सेटिंग सेव हुई। पूर्वानुमान ताज़ा है।', 'ಬ್ಯಾಂಕ್ ಸೆಟ್ಟಿಂಗ್ ಉಳಿಸಲಾಗಿದೆ. ಮುನ್ನೋಟ ನವೀಕರಿಸಲಾಗಿದೆ.', 'வங்கி அமைப்பு சேமிக்கப்பட்டது. கணிப்பு புதுப்பிக்கப்பட்டது.'],
    needNumber: ['Enter a number.', 'संख्या लिखें।', 'ಸಂಖ್ಯೆ ಬರೆಯಿರಿ.', 'எண்ணை உள்ளிடவும்.'],
    warn_NO_STATEMENT: ['No final stock statement yet, so Ripple is using the full sanctioned limit. Your bank may allow less.', 'अभी फ़ाइनल स्टॉक स्टेटमेंट नहीं है, इसलिए Ripple पूरी मंज़ूर लिमिट मान रहा है। बैंक कम दे सकता है।', 'ಇನ್ನೂ ಅಂತಿಮ ಸ್ಟಾಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಇಲ್ಲ, ಆದ್ದರಿಂದ Ripple ಪೂರ್ಣ ಮಂಜೂರಾದ ಮಿತಿಯನ್ನು ಬಳಸುತ್ತಿದೆ. ಬ್ಯಾಂಕ್ ಕಡಿಮೆ ಕೊಡಬಹುದು.', 'இறுதி சரக்கு அறிக்கை இல்லை, எனவே Ripple முழு அனுமதி வரம்பைப் பயன்படுத்துகிறது. வங்கி குறைவாக அனுமதிக்கலாம்.'],
    warn_STATEMENT_GETTING_OLD: ['The stock statement is getting old. Send a new one before {{date}}.', 'स्टॉक स्टेटमेंट पुराना हो रहा है। {{date}} से पहले नया भेजें।', 'ಸ್ಟಾಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಹಳೆಯದಾಗುತ್ತಿದೆ. {{date}} ಮೊದಲು ಹೊಸದು ಕಳುಹಿಸಿ.', 'சரக்கு அறிக்கை பழையதாகிறது. {{date}} முன் புதியதை அனுப்பவும்.'],
    warn_STATEMENT_TOO_OLD: ['The stock statement is too old since {{date}}. The bank may stop counting it.', '{{date}} से स्टॉक स्टेटमेंट बहुत पुराना है। बैंक इसे मानना बंद कर सकता है।', '{{date}} ರಿಂದ ಸ್ಟಾಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ತುಂಬಾ ಹಳೆಯದು. ಬ್ಯಾಂಕ್ ಅದನ್ನು ಪರಿಗಣಿಸದಿರಬಹುದು.', '{{date}} முதல் சரக்கு அறிக்கை மிகப் பழையது. வங்கி அதை ஏற்காமல் போகலாம்.'],
    warn_USED_ABOVE_DRAWING_POWER: ['The amount used is above drawing power.', 'इस्तेमाल ड्रॉइंग पावर से ज़्यादा है।', 'ಬಳಕೆ ಡ್ರಾಯಿಂಗ್ ಪವರ್‌ಗಿಂತ ಹೆಚ್ಚು.', 'பயன்பாடு டிராயிங் பவரை விட அதிகம்.'],
    warn_USED_ABOVE_LIMIT: ['The amount used is above the sanctioned limit.', 'इस्तेमाल मंज़ूर लिमिट से ज़्यादा है।', 'ಬಳಕೆ ಮಂಜೂರಾದ ಮಿತಿಗಿಂತ ಹೆಚ್ಚು.', 'பயன்பாடு அனுமதித்த வரம்பை விட அதிகம்.'],
  },
} as const satisfies Table

type Words<T> = { [N in keyof T]: { [K in keyof T[N]]: string } }

export function pick(index: 0 | 1 | 2 | 3): Words<typeof words> {
  return Object.fromEntries(Object.entries(words).map(([ns, rows]) =>
    [ns, Object.fromEntries(Object.entries(rows).map(([key, row]) => [key, (row as Row)[index]]))])) as Words<typeof words>
}
