/** Every feature, one line each, and where it opens. The Everything page, FEATURE_MAP.md and the two-tap check are all made from this list.
    `built: true` means it is still being built, and the page says so. A `do:` link opens a window instead of a page. */
export interface Feature { k: string; line: string; to: string; built?: true; money?: true }
export const FEATURES: { g: 'ahead' | 'act' | 'records' | 'bank' | 'help'; items: Feature[] }[] = [
  { g: 'ahead', items: [
    { k: 'today', line: 'The day money runs short, why, and what to do about it', to: '/app/today', money: true },
    { k: 'ahead', line: 'Your cash on every day ahead, from your own bills', to: '/app/book', money: true },
    { k: 'chain', line: 'Follow one late payment through steel, orders and cash', to: '/app/engine?view=network', money: true },
    { k: 'days', line: 'Play the days forward and see what happens on each', to: '/app/engine?view=flow', money: true },
    { k: 'decided', line: 'Every step Ripple took to work out one day', to: '/app/engine?view=decisions', money: true },
    { k: 'risk', line: 'How likely a short day is, from how late each buyer has paid before', to: '/app/book?tab=risk', money: true },
    { k: 'safe', line: 'The most that can go out today without a short day later', to: '/app/book?tab=risk#safe', money: true },
    { k: 'compare', line: 'Change a date or an amount and see both lines together', to: '/app/engine?what-if=1', money: true },
  ] },
  { g: 'act', items: [
    { k: 'ways', line: 'Three ways out, each tested on your own dates', to: '/app/today#side', money: true },
    { k: 'todo', line: 'The short list for this morning', to: '/app/today#do', money: true },
    { k: 'message', line: 'Written for you every morning. You press send', to: '/app/today#message', money: true },
    { k: 'fixes', line: 'More ways to fix a short day, with what each one costs', to: '/app/book#fixes', money: true },
    { k: 'neworder', line: 'Test a new order before you say yes', to: '/app/orders?tab=new', money: true },
    { k: 'pay', line: 'Pay now, on the day, in halves or later: what each one does', to: '/app/book?tab=risk#pay', money: true },
    { k: 'remind', line: 'A ready message for one bill. You press send', to: 'do:remind', money: true },
    { k: 'call', line: 'Ripple phones, asks for a date and writes it down', to: 'do:call', built: true, money: true },
  ] },
  { g: 'records', items: [
    { k: 'bring', line: 'A Tally export or a sheet from Excel. PDF and other software: being built', to: '/app/import', money: true },
    { k: 'parties', line: 'Who owes you, whom you owe, and how each one pays', to: '/app/khata', money: true },
    { k: 'record', line: 'One buyer: every bill and how late it was paid', to: 'do:party', money: true },
    { k: 'orders', line: 'What you promised and when it will really leave', to: '/app/orders' },
    { k: 'purchases', line: 'What you have ordered and when it must be paid', to: '/app/orders?tab=purchase' },
    { k: 'stock', line: 'What is on the racks, what is free, what will run out', to: '/app/inventory' },
    { k: 'recipes', line: 'The material each product needs', to: '/app/inventory#recipes' },
    { k: 'entries', line: 'Every payment in and out', to: '/app/khata?tab=entries', money: true },
    { k: 'payment', line: 'Money in or out, against a bill', to: 'do:payment', money: true },
    { k: 'add', line: 'Type it once and the forecast changes', to: '/app/orders?tab=new', money: true },
    { k: 'checks', line: 'Paid twice, paid too much, or bills that do not add up', to: '/app/book?tab=risk#checks', money: true },
    { k: 'describe', line: 'Set it up in your own words', to: '/setup', money: true },
    { k: 'datasheet', line: 'Everything about one buyer, or the whole business', to: '/app/settings#data', money: true },
  ] },
  { g: 'bank', items: [
    { k: 'limit', line: 'How much is free, and the day it is crossed', to: '/app/bank', money: true },
    { k: 'askbank', line: 'The next 12 months the way a bank reads them', to: '/app/bank#ask', money: true },
    { k: 'statement', line: 'The monthly paper your bank asks for, drafted from your records', to: '/app/bank#statement', money: true },
  ] },
  { g: 'help', items: [
    { k: 'ask', line: 'Ask by typing or speaking. Answers only from your records', to: '/app/ask' },
    { k: 'speak', line: 'Say a new customer or a bill, check it, save it', to: '/app/ask#entry', built: true },
    { k: 'search', line: 'Jump to any buyer, order or screen', to: 'do:search' },
    { k: 'alerts', line: 'What needs you today', to: 'do:alerts', money: true },
    { k: 'languages', line: 'The main screens in four languages. Drafts, waiting for a fluent speaker', to: '/app/settings#language' },
    { k: 'people', line: 'Your son, your accounts person, your supervisor', to: '/app/settings#team', money: true },
    { k: 'settings', line: 'Working days, message time, text size, colours', to: '/app/settings' },
  ] },
]
