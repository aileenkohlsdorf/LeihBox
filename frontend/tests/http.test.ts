import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ApiError, api, request } from '@/api/http'
import { getToken, setToken, setUnauthorizedHandler } from '@/api/token'

function respond(status: number, body?: unknown) {
  return new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

let fetchMock: ReturnType<typeof vi.fn>

beforeEach(() => {
  fetchMock = vi.fn()
  vi.stubGlobal('fetch', fetchMock)
  sessionStorage.clear()
})
afterEach(() => vi.unstubAllGlobals())

describe('request()', () => {
  it('sends the token as bearer header', async () => {
    setToken('abc.def.ghi')
    fetchMock.mockResolvedValue(respond(200, []))
    await request('/devices/')
    const headers = fetchMock.mock.calls[0][1].headers as Headers
    expect(headers.get('Authorization')).toBe('Bearer abc.def.ghi')
  })

  it('sends no Authorization header without a token', async () => {
    fetchMock.mockResolvedValue(respond(200, []))
    await request('/devices/')
    const headers = fetchMock.mock.calls[0][1].headers as Headers
    expect(headers.has('Authorization')).toBe(false)
  })

  it('sets Content-Type only when a body is sent', async () => {
    fetchMock.mockResolvedValue(respond(201, {}))
    await api.requestLoan({ device_id: 1, start_date: '2027-01-01', end_date: '2027-01-02' })
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('/loans/')
    expect(init.method).toBe('POST')
    expect((init.headers as Headers).get('Content-Type')).toBe('application/json')
    expect(JSON.parse(init.body)).toEqual({ device_id: 1, start_date: '2027-01-01', end_date: '2027-01-02' })
  })

  it('uses the backend error message (detail as text)', async () => {
    fetchMock.mockResolvedValue(respond(400, { detail: 'Diese Inventarnummer existiert bereits.' }))
    await expect(request('/devices/')).rejects.toMatchObject({
      status: 400,
      message: 'Diese Inventarnummer existiert bereits.',
    })
  })

  it('joins 422 validation errors into a readable message', async () => {
    fetchMock.mockResolvedValue(
      respond(422, {
        detail: [
          { msg: 'Value error, Das Enddatum darf nicht vor dem Startdatum liegen.' },
          { msg: 'String should have at least 10 characters' },
        ],
      }),
    )
    await expect(request('/loans/')).rejects.toThrow(
      'Das Enddatum darf nicht vor dem Startdatum liegen., String should have at least 10 characters',
    )
  })

  it('returns its own message for 429 without JSON', async () => {
    fetchMock.mockResolvedValue(new Response('Rate limit exceeded', { status: 429 }))
    await expect(request('/auth/login')).rejects.toThrow('Zu viele Versuche')
  })

  it('reports network errors with status 0', async () => {
    fetchMock.mockRejectedValue(new TypeError('Failed to fetch'))
    const error = (await request('/devices/').catch((e: unknown) => e)) as ApiError
    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(0)
  })

  it('calls the logout handler on 401 with a token', async () => {
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    setToken('abgelaufen')
    fetchMock.mockResolvedValue(respond(401, { detail: 'Nicht angemeldet oder ungültiger Token.' }))
    await expect(request('/auth/me')).rejects.toThrow()
    expect(handler).toHaveBeenCalledOnce()
  })

  it('does not call the logout handler on a failed login (401 without token)', async () => {
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    fetchMock.mockResolvedValue(respond(401, { detail: 'E-Mail-Adresse oder Passwort ist falsch.' }))
    await expect(api.login('a@b.de', 'falsch')).rejects.toThrow('E-Mail-Adresse oder Passwort ist falsch.')
    expect(handler).not.toHaveBeenCalled()
  })
})

describe('API paths match the backend', () => {
  it.each([
    [() => api.listDevices(), 'GET', '/devices/'],
    [() => api.getDevice(5), 'GET', '/devices/5'],
    [() => api.deleteDevice(5), 'DELETE', '/devices/5'],
    [() => api.myLoans(), 'GET', '/loans/my'],
    [() => api.allLoans(), 'GET', '/loans/'],
    [() => api.setLoanStatus(3, 'approved'), 'PATCH', '/loans/3/status'],
    [() => api.me(), 'GET', '/auth/me'],
  ])('%#', async (call, method, path) => {
    fetchMock.mockResolvedValue(respond(200, {}))
    await call()
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe(path)
    expect(init.method ?? 'GET').toBe(method)
  })
})

describe('token storage', () => {
  it('stores and removes the token in sessionStorage', () => {
    setToken('xyz')
    expect(getToken()).toBe('xyz')
    setToken(null)
    expect(getToken()).toBeNull()
  })
})
