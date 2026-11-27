const dateFmt = new Intl.DateTimeFormat('de-DE', { day: '2-digit', month: '2-digit', year: 'numeric' })

/** Local date as "2026-11-27" (not toISOString, which is UTC and can be off by one day). */
export function toIso(d: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export const todayIso = () => toIso(new Date())

export function addDays(iso: string, n: number): string {
  const d = new Date(`${iso}T00:00:00`)
  d.setDate(d.getDate() + n)
  return toIso(d)
}

/** "2026-11-10" → "10.11.2026" */
export function formatDate(iso: string): string {
  const d = new Date(`${iso}T00:00:00`)
  return Number.isNaN(d.getTime()) ? iso : dateFmt.format(d)
}

/** Days until the date (negative = overdue) */
export function daysUntil(iso: string, from = todayIso()): number {
  return Math.round((Date.parse(`${iso}T00:00:00`) - Date.parse(`${from}T00:00:00`)) / 864e5)
}
