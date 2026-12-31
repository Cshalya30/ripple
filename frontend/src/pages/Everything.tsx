import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { Place } from '../components/Place'
import { FEATURES, type Feature } from '../lib/features'
import { isFinance } from '../lib/roles'
import { useOpenFeature } from '../lib/openFeature'
import type { Me } from '../lib/types'

/** Every part of Ripple on one page. The list lives in lib/features.ts. */
export default function Everything({ me }: { me: Me }) {
  const { t, i18n } = useTranslation()
  const finance = isFinance(me.user.role)
  const open = useOpenFeature(finance)
  const inside = (f: Feature) => <><strong>{t(`f.${f.k}` as 'f.today')}</strong>{i18n.language.startsWith('en') && <span>{f.line}</span>}{f.built && <em>{t('p.built')}</em>}</>
  return (
    <Place bare title={t('p.all')} sub={t('p.allWhy')}>
      <div className="every">
        {FEATURES.map(({ g, items }) => {
          const mine = items.filter((f) => finance || !f.money)
          return mine.length > 0 && (
            <section key={g} className={`leaf every-${g}`} aria-labelledby={`every-${g}`}>
              <h2 id={`every-${g}`} className="section-title">{t(`p.g_${g}`)}</h2>
              <ul>{mine.map((f) => <li key={f.k}>{f.to.startsWith('do:') ? <button onClick={open(f.to)} disabled={!open(f.to)}>{inside(f)}</button> : <Link to={f.to}>{inside(f)}</Link>}</li>)}</ul>
            </section>
          )
        })}
      </div>
    </Place>
  )
}
