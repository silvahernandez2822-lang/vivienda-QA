import axios from 'axios'
import type { AxiosError, InternalAxiosRequestConfig } from 'axios'

import type { ProblemDetails } from '@/types/domain'

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1/'

const ACCESS_TOKEN_KEY = 'li_access_token'
const REFRESH_TOKEN_KEY = 'li_refresh_token'

export function getAccessToken() {
  return localStorage.getItem(ACCESS_TOKEN_KEY)
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH_TOKEN_KEY)
}

export function setTokens(access: string, refresh?: string) {
  localStorage.setItem(ACCESS_TOKEN_KEY, access)
  if (refresh) localStorage.setItem(REFRESH_TOKEN_KEY, refresh)
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
}

export const api = axios.create({
  baseURL: API_BASE_URL,
})

// ---- Request interceptor: inject the JWT access token ----
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = getAccessToken()
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// ---- Response interceptor: 401 -> refresh once, then retry ----
type RetriableConfig = InternalAxiosRequestConfig & { _retry?: boolean }

let refreshPromise: Promise<string> | null = null

async function refreshAccessToken(): Promise<string> {
  const refresh = getRefreshToken()
  if (!refresh) throw new Error('No refresh token available')

  const response = await axios.post<{ access: string }>(
    `${API_BASE_URL}auth/token/refresh/`,
    { refresh },
  )
  setTokens(response.data.access)
  return response.data.access
}

function redirectToLogin() {
  clearTokens()
  if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
    window.location.assign('/login')
  }
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ProblemDetails>) => {
    const originalRequest = error.config as RetriableConfig | undefined
    const isAuthEndpoint = originalRequest?.url?.includes('auth/token')

    if (error.response?.status === 401 && originalRequest && !originalRequest._retry && !isAuthEndpoint) {
      originalRequest._retry = true
      try {
        refreshPromise ??= refreshAccessToken()
        const newAccessToken = await refreshPromise
        refreshPromise = null
        originalRequest.headers = originalRequest.headers ?? {}
        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
        return api(originalRequest)
      } catch {
        refreshPromise = null
        redirectToLogin()
        return Promise.reject(error)
      }
    }

    return Promise.reject(error)
  },
)

/** Extracts a human-readable message from an RFC 9457 Problem Details error. */
export function getProblemMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const problem = error.response?.data as ProblemDetails | undefined
    if (problem?.errors) {
      const firstField = Object.keys(problem.errors)[0]
      const firstMessage = firstField ? problem.errors[firstField]?.[0] : undefined
      if (firstMessage) return `${firstField}: ${firstMessage}`
    }
    if (problem?.detail) return problem.detail
    if (problem?.title) return problem.title
    if (error.message) return error.message
  }
  if (error instanceof Error) return error.message
  return 'Ocurrió un error inesperado.'
}
