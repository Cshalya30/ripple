/** Custom 16px domain glyphs, 1.5px strokes (PRD 17.8). */
import type { SVGProps } from 'react'

export type GlyphName =
  | 'CASH_RECEIPT' | 'SUPPLIER_PAYMENT' | 'INVENTORY_ARRIVAL' | 'PRODUCTION_START' | 'PRODUCTION_COMPLETE'
  | 'DELIVERY' | 'OTHER_EXPENSE' | 'CREDIT_DRAWDOWN' | 'CREDIT_REPAYMENT' | 'SUPPLIER' | 'CUSTOMER' | 'SEAL' | 'NIB'
  | 'CHECK' | 'CROSS' | 'CLOCK' | 'WAIT' | 'DOT'

const paths: Record<GlyphName, JSX.Element> = {
  CASH_RECEIPT: (<><path d="M2.5 9.5v4h11v-4" /><path d="M8 2v8" /><path d="M5 7l3 3 3-3" /></>),
  SUPPLIER_PAYMENT: (<><path d="M2.5 9.5v4h11v-4" /><path d="M8 10V2" /><path d="M5 5l3-3 3 3" /></>),
  INVENTORY_ARRIVAL: (<><path d="M2.5 6.5h11v7h-11z" /><path d="M2.5 6.5L4 3h8l1.5 3.5" /><path d="M8 8v3.5" /><path d="M6.5 10l1.5 1.5L9.5 10" /></>),
  PRODUCTION_START: (<><path d="M2 8c2-3 10-3 12 0-2 3-10 3-12 0z" /><path d="M5 8h6" /></>),
  PRODUCTION_COMPLETE: (<><path d="M2 7c2-3 10-3 12 0-2 3-10 3-12 0z" /><path d="M6 13l1.5 1.5L11 11" /></>),
  DELIVERY: (<><path d="M1.5 4.5h8v7h-8z" /><path d="M9.5 7h3l2 2.5v2h-5" /><circle cx="4.5" cy="12.5" r="1.2" /><circle cx="12" cy="12.5" r="1.2" /></>),
  OTHER_EXPENSE: (<><path d="M4 1.5h8v13l-2-1.2-2 1.2-2-1.2-2 1.2z" /><path d="M6 5h4M6 8h4" /></>),
  CREDIT_DRAWDOWN: (<><path d="M3 14.5h10M4 13V6M12 13V6M2.5 5.5L8 2l5.5 3.5" /><path d="M8 7v5M6.5 10.5L8 12l1.5-1.5" /></>),
  CREDIT_REPAYMENT: (<><path d="M3 14.5h10M4 13V6M12 13V6M2.5 5.5L8 2l5.5 3.5" /><path d="M8 12V7M6.5 8.5L8 7l1.5 1.5" /></>),
  SUPPLIER: (<><ellipse cx="8" cy="3.5" rx="4" ry="1.5" /><ellipse cx="8" cy="12.5" rx="4" ry="1.5" /><path d="M4 3.5v9M12 3.5v9M5.5 6.5h5M5.5 9.5h5" /></>),
  CUSTOMER: (<><path d="M2.5 6.5V14h11V6.5" /><path d="M1.5 6.5L3 2.5h10l1.5 4z" /><path d="M6.5 14v-4h3v4" /></>),
  SEAL: (<><circle cx="8" cy="8" r="6" /><circle cx="8" cy="8" r="3" /><path d="M8 2v2M8 12v2M2 8h2M12 8h2" /></>),
  NIB: (<><path d="M8 1.5l4 5-4 8-4-8z" /><path d="M8 7.5v3" /><circle cx="8" cy="7" r=".9" /></>),
  CHECK: <path d="M3 8.5l3 3 7-7" />,
  CROSS: <path d="M4 4l8 8M12 4l-8 8" />,
  CLOCK: (<><circle cx="8" cy="8" r="6" /><path d="M8 4.5V8l2.5 1.5" /></>),
  WAIT: (<><path d="M4 2h8M4 14h8" /><path d="M5 2c0 4 6 4 6 6s-6 2-6 6M11 2c0 4-6 4-6 6s6 2 6 6" /></>),
  DOT: <circle cx="8" cy="8" r="2.5" />,
}

export function Glyph({ name, size = 16, ...rest }: { name: GlyphName; size?: number } & SVGProps<SVGSVGElement>) {
  return (
    <svg width={size} height={size} viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth={1.5}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...rest}>
      {paths[name] ?? paths.DOT}
    </svg>
  )
}

