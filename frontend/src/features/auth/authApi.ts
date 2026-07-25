import { api } from '@/api/axios'

export interface LoginPayload {
  username: string
  password: string
}

export interface TokenPairResponse {
  access: string
  refresh: string
}

export async function login(payload: LoginPayload): Promise<TokenPairResponse> {
  const { data } = await api.post<TokenPairResponse>('auth/token/', payload)
  return data
}
