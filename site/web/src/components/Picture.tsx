import sizes from '../data/pictures.json' with { type: 'json' }

/** One picture, cut for laptops (two widths) and phones. The names and sizes come from site/tools/paint.py. */
export default function Picture({ wide, phone, className, eager }: { wide: string; phone: string; className?: string; eager?: boolean }) {
  const [w, h] = (sizes as Record<string, number[]>)[wide], [pw, ph] = (sizes as Record<string, number[]>)[phone]
  return (
    <picture aria-hidden="true">
      <source media="(max-width:760px)" srcSet={`/img/${phone}.avif`} width={pw} height={ph} />
      <img className={className} src={`/img/${wide}.avif`} srcSet={`/img/${wide}.avif 1440w, /img/${wide}@2.avif 2160w`} sizes="100vw" width={w} height={h} alt="" loading={eager ? 'eager' : 'lazy'} decoding="async" />
    </picture>
  )
}
