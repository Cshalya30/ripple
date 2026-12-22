// Pre-rebrand demo wording. Used only when VITE_BRAND=legacy, so the legacy build renders the old UI pixel for pixel
// (e2e/legacy-lock.mjs). A rebrand build folds these branches away and ships none of it.
// This is the one frontend file allowed to name the old textile demo (scripts/check_demo_words.py).
export const LEGACY_DEMO = {
  loginDemo: 'Open demo business: Mahalakshmi Fabrics',
  legalDemo: 'The demo business, Mahalakshmi Fabrics, is made-up data.',
  shellHint: 'ENG, BOOK, PAY KAVERI, DAY 34',
  paletteHint: 'Party, screen, DAY 34, PAY KAVERI, FIX',
  materialPlaceholder: 'Indigo dye',
  inventoryEmpty: 'Add the yarn, dye, thread or packing you buy.',
}
