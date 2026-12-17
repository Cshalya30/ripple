// /_brand — rebrand builds only (App.tsx folds the route out of a legacy build). The three directions side by side,
// for the founders to screenshot and pick A, B or C (rebrand-kit PROMPT 02 §7). Each column is a nested
// [data-brand] wrapper, so it uses exactly the variables the app and site use.
import { formatLakhWords, formatPaise } from '../lib/money'
import { BrandDevice, BrandMark } from './BrandArt'

const DIRECTIONS = [
  { id: 'A', name: 'Kraft Board', story: 'Material: board, stamp and ink', dark: '#151412', sig: '#C8894B', light: '#F6F1E9', tint: '#6B4226', accent: '#8A5A2B' },
  { id: 'B', name: 'Tide & Tangerine', story: 'Flow: one late payment spreading', dark: '#0B3A47', sig: '#F7A04A', light: '#F7F1E6', tint: '#4FC3B5', accent: '#0F6B78' },
  { id: 'C', name: 'Saffron Ledger', story: 'Money: a document a bank would accept', dark: '#1F2A6B', sig: '#EF8A3C', light: '#FBF6EE', tint: '#3E56B8', accent: '#3E56B8' },
] as const

// Illustrative figures (the deck's example chain), not a real business.
const ROWS = [
  { label: 'Shree Foods, 12 days late', paise: 1_45_000_00 },
  { label: 'Kraft reel (not bought)', paise: -1_11_111_00 },
  { label: 'Bank limit headroom', paise: 8_88_888_00 },
]
const SHORT = 1_39_550_00   // shown with the word "Short by", so no minus sign (run_C §B.4 rule 4)

export default function BrandPreview() {
  return (
    <div className="rb-preview">
      <header className="rb-preview-head">
        <h1>Ripple — brand directions</h1>
        <p>Same app, same rules, three looks. Pick one; set VITE_BRAND to its letter. Figures are illustrative.</p>
      </header>
      <div className="rb-preview-grid">
        {DIRECTIONS.map((d) => (
          <section key={d.id} data-brand={d.id} className="rb-col" aria-labelledby={`rb-${d.id}`}>
            <div className="r-grain rb-col-hero">
              <div>
                <p className="r-eyebrow" style={{ margin: 0, display: 'flex', gap: 8, alignItems: 'center' }}>
                  <span style={{ color: 'var(--brand-signature)', display: 'inline-flex' }}><BrandMark size={20} /></span>
                  {d.id} · {d.name}
                </p>
                <h2 id={`rb-${d.id}`}>Know the day money runs short, before it does.</h2>
              </div>
              <BrandDevice brand={d.id} />
              <div className="rb-row">
                <button type="button" className="r-btn">Open demo</button>
                <a className="r-link-on-dark" href="#rb-money">How it works</a>
              </div>
            </div>

            <div className="rb-block">
              <h3>Colours · {d.story}</h3>
              <div className="rb-swatches">
                <div className="rb-swatch" style={{ background: 'var(--brand-dark)', color: 'var(--brand-light)' }}><b>Dark</b>{d.dark}</div>
                <div className="rb-swatch" style={{ background: 'var(--brand-signature)', color: 'var(--brand-dark)' }}><b>Signature</b>{d.sig}</div>
                <div className="rb-swatch" style={{ background: 'var(--brand-light)', color: 'var(--brand-dark)' }}><b>Light</b>{d.light}</div>
                <div className="rb-swatch" style={{ background: 'var(--brand-tint)', color: 'var(--brand-on-tint)' }}><b>Tint</b>{d.tint}</div>
                <div className="rb-swatch" style={{ background: 'var(--accent)', color: 'var(--bg-paper)' }}><b>Accent</b>{d.accent}</div>
              </div>
              <p className="rb-note">Signature is never text on a light ground; links and focus on paper use the accent.</p>
            </div>

            <div className="rb-block" id={d.id === 'A' ? 'rb-money' : undefined}>
              <h3>Money table · tabular figures</h3>
              <table className="rb-money">
                <tbody>
                  {ROWS.map((r) => (
                    <tr key={r.label}><td>{r.label}</td><td className="num">{formatPaise(r.paise)}</td></tr>
                  ))}
                  <tr><td className="short">Short by, Mon 18 Jan</td><td className="num short">{formatPaise(SHORT)}</td></tr>
                </tbody>
              </table>
              <p className="rb-note">In words: short by {formatLakhWords(SHORT)}. <a className="rb-link" href="#rb-money">See the chain</a></p>
            </div>

            <div className="rb-block">
              <h3>Kannada · ಕನ್ನಡ</h3>
              <p className="rb-kn" lang="kn">ಸೋಮವಾರ 18 ಜನವರಿಯಂದು ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ {formatPaise(SHORT)} ಕಡಿಮೆ ಆಗುತ್ತದೆ. ಅಂದರೆ ಸುಮಾರು {formatLakhWords(SHORT, 'kn')}.</p>
              <p className="rb-note">Sample copy: needs a native speaker's review before any public use.</p>
            </div>

            <div className="rb-block">
              <h3>Buttons</h3>
              <div className="rb-row">
                <button type="button" className="r-btn on-light">Collect now</button>
                <button type="button" className="rb-btn-secondary">Later</button>
              </div>
            </div>
          </section>
        ))}
      </div>
    </div>
  )
}
