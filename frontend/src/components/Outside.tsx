import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { Logo } from './Glyph'
import { SkeletonRows } from './ui'

/** The pages outside the app (sign in, set up, privacy, a wrong address): the same sheet, the logo on top, no menu. */
export function Outside({ title, sub, home = '/login', narrow, bare, children }: { title: ReactNode; sub?: ReactNode; home?: string; narrow?: boolean; bare?: boolean; children?: ReactNode }) {
  return (
    <div className={`place outside${narrow ? ' narrow' : ''}`}>
      <header className="outside-top"><Link to={home} aria-label="Ripple"><Logo /></Link></header>
      <main className="place-in">
        <div className="place-head"><div className="place-title"><h1 className="h1">{title}</h1>{sub && <p>{sub}</p>}</div></div>
        {bare ? children : <div className="leaf">{children}</div>}
      </main>
    </div>
  )
}

/** What shows for the moment a page takes to load: grey lines where the words will be. */
export function PlaceLoading() {
  return (
    <div className="place" aria-busy="true">
      <div className="place-in"><div className="place-head"><div className="skel" style={{ width: 320, height: 48 }} /></div><div className="leaf"><SkeletonRows rows={8} /></div></div>
    </div>
  )
}
