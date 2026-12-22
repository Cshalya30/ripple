/** The marigold line: one stroke that starts on the hero wall and ends as the "Used" bar on the stock statement. Drawn by scroll (scripts/motion.ts); whole without a script. */
export default function Thread({ wide, tall, h, th }: { wide?: string; tall?: string; h: number; th: number }) {
  const one = (d: string, w: number, tallness: number, stroke: number, cls: string) => (
    <svg className={`thread ${cls}`} viewBox={`0 0 ${w} ${tallness}`} aria-hidden="true"><path d={d} pathLength={1} strokeWidth={stroke} /></svg>
  )
  return <>{wide && one(wide, 1440, h, 9, 'dt')}{tall && one(tall, 390, th, 5.5, 'ph')}</>
}
