import { beforeEach, describe, expect, it, vi } from 'vitest'

const user = { id: 1, username: 'max', email: 'max@schule.de', role: 'user' as const }

function respond(status: number, body: unknown) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}

// The store keeps module-level state, so it is re-imported for every test.
async function freshAuth() {
  vi.resetModules()
  const { useAuth } = await import('@/stores/auth')
  const { getToken } = await import('@/api/token')
  return { auth: useAuth(), getToken }
}

beforeEach(() => {
  sessionStorage.clear()
  vi.unstubAllGlobals()
})

describe('useAuth', () => {
  it('logs in: stores the token, then loads the user via /auth/me', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(respond(200, { access_token: 'tok', token_type: 'bearer' }))
      .mockResolvedValueOnce(respond(200, user))
    vi.stubGlobal('fetch', fetchMock)

    const { auth, getToken } = await freshAuth()
    await auth.login('max@schule.de', 'SicheresPasswort1')

    expect(getToken()).toBe('tok')
    expect(auth.user.value).toEqual(user)
    expect(fetchMock.mock.calls[1][0]).toBe('/auth/me')
  })

  it('removes an invalid token on startup', async () => {
    sessionStorage.setItem('leihbox_token', 'abgelaufen')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(respond(401, { detail: 'x' })))
    const { auth, getToken } = await freshAuth()
    await auth.init()
    expect(auth.isLoggedIn.value).toBe(false)
    expect(getToken()).toBeNull()
  })

  it('logs out and removes the token', async () => {
    sessionStorage.setItem('leihbox_token', 'tok')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(respond(200, user)))
    const { auth, getToken } = await freshAuth()
    await auth.init()
    auth.logout()
    expect(auth.isLoggedIn.value).toBe(false)
    expect(getToken()).toBeNull()
  })
})
