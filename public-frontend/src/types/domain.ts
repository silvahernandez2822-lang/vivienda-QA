// Domain types for the public storefront. Mirrors what
// `apps.storefront` on the Django backend actually returns — the frontend
// never invents fields the API doesn't provide, and never hardcodes project
// data (see `src/api/projects.ts`).

export type ProjectStatus = 'active' | 'paused' | 'sold_out' | 'coming_soon' | 'archived'

/** GET /public/projects/ — list item. */
export interface PublicProjectListItem {
  id: string
  slug: string
  name: string
  status: ProjectStatus
  city: string
  department: string
  locality_or_municipality: string
  min_price: string | number | null
  max_price: string | number | null
  available_units: number | null
  cover_image: string
  has_brochure: boolean
  has_virtual_tour: boolean
}

/** GET /public/projects/:slug/ — full detail. */
export interface PublicProjectDetail extends Omit<PublicProjectListItem, 'has_brochure' | 'has_virtual_tour'> {
  latitude: string | number | null
  longitude: string | number | null
  brochure_url: string | null
  virtual_tour_url: string | null
  virtual_tour_urls: string[]
  description: string | null
  amenities: string[] | Record<string, unknown> | null
  gallery: string[]
}

export type ChatSenderType = 'bot' | 'lead' | 'advisor'
export type ChatDirection = 'inbound' | 'outbound'

export interface ChatMessageDTO {
  id: string
  direction: ChatDirection
  sender_type: ChatSenderType
  content: string
  sent_at: string
}

/** POST /public/chat/start/ response. */
export interface ChatStartResponse {
  lead_id: string
  conversation_id: string
  message: ChatMessageDTO
}

/** POST /public/chat/message/ response. */
export interface ChatMessageResponse {
  message: ChatMessageDTO
  profile_completeness: number
  reached_advisor_stage: boolean
}

/** Local (client-side) chat message model — extends the wire DTO with UI-only
 * bookkeeping (optimistic send state, read receipts, "system" bubbles that
 * never touch the backend). */
export type LocalMessageStatus = 'sending' | 'sent' | 'delivered' | 'read' | 'error'
export type LocalMessageRole = 'user' | 'bot' | 'system'

export interface LocalChatMessage {
  id: string
  role: LocalMessageRole
  content: string
  sentAt: string
  status: LocalMessageStatus
}

export interface ChatSessionState {
  conversationId: string | null
  leadId: string | null
  projectSlug: string | null
  messages: LocalChatMessage[]
  profileCompleteness: number
  reachedAdvisorStage: boolean
}

/** RFC 9457 Problem Details error shape used by the backend's exception handler. */
export interface ProblemDetails {
  type?: string
  title?: string
  status: number
  detail?: string
  instance?: string
  correlation_id?: string
  errors?: Record<string, string[]>
}
