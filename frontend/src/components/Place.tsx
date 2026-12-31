import { motion } from 'motion/react'
import { createContext, useContext, useEffect, useId, useRef, type ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { SPRING } from './kit'

export interface Fact { k: ReactNode; n: ReactNode; m?: ReactNode; tone?: 'warn' | 'bad' | 'good'; to?: string; onClick?: () => void }

export function Facts({ facts }: { facts: Fact[] }) {
  return (
    <div className="place-facts">
      {facts.map((f, i) => {
        const inside = <><span className="k">{f.k}</span><span className="n">{f.n}</span>{f.m && <span className="m">{f.m}</span>}</>
        const name = `fact ${f.tone ?? ''}`
        return f.to ? <Link key={i} to={f.to} className={name}>{inside}</Link> : f.onClick ? <button key={i} onClick={f.onClick} className={name}>{inside}</button> : <div key={i} className={name}>{inside}</div>
      })}
    </div>
  )
}

/** A screen: its name and figures on top, its parts underneath. `flaps` switch what the part shows. `bare` leaves the parts to the children. */
export function Place({ title, sub, facts, actions, flaps, bare, narrow, className = '', children }: {
  title: ReactNode; sub?: ReactNode; facts?: Fact[]; actions?: ReactNode; flaps?: ReactNode; bare?: boolean; narrow?: boolean; className?: string; children: ReactNode
}) {
  return (
    <div className={`place${narrow ? ' narrow' : ''} ${className}`}>
      <div className="place-in">
        <header className="place-head">
          <div className="place-title"><h1 className="h1">{title}</h1>{sub && <p>{sub}</p>}{actions && <div className="row-wrap">{actions}</div>}</div>
          {facts && facts.length > 0 && <Facts facts={facts} />}
        </header>
        {flaps}
        {bare ? children : <div className="leaf">{children}</div>}
      </div>
    </div>
  )
}

const PlateId = createContext('')
/** The plate that slides behind the chosen tab. */
const Plate = ({ on }: { on: boolean }) => { const id = useContext(PlateId); return on ? <motion.i className="plate" layoutId={id} transition={SPRING} aria-hidden="true" /> : null }

/** On a phone the row of tabs scrolls: bring the open one into sight, without moving the page. */
function useInSight<T extends HTMLElement>(on: boolean) {
  const ref = useRef<T>(null)
  useEffect(() => { const b = ref.current, row = b?.parentElement; if (on && b && row) row.scrollLeft = b.offsetLeft - (row.clientWidth - b.offsetWidth) / 2 }, [on])
  return ref
}
export function Flap({ on, onClick, children }: { on: boolean; onClick: () => void; children: ReactNode }) {
  const ref = useInSight<HTMLButtonElement>(on)
  return <button ref={ref} role="tab" aria-selected={on} onClick={onClick}><Plate on={on} /><span>{children}</span></button>
}
export function FlapLink({ on, to, children }: { on: boolean; to: string; children: ReactNode }) {
  const ref = useInSight<HTMLAnchorElement>(on)
  return <Link ref={ref} to={to} role="tab" aria-selected={on}><Plate on={on} /><span>{children}</span></Link>
}
export const Flaps = ({ label, children }: { label?: string; children: ReactNode }) => <PlateId.Provider value={`flaps-${useId()}`}><div className="flaps" role="tablist" aria-label={label}>{children}</div></PlateId.Provider>
