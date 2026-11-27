import { ApiError } from './types'
import { getToken, notifyUnauthorized } from './token'
import type { Device, DeviceInput, Loan, LoanRequest, LoanStatus, RegisterInput, User } from '@/types'

/** sends Token, gets Errors, parse JSON. */
export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  const token = getToken()
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body) headers.set('Content-Type', 'application/json')
  headers.set('Accept', 'application/json')

  let res: Response
  try {
    res = await fetch(path, { ...options, headers })
  } catch {
    throw new ApiError(0, 'Server nicht erreichbar. Bitte später erneut versuchen.')
  }

  if (res.status === 401 && token) notifyUnauthorized()
  if (!res.ok) throw new ApiError(res.status, await readError(res))
  if (res.status === 204) return undefined as T
  return (await res.json()) as T
}

/** FastAPI sends Error as --> {"detail": "..."} or at 422 as list from validationerrors. */
export async function readError(res: Response): Promise<string> {
  try {
    const body = await res.json()
    if (typeof body?.detail === 'string') return body.detail
    if (Array.isArray(body?.detail)) {
      return body.detail
        .map((d: { msg?: string }) => (d.msg ?? 'Ungültige Eingabe').replace(/^Value error, /, ''))
        .join(', ')
    }
  } catch {
    /* no JSON */
  }
  if (res.status === 403) return 'Dafür fehlen dir die Rechte.'
  if (res.status === 404) return 'Nicht gefunden.'
  if (res.status === 429) return 'Zu viele Versuche. Bitte eine Minute warten.'
  return 'Es ist ein Fehler aufgetreten.'
}

const json = (body: unknown) => JSON.stringify(body)

export const api = {
  register: (input: RegisterInput) =>
    request<User>('/auth/register', { method: 'POST', body: json(input) }),
  login: (email: string, password: string) =>
    request<{ access_token: string }>('/auth/login', { method: 'POST', body: json({ email, password }) }),
  me: () => request<User>('/auth/me'),

  listDevices: () => request<Device[]>('/devices/'),
  getDevice: (id: number) => request<Device>(`/devices/${id}`),
  createDevice: (input: DeviceInput) => request<Device>('/devices/', { method: 'POST', body: json(input) }),
  updateDevice: (id: number, input: DeviceInput) =>
    request<Device>(`/devices/${id}`, { method: 'PUT', body: json(input) }),
  deleteDevice: (id: number) => request<unknown>(`/devices/${id}`, { method: 'DELETE' }),

  requestLoan: (input: LoanRequest) => request<Loan>('/loans/', { method: 'POST', body: json(input) }),
  myLoans: () => request<Loan[]>('/loans/my'),
  allLoans: () => request<Loan[]>('/loans/'),
  setLoanStatus: (id: number, status: LoanStatus) =>
    request<Loan>(`/loans/${id}/status`, { method: 'PATCH', body: json({ status }) }),
}

export { ApiError }
