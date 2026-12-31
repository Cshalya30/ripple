import { useTranslation } from 'react-i18next'
import { MunimPanel } from '../components/Munim'
import { Place } from '../components/Place'
import { useAnchor } from '../lib/anchor'
import { rupees, shortDate } from '../lib/format'
import type { Me } from '../lib/types'

export default function Ask({ me }: { me: Me }) {
  const { t } = useTranslation()
  useAnchor(true)
  return (
    <Place narrow bare title={t('go.ask')}>
      <div className="leaf ask-page"><MunimPanel me={me} page /></div>
      <section className="leaf say" id="entry" aria-labelledby="say-title">
        <div className="say-head"><h2 className="section-title" id="say-title">{t('p.sayTitle')}</h2><em>{t('p.built')}</em></div>
        <p className="muted">{t('p.sayWhy')}</p>
        <ol>
          <li><h3>{t('p.say1')}</h3><p className="bubble">{t('p.say1Text')}</p></li>
          <li><h3>{t('p.say2')}</h3>
            <dl className="facts"><div><dt>{t('p.f_party')}</dt><dd>Buyer E</dd></div><div><dt>{t('p.f_amount')}</dt><dd>{rupees(12000000)}</dd></div><div><dt>{t('p.f_due')}</dt><dd>{shortDate('2027-02-10')}</dd></div></dl></li>
          <li><h3>{t('p.say3')}</h3><p>{t('p.say3Text')}</p></li>
        </ol>
        <p className="muted small">{t('p.sample')}</p>
      </section>
    </Place>
  )
}
