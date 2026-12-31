import { Link } from 'react-router-dom'
import { Outside } from '../components/Outside'
import { Place } from '../components/Place'

/** Shown for any address that is not a page. `inApp` keeps the menu and offers the way back to the user's own home. */
export function NotFound({ home = '/login', inApp = false }: { home?: string; inApp?: boolean }) {
  const title = 'This page does not exist'
  const body = (
    <div role="alert">
      <p className="lead">The address may be mistyped, or the page may have moved.</p>
      <div className="row-wrap" style={{ marginTop: 20 }}>
        <Link className="btn btn-primary" to={home}>{inApp ? 'Back to your home screen' : 'Go to sign in'}</Link>
        {inApp && home !== '/app/clients' && <Link className="btn btn-secondary" to="/app/everything">See everything Ripple does</Link>}
      </div>
    </div>
  )
  return inApp ? <Place narrow title={title}>{body}</Place> : <Outside narrow title={title}>{body}</Outside>
}