/** The mark: a rail punch's window with the limit line in it. Drawn in brand/mark. */
export function Logo() {
  return (
    <span className="logo">
      <svg viewBox="0 0 350.51 97.66" role="img" aria-label="Ripple"><g transform="translate(0 -17.04) scale(2.7976)"><rect x="3.5" y="8.5" width="41" height="31" rx="15.5" fill="none" stroke="currentColor" strokeWidth="3"/><path fill="currentColor" d="M5 17h38v2.4H5zM5 28.6h38V31H5z"/><path fill="currentColor" d="M12 21.2h2.6v5.6H12zM18 21.2h2.6v5.6H18z"/><circle cx="33" cy="24" r="3" fill="#F2A93B"/></g><path fill="currentColor" transform="translate(155.41 0.00)" d="M120.8 76Q127.2 76 129.75 70.95Q132.3 65.9 132.3 55.95V44.5Q132.3 34.5 129.75 29.35Q129.15 28.13 128.33 27.2H113.17Q112.42 28.06 111.9 29.13Q110.8 31.4 110.35 34.2H109.78L110.14 27.2H94.9V87.25H67.1V79.1L66.92 65.75H67.45Q67.9 68.6 68.98 70.93Q70.05 73.25 72.12 74.63Q74.2 76 77.55 76Q83.95 76 86.5 70.95Q89.05 65.9 89.05 55.95V44.5Q89.05 34.5 86.5 29.35Q85.9 28.13 85.08 27.2H69.92Q69.17 28.06 68.65 29.13Q67.55 31.4 67.1 34.2H66.53L66.89 27.2H51.65V93.25H110.35V79.1L110.17 65.75H110.7Q111.15 68.6 112.23 70.93Q113.3 73.25 115.38 74.63Q117.45 76 120.8 76ZM180.4 76Q184.25 76 187.68 75.28Q191.1 74.55 193.55 73.3L194.45 61.15Q192.15 62 189.45 62.55Q186.75 63.1 183.8 63.1Q181.4 63.1 179.65 62.68Q177.9 62.25 176.73 61.38Q175.55 60.5 174.97 59.1Q174.44 57.81 174.4 56.05H194.35Q194.75 53.9 194.93 51.65Q195.1 49.4 195.1 47.15V44.15Q195.1 37.5 193.2 33.03Q191.3 28.55 187.43 26.28Q183.55 24 177.6 24Q168.3 24 163.85 29.45Q159.4 34.9 159.4 45.35V53.9Q159.4 64.9 164.57 70.45Q169.75 76 180.4 76ZM138.15 75.25H153.7V9.08L138.15 13.25ZM0 75.25H15.55V46.37Q16.64 44.46 18.62 43.45Q20.7 42.4 23.75 42.4Q24.3 42.4 24.9 42.43Q25.5 42.45 25.8 42.5L25.5 24.6H24.75Q19.6 24.6 17.08 27.8Q14.55 31 13.95 36.5H13.31L13.78 25.45L0 29.15ZM29.55 75.25H45.05V24.98L29.55 29.13ZM26.76 10.54 37.3 21.08 47.84 10.54 37.3 0ZM66.9 39.51Q67.13 38.78 67.5 38.23Q67.95 37.55 68.68 37.18Q69.4 36.8 70.3 36.8Q72.2 36.8 72.85 38.35Q73.5 39.9 73.5 43.15V56.55Q73.5 59.8 72.85 61.4Q72.2 63 70.3 63Q69.05 63 68.3 62.38Q67.55 61.75 67.23 60.48Q66.9 59.2 66.9 57.3ZM110.15 39.51Q110.38 38.78 110.75 38.23Q111.2 37.55 111.93 37.18Q112.65 36.8 113.55 36.8Q115.45 36.8 116.1 38.35Q116.75 39.9 116.75 43.15V56.55Q116.75 59.8 116.1 61.4Q115.45 63 113.55 63Q112.3 63 111.55 62.38Q110.8 61.75 110.48 60.48Q110.15 59.2 110.15 57.3ZM180.9 45.85H174.25V42.85Q174.25 39.4 174.93 37.83Q175.6 36.25 177.6 36.25Q178.95 36.25 179.65 36.95Q180.35 37.65 180.62 39.1Q180.9 40.55 180.9 42.85Z"/></svg>
    </span>
  )
}
