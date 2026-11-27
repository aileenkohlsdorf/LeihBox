// Data types as returned by the FastAPI backend (see backend/app/schemas).

export type Role = 'user' | 'admin'

export interface User {
  id: number
  username: string
  email: string
  role: Role
}

export type Category =
  | 'laptop'
  | 'tablet'
  | 'praesentation'
  | 'kamera'
  | 'audio'
  | 'maker'
  | 'zubehoer'

export type DeviceIconName =
  | 'laptop'
  | 'chromebook'
  | 'tablet'
  | 'beamer'
  | 'dokukamera'
  | 'presenter'
  | 'kamera'
  | 'mikrofon'
  | 'headset'
  | 'raspberrypi'
  | 'arduino'
  | 'adapter'
  | 'kabeltester'

/** status = set by the admin, availability = computed by the backend (on loan today?) */
export interface Device {
  id: number
  name: string
  description: string | null
  inventory_number: string
  icon: DeviceIconName
  status: 'available' | 'unavailable'
  availability: 'available' | 'loaned' | 'unavailable'
}

export interface DeviceInput {
  name: string
  description: string | null
  inventory_number: string
  icon: DeviceIconName
  status: Device['status']
}

export type LoanStatus = 'pending' | 'approved' | 'rejected' | 'returned'

export interface Loan {
  id: number
  user_id: number
  username: string
  device_id: number
  start_date: string // "2026-12-01"
  end_date: string
  status: LoanStatus
}

export interface LoanRequest {
  device_id: number
  start_date: string
  end_date: string
}

export interface RegisterInput {
  username: string
  email: string
  password: string
}

/** Categories for filters and navigation. A device's category is derived from its icon. */
export const CATEGORIES: { value: Category; label: string; icons: DeviceIconName[] }[] = [
  { value: 'laptop', label: 'Laptops', icons: ['laptop', 'chromebook'] },
  { value: 'tablet', label: 'Tablets', icons: ['tablet'] },
  { value: 'praesentation', label: 'Präsentation', icons: ['beamer', 'dokukamera', 'presenter'] },
  { value: 'kamera', label: 'Foto & Video', icons: ['kamera'] },
  { value: 'audio', label: 'Audio', icons: ['headset', 'mikrofon'] },
  { value: 'maker', label: 'Maker & Elektronik', icons: ['raspberrypi', 'arduino'] },
  { value: 'zubehoer', label: 'Zubehör', icons: ['adapter', 'kabeltester'] },
]

export const ICONS: DeviceIconName[] = CATEGORIES.flatMap((c) => c.icons)
export const iconUrl = (icon: DeviceIconName) => `/img/devices/${ICONS.includes(icon) ? icon : 'laptop'}.svg`
export const categoryOf = (icon: DeviceIconName): Category =>
  CATEGORIES.find((c) => c.icons.includes(icon))?.value ?? 'zubehoer'
export const categoryLabel = (c: Category) => CATEGORIES.find((x) => x.value === c)?.label ?? c

export const LOAN_STATUS_LABEL: Record<LoanStatus, string> = {
  pending: 'Angefragt',
  approved: 'Genehmigt',
  rejected: 'Abgelehnt',
  returned: 'Zurückgegeben',
}

export const AVAILABILITY_LABEL: Record<Device['availability'], string> = {
  available: 'Verfügbar',
  loaned: 'Ausgeliehen',
  unavailable: 'Gesperrt',
}
