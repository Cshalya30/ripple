import { MunimPanel } from '../components/Munim'
import type { Me } from '../lib/types'

export default function Ask({ me }: { me: Me }) {
  return <div className="ask-page"><MunimPanel me={me} page /></div>
}
