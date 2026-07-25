import axios from 'axios'

import type { ProblemDetails } from '@/types/domain'

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1/'

/** Every request from the public site is unauthenticated (`AllowAny` on the
 * backend) — there is no token to attach here, unlike the advisor CRM. */
export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30_000,
})

/** Extracts a human-readable, customer-safe message from an RFC 9457
 * Problem Details error, or a generic Spanish fallback. Never surfaces raw
 * stack traces / internal error codes to the public. */
export function getProblemMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    if (error.code === 'ECONNABORTED') return 'La conexión tardó demasiado. Intenta de nuevo.'
    if (!error.response) return 'No pudimos conectarnos. Revisa tu conexión a internet.'

    const problem = error.response.data as ProblemDetails | undefined
    if (problem?.errors) {
      const firstField = Object.keys(problem.errors)[0]
      const firstMessage = firstField ? problem.errors[firstField]?.[0] : undefined
      if (firstMessage) return firstMessage
    }
    if (problem?.detail) return problem.detail
    if (problem?.title) return problem.title
    if (error.response.status >= 500) return 'Tuvimos un problema en nuestro servidor. Intenta de nuevo en un momento.'
  }
  if (error instanceof Error) return error.message
  return 'Ocurrió un error inesperado. Intenta de nuevo.'
}

export function isNetworkError(error: unknown): boolean {
  return axios.isAxiosError(error) && !error.response
}
