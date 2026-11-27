import { computed, reactive } from 'vue'
import { api } from '@/api/http'
import { getToken, setToken } from '@/api/token'
import type { RegisterInput, User } from '@/types'

const state = reactive({
  user: null as User | null,
  ready: false, // true once startup has checked whether a valid token is stored
})

async function login(email: string, password: string) {
  const res = await api.login(email, password)
  setToken(res.access_token)
  try {
    state.user = await api.me()
  } catch (e) {
    setToken(null)
    throw e
  }
}

export function useAuth() {
  return {
    user: computed(() => state.user),
    isLoggedIn: computed(() => state.user !== null),
    isAdmin: computed(() => state.user?.role === 'admin'),

    async init() {
      if (state.ready) return
      if (getToken()) {
        try {
          state.user = await api.me()
        } catch {
          setToken(null)
        }
      }
      state.ready = true
    },
    login,
    async register(input: RegisterInput) {
      await api.register(input)
      await login(input.email, input.password)
    },
    logout() {
      setToken(null)
      state.user = null
    },
  }
}
