# Feature map

Written from `design/today/features.mjs` (run `node design/today/feature_map.mjs` after a change). Checked against the routes, menus and API of tag `hackathon-final` and of this build on 30 December 2026.

**Rule:** every feature is two taps or fewer from Today, on a laptop and on a phone.

**Before Round 4:** 14 of 39 features were three or four taps away, because they sat under More, then Advanced.
**Now:** Today shows seven places directly (Today, Money, Orders, Bank, Bring records, Ask, Everything). "Everything" lists all 39 with a direct link each, so the longest route is two taps.

"Works" means it works on sample data, not yet proven with a real factory. "Being built" is said on the screen too.

## See it coming

| Feature | What it is for | From | Opens | Taps before | Taps now | State |
| --- | --- | --- | --- | --- | --- | --- |
| Today | The day money runs short, why, and what to do about it | hackathon | `/app/today` | 0 | 0 | Works |
| The next 90 days | Your cash on every day ahead, from your own bills | hackathon | `/app/book` | 3 | 2 | Works |
| Ripple chain | Follow one late payment through steel, orders and cash | hackathon | `/app/engine` | 3 | 2 | Works |
| Day by day | Play the days forward and see what happens on each | hackathon | `/app/engine?view=timeline` | 4 | 2 | Works |
| How a day is decided | Every step Ripple took to work out one day | hackathon | `/app/engine?view=decisions` | 4 | 2 | Works |
| What could go wrong | How likely a short day is, from how late each buyer has paid before | hackathon | `/app/book?tab=risk` | 3 | 2 | Works |
| Safe to spend | The most that can go out today without a short day later | hackathon | `/app/book?tab=risk#safe` | 4 | 2 | Works |
| Compare two plans | Change a date or an amount and see both lines together | hackathon | `/app/engine?what-if=1` | 4 | 2 | Works |

## Act on it

| Feature | What it is for | From | Opens | Taps before | Taps now | State |
| --- | --- | --- | --- | --- | --- | --- |
| Cash, Chase, Hold | Three ways out, each tested on your own dates | v5 | `/app/today` | 0 | 0 | Works |
| Do today | The short list for this morning | hackathon | `/app/today#do` | 0 | 0 | Works |
| Morning message | Written for you at 6:58 AM. You press send | v5 | `/app/today#message` | 0 | 0 | Works |
| Ways to fix it | More fixes, with what each one costs | hackathon | `/app/book#fixes` | 4 | 2 | Works |
| Can I take this order? | Test a new order before you say yes | hackathon | `/app/orders?tab=new` | 2 | 2 | Works |
| If I make this payment | Pay now, on the day, in halves or later: what each does | hackathon | `/app/book?tab=risk#pay` | 4 | 2 | Works |
| Remind a buyer | A ready message for one bill | hackathon | `dialog:reminder` | 1 | 1 | Works |
| Call a buyer | Ripple phones, asks for a date and writes it down | hackathon | `dialog:call` | 1 | 1 | Being built |

## Your records

| Feature | What it is for | From | Opens | Taps before | Taps now | State |
| --- | --- | --- | --- | --- | --- | --- |
| Bring your records | Tally export or a CSV from Excel. PDF and other software: being built | v5 | `/app/import` | 2 | 2 | Works |
| Buyers and suppliers | Who owes you, whom you owe, and how each one pays | hackathon | `/app/khata` | 1 | 1 | Works |
| Buyer record | One buyer: every bill and how late it was paid | hackathon | `drawer:party` | 2 | 2 | Works |
| Orders | What you promised and when it will really leave | hackathon | `/app/orders` | 1 | 1 | Works |
| Purchases | What you have ordered and when it must be paid | hackathon | `/app/orders?tab=purchase` | 2 | 2 | Works |
| Stock | What is on the racks, what is free, what will run out | hackathon | `/app/inventory` | 2 | 2 | Works |
| What goes into a product | The material each product needs | hackathon | `/app/inventory#recipes` | 3 | 2 | Works |
| All entries | Every payment in and out | hackathon | `/app/khata?tab=entries` | 2 | 2 | Works |
| Record a payment | Money in or out, against a bill | hackathon | `dialog:payment` | 2 | 2 | Works |
| Add an order or a bill | Type it once, the forecast changes | hackathon | `/app/orders#add` | 2 | 2 | Works |
| Checks on your books | Paid twice, paid too much, or bills that do not add up | hackathon | `/app/book?tab=risk#checks` | 4 | 2 | Works |
| Describe your business | Set it up in your own words | hackathon | `/setup` | 3 | 2 | Works |
| Download a datasheet | Everything about one buyer, or the whole business | hackathon | `/app/settings#data` | 3 | 2 | Works |

## The bank

| Feature | What it is for | From | Opens | Taps before | Taps now | State |
| --- | --- | --- | --- | --- | --- | --- |
| Bank limit | How much is free, and the day it is crossed | v5 | `/app/bank` | 1 | 1 | Works |
| Ready to ask the bank | The next 12 months the way a bank reads them | Round 4 | `/app/bank#ask` | 1 | 1 | Works |
| Stock statement | The monthly paper your bank asks for, drafted | v5 | `/app/bank#statement` | 1 | 1 | Works |

## Help and settings

| Feature | What it is for | From | Opens | Taps before | Taps now | State |
| --- | --- | --- | --- | --- | --- | --- |
| Ask Ripple | Ask by typing or speaking. Answers only from your records | hackathon | `/app/ask` | 1 | 1 | Works |
| Add by speaking | Say a new customer or a bill, check it, save it | Round 4 | `/app/ask#entry` | 1 | 1 | Being built |
| Search | Jump to any buyer, order or day | hackathon | `dialog:search` | 2 | 2 | Works |
| Alerts | What needs you today | hackathon | `menu:alerts` | 1 | 1 | Works |
| English, Kannada, Hindi, Tamil | The whole app in your language | hackathon | `/app/settings#language` | 2 | 2 | Works |
| People and access | Your son, your accounts person, your supervisor | hackathon | `/app/settings#team` | 3 | 2 | Works |
| Settings | Limit, working days, message time, text size | hackathon | `/app/settings` | 2 | 2 | Works |

## Not carried over

- **The CA desk** (`/app/clients`): the founder's decision of 29 December is that Ripple is for owners, not CAs. Its stock statement moves to the owner's Bank page. The code stays until the founder says to remove it.

## Links that do not exist yet

The `#safe`, `#pay`, `#checks`, `#recipes`, `#ask`, `#entry`, `?view=` and `?what-if=` addresses are to be added when the screens are rebuilt, so "Everything" can open the exact place and not only the page.
