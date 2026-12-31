/** WhatsApp number for "Join the pilot": country code first, digits only, like 919876543210. While it is empty the button is left out. */
export const WHATSAPP = ''

/** Where the app itself is. The Docker image and start.py set it; while it is empty the "Open the sample factory" links are left out. */
export const APP: string = import.meta.env?.PUBLIC_APP_URL ?? ''

const HELLO = 'Hello, I run a factory on a bank limit and want to join the Ripple pilot.'
export const joinLink = () => (/^\d{11,15}$/.test(WHATSAPP) ? `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(HELLO)}` : null)
if (APP && !/^(https?:\/\/|\/(?!\/))/.test(APP)) throw new Error(`PUBLIC_APP_URL must start with / or https://, not ${APP}. In Git Bash, set MSYS_NO_PATHCONV=1.`)
