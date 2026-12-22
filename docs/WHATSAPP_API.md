# What it takes to send the morning message by WhatsApp

Read on 22 December 2026. Nothing here is built. Today Ripple writes the message and a person presses send (`wa.me` link). WhatsApp Web is not
automated and must not be: Meta's terms do not allow it and the number can be blocked.

## What is needed

1. A Meta developer account, an app, a business portfolio, a WhatsApp Business account, a phone number that is not in use in the normal WhatsApp app,
   a system user token, and a public HTTPS webhook. [Get started](https://developers.facebook.com/docs/whatsapp/cloud-api/get-started/)
2. An approved message template in each language. A daily limit warning would be submitted as **utility**: it must be about something the person
   asked for or needs, with no promotion. A balance update is one of Meta's own examples. Review takes up to 24 hours, and Meta may move a template
   to marketing. [Templates](https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates/),
   [categories](https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization)
3. Hindi (`hi`) and Kannada (`kn`) are supported. [Languages](https://developers.facebook.com/docs/whatsapp/business-management-api/message-templates/supported-languages)
4. The owner's clear opt-in, naming the business that will write to them. [Opt-in](https://developers.facebook.com/docs/whatsapp/overview/getting-opt-in/)
5. A new portfolio can start conversations with 250 different people in 24 hours. It rises to 2,000 after business verification or enough
   good-quality messages. [Limits](https://developers.facebook.com/docs/whatsapp/messaging-limits/)

## What it costs

| What | Price | Source |
| --- | --- | --- |
| How it is charged | Per delivered template message, by category and country (since 1 July 2025) | [Meta, pricing](https://developers.facebook.com/docs/whatsapp/pricing/) |
| Service messages (replies within 24 hours) | First 1,000 a month per number free, charged after that since 1 October 2026 | Same page |
| Accounts billed in India | Must move to rupee billing by 31 December 2026 | Same page |
| Utility message, India | About Rs 0.115 before 18% GST. **Not checked against Meta:** its page did not show the rupee figure | [Third party](https://productgrowth.in/tools/engagement/whatsapp-business-platform/) |
| Marketing message, India | About Rs 0.863 before GST. **Not checked against Meta** | Same third party |

If the third-party figure is right, one utility message a day for 30 days is about Rs 3.45 before GST, or Rs 4.07 with it, per business.
Check the rate card in Meta's billing screen before promising a price.

Meta's [marketing page](https://whatsappbusiness.com/products/platform-pricing/) describes free service messages differently from its developer page.
The developer page is used here.

## What would change in Ripple

- `services/morning.py` already writes the text once a day at the chosen time. A sender would read `morning_message` after `write()`.
- A template has fixed words with numbered blanks, so the three ways would become blanks in one approved template per language and per case
  (over the limit, no way out, all clear).
- New records: opt-in with date and wording, the message id, and delivered or failed from the webhook. A failed message must show on Today.
- The token is a secret for `.env`, never for the browser.
