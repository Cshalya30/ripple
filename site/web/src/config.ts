/** WhatsApp number for "Join the pilot": country code first, digits only, like 919876543210. While it is empty the buttons are left out. */
export const WHATSAPP = ''

const HELLO = {
  owner: 'Hello, I run a factory on a bank limit and want to join the Ripple pilot.',
  ca: 'Hello, I am a CA and want to join the Ripple pilot.',
}
export const joinLink = (who: keyof typeof HELLO) => (/^\d{11,15}$/.test(WHATSAPP) ? `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(HELLO[who])}` : null)
