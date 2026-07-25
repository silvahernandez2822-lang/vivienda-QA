import { api } from '@/api/client'
import type { ChatMessageResponse, ChatStartResponse } from '@/types/domain'

export interface StartChatPayload {
  project_slug?: string | null
  utm_source?: string
  utm_medium?: string
  utm_campaign?: string
  landing_page?: string
  referrer?: string
}

/** First interaction of the acquisition journey — creates the Lead
 * immediately on the backend and opens the conversation. Never call this
 * more than once per browser session for the same conversation; the
 * session is persisted client-side (see `src/services/chatSession.ts`). */
export async function startChat(payload: StartChatPayload): Promise<ChatStartResponse> {
  const { data } = await api.post<ChatStartResponse>('public/chat/start/', payload)
  return data
}

/** Every customer message. The backend runs the AI advisor turn, the hidden
 * structured extraction, and syncs the real Lead/Profile — the response
 * only ever contains the reply text + customer-safe status. */
export async function sendChatMessage(conversationId: string, message: string): Promise<ChatMessageResponse> {
  const { data } = await api.post<ChatMessageResponse>('public/chat/message/', {
    conversation_id: conversationId,
    message,
  })
  return data
}
