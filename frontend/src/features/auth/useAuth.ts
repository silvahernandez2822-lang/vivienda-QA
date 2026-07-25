import { create } from 'zustand'

import { clearTokens, getAccessToken, setTokens } from '@/api/axios'
import { login } from '@/features/auth/authApi'

interface DecodedAccessToken {
  user_id?: string
  username?: string
  exp?: number
}

function decodeJwt(token: string): DecodedAccessToken | null {
  try {
    const payload = token.split('.')[1]
    if (!payload) return null
    const normalized = payload.replace(/-/g, '+').replace(/_/g, '/')
    const json = decodeURIComponent(
      atob(normalized)
        .split('')
        .map((c) => '%' + c.charCodeAt(0).toString(16).padStart(2, '0'))
        .join(''),
    )
    return JSON.parse(json) as DecodedAccessToken
  } catch {
    return null
  }
}

interface AuthState {
  isAuthenticated: boolean
  username: string | null
  isLoading: boolean
  error: string | null
  loginWithCredentials: (username: string, password: string) => Promise<void>
  logout: () => void
}

/**
 * Reads the persisted JWT synchronously so the store's *initial* state is
 * already correct on the very first render. Doing this inside a `useEffect`
 * instead would default `isAuthenticated` to `false` for one render pass,
 * which is enough for `<ProtectedRoute>` to redirect to `/login` on every
 * hard page reload before the effect gets a chance to run.
 */
function readPersistedSession(): { isAuthenticated: boolean; username: string | null } {
  const token = getAccessToken()
  if (!token) return { isAuthenticated: false, username: null }

  const decoded = decodeJwt(token)
  const isExpired = decoded?.exp ? decoded.exp * 1000 < Date.now() : false
  if (isExpired) {
    clearTokens()
    return { isAuthenticated: false, username: null }
  }
  return { isAuthenticated: true, username: decoded?.username ?? null }
}

export const useAuthStore = create<AuthState>((set) => ({
  ...readPersistedSession(),
  isLoading: false,
  error: null,

  loginWithCredentials: async (username, password) => {
    set({ isLoading: true, error: null })
    try {
      const { access, refresh } = await login({ username, password })
      setTokens(access, refresh)
      const decoded = decodeJwt(access)
      set({
        isAuthenticated: true,
        username: decoded?.username ?? username,
        isLoading: false,
        error: null,
      })
    } catch (err) {
      set({ isLoading: false, error: 'Usuario o contraseña incorrectos.' })
      throw err
    }
  },

  logout: () => {
    clearTokens()
    set({ isAuthenticated: false, username: null })
  },
}))
