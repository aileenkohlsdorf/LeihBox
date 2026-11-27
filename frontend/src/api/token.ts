// The JWT is kept in sessionStorage: it is cleared when the tab closes
// and never put into the URL. The backend decides when it expires.
const KEY = 'leihbox_token'

export function getToken(): string | null {
  try {
    return sessionStorage.getItem(KEY)
  } catch {
    return null
  }
}

export function setToken(token: string | null): void {
  try {
    if (token) sessionStorage.setItem(KEY, token)
    else sessionStorage.removeItem(KEY)
  } catch {
    /* storage blocked – login then only lasts until the page is reloaded */
  }
}

/** Called when the backend answers 401 (token expired or invalid). */
let onUnauthorized: () => void = () => {}
export const setUnauthorizedHandler = (fn: () => void) => (onUnauthorized = fn)
export const notifyUnauthorized = () => onUnauthorized()
