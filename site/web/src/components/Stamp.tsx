/** A rubber stamp on every sheet that carries made-up figures. It lands once. */
export default function Stamp({ className = '' }: { className?: string }) {
  return <span className={`stamp ${className}`} data-stamp="">Sample figures</span>
}
