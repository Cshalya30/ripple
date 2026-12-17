// Entry for rebrand builds only (VITE_BRAND = A | B | C). main.tsx imports this dynamically before mounting, and a
// legacy build never contains it. Order matters: tokens → brand layer → effects → bridge (legacy names → Ledger).
import '@fontsource-variable/anek-kannada/wght.css'
import './fonts.css'
import './tokens.css'
import './brands.css'
import './effects.css'
import './bridge.css'
import './app.css'
import { applyTheme } from './theme'

applyTheme()
