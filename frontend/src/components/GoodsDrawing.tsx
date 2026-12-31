/** Thin line drawings for the two goods the sample factory uses. Any other goods get no drawing: a wrong picture is worse than none. */
export function GoodsDrawing({ name }: { name: string | null | undefined }) {
  if (!name) return null
  if (/round bar|\brods?\b/i.test(name)) return <Bars />
  if (/bracket/i.test(name)) return <Bracket />
  return null
}

function Bars() {
  const r = 11
  const rows = [[4, 0], [3, 1], [2, 2]].flatMap(([n, y]) => Array.from({ length: n }, (_, i) => ({ cx: 40 + (i + y / 2) * 23, cy: 84 - y * 19.5, top: y === 2 })))
  return (
    <svg className="goods" viewBox="20 0 260 100" aria-hidden="true">
      {rows.map(({ cx, cy, top }, i) => (
        <g key={i} fill="none" stroke={top ? '#F0AA3A' : 'currentColor'} strokeWidth="1.3">
          <circle cx={cx} cy={cy} r={r} /><circle cx={cx} cy={cy} r="4" opacity=".5" />
          <path d={`M${cx - 3} ${cy - r}l168 -44M${cx + r - 1.5} ${cy + 5}l168 -44a${r} ${r} 0 0 0 ${-r - 1} ${-r - 5}`} opacity=".75" />
        </g>
      ))}
    </svg>
  )
}

function Bracket() {
  return (
    <svg className="goods" viewBox="0 0 260 100" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.3">
      <g opacity=".9"><path d="M62 90L142 66L212 84L132 110Z M62 90V82L142 58V66M142 58L150 60M132 110V102L212 76V84" /><path d="M62 82L132 102" /><path d="M142 58V8L212 26V76M142 8L150 5L220 23V73L212 76M212 26L220 23M150 5" /></g>
      <g stroke="#F0AA3A" strokeWidth="1.6"><ellipse cx="162" cy="34" rx="6" ry="8.5" /><ellipse cx="193" cy="42" rx="6" ry="8.5" /><ellipse cx="102" cy="84" rx="10" ry="4.5" /><ellipse cx="146" cy="88" rx="10" ry="4.5" opacity=".5" /></g>
    </svg>
  )
}
