import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { api, errorText } from '../lib/api'
import { amPm } from '../lib/format'
import { useMe, useMorning, useWrite } from '../lib/queries'
import { useUI } from '../lib/store'
import { ErrorNote, Section, Seg } from './ui'

type Lang = 'en' | 'kn' | 'hi'
const LANGS: { value: Lang; label: string }[] = [{ value: 'en', label: 'English' }, { value: 'kn', label: 'ಕನ್ನಡ' }, { value: 'hi', label: 'हिन्दी' }]

/** Today's message, written by the server at the time set for this business. Ripple never sends it: the button opens WhatsApp with the words typed in. */
export function Morning() {
  const { t } = useTranslation()
  const me = useMe().data
  const ui = useUI()
  const morning = useMorning()
  const run = useWrite((_: void) => api.post('/morning/run'))
  const mine = me?.prefs.language_ui as Lang
  const [picked, setPicked] = useState<Lang | null>(null)
  const lang = picked ?? (LANGS.some((l) => l.value === mine) ? mine : 'en')
  if (!morning.data) return morning.isError ? <ErrorNote text={errorText(morning.error)} retry={() => morning.refetch()} /> : null
  const { message: m, time, enabled } = morning.data
  const said = m?.texts[lang]
  return (
    <Section title={t('morning.title')} aside={m && <Seg label={t('morning.language')} value={lang} options={LANGS} onChange={setPicked} />}>
      {said ? (
        <>
          <div className="bubble" lang={lang}>
            <p>{said.lead}</p>
            {said.ways.map((w) => <p key={w.kind}><strong>{w.name}</strong> {w.line}</p>)}
            <p>{said.end}</p>
          </div>
          <div className="row-wrap">
            <a className="btn btn-primary" href={said.whatsapp} target="_blank" rel="noopener noreferrer">{t('morning.open')}</a>
            <button className="btn btn-secondary" onClick={() => navigator.clipboard.writeText(said.text).then(() => ui.toast(t('morning.copied')), () => ui.toast(t('morning.copyFailed')))}>{t('morning.copy')}</button>
            {m!.out_of_date && <button className="btn btn-secondary" disabled={run.isPending} onClick={() => run.mutate()}>{t('morning.again')}</button>}
          </div>
          <p className="small muted">{t('morning.written', { time: amPm(m!.ran_at) })} {m!.out_of_date && t('morning.old')} {t('morning.youSend')}</p>
        </>
      ) : (
        <div className="stack" style={{ gap: 12, alignItems: 'flex-start' }}>
          <p style={{ margin: 0 }}>{t(enabled ? 'morning.waits' : 'morning.off', { time: amPm(time) })}</p>
          <button className="btn btn-secondary" disabled={run.isPending} onClick={() => run.mutate()}>{t('morning.now')}</button>
        </div>
      )}
      {run.isError && <ErrorNote text={errorText(run.error)} />}
      <p className="small"><Link to="/app/settings">{t('morning.change')}</Link></p>
    </Section>
  )
}
