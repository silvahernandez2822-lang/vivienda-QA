import { startChat, sendChatMessage } from '@/api/chat'
import type { ChatSessionState, LocalChatMessage } from '@/types/domain'
import { readJSON, writeJSON } from '@/utils/storage'

const STORAGE_KEY = 'vivienda_chat_session_v1'

export const EMPTY_SESSION: ChatSessionState = {
  conversationId: null,
  leadId: null,
  projectSlug: null,
  messages: [],
  profileCompleteness: 0,
  reachedAdvisorStage: false,
}

/** One browser session -> one Lead/Conversation, reused across the whole
 * site regardless of which project the visitor is currently looking at
 * (matches the backend's documented assumption: "idempotent per browser
 * session is left to the frontend — it stores conversation_id and reuses
 * it", `apps.storefront.api.views.ChatStartView`). */
export function loadSession(): ChatSessionState {
  return readJSON<ChatSessionState>(STORAGE_KEY) ?? EMPTY_SESSION
}

export function saveSession(session: ChatSessionState): void {
  writeJSON(STORAGE_KEY, session)
}

function toLocalMessage(
  message: { id: string; content: string; sent_at: string },
  role: LocalChatMessage['role'],
  status: LocalChatMessage['status'] = 'delivered',
): LocalChatMessage {
  return { id: message.id, role, content: message.content, sentAt: message.sent_at, status }
}

/** Starts a brand-new conversation on the backend (creates the minimal
 * Lead + Conversation) and returns the resulting session, including the
 * AI's opening greeting. */
export async function startNewConversation(projectSlug?: string | null): Promise<ChatSessionState> {
  const response = await startChat({
    project_slug: projectSlug || null,
    referrer: typeof document !== 'undefined' ? document.referrer : '',
    landing_page: typeof window !== 'undefined' ? window.location.pathname : '',
  })

  return {
    conversationId: response.conversation_id,
    leadId: response.lead_id,
    projectSlug: projectSlug ?? null,
    messages: [toLocalMessage(response.message, 'bot')],
    profileCompleteness: 0,
    reachedAdvisorStage: false,
  }
}

export interface PostMessageResult {
  botMessage: LocalChatMessage
  profileCompleteness: number
  reachedAdvisorStage: boolean
}

export async function postMessage(conversationId: string, text: string): Promise<PostMessageResult> {
  const response = await sendChatMessage(conversationId, text)
  return {
    botMessage: toLocalMessage(response.message, 'bot'),
    profileCompleteness: response.profile_completeness,
    reachedAdvisorStage: response.reached_advisor_stage,
  }
}

export function clearSession(): void {
  saveSession(EMPTY_SESSION)
}
