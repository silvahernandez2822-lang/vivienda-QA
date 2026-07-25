// Domain types shared across features. Mirrors `cursor_frontend_instructions.md`
// section 4, extended with the fields the real Django endpoints actually
// return (validated against `apps.leads`, `apps.scoring`, `apps.recommendations`,
// `apps.decisions` and `apps.analytics` on the backend).

export type LeadStatus =
  | 'new'
  | 'captured'
  | 'identified'
  | 'profiling'
  | 'profiled'
  | 'qualified'
  | 'nurturing'
  | 'sales_ready'
  | 'assigned'
  | 'appointment_scheduled'
  | 'visited'
  | 'negotiation'
  | 'won'
  | 'lost'
  | 'disqualified'
  | 'dormant'

export type LeadTemperature = 'cold' | 'warm' | 'hot'

export interface Lead {
  id: string
  status: LeadStatus
  temperature: LeadTemperature | null
  first_name: string
  last_name: string
  full_name?: string
  preferred_name?: string
  primary_email: string
  primary_phone: string
  current_score: number | string | null
  current_score_grade: string
  current_decision: string
  created_at: string
}

export interface ScoreFactor {
  code: string
  label: string
  contribution: number
  direction: 'positive' | 'negative'
  explanation: string
}

export interface LeadScore {
  value: number | string | null
  grade: string | null
  factors: ScoreFactor[]
}

export interface ProjectRecommendation {
  project_id: string
  name: string
  compatibility_score: number | string
  eligible?: boolean
  reasons: string[]
  blockers: string[]
  estimated_financing?: {
    estimated_down_payment?: number
    estimated_balance?: number
  }
}

export interface LeadEvent {
  id: string
  event_type: string
  occurred_at: string
  actor_type?: string
  payload: Record<string, unknown>
}

export interface LeadProfile {
  affiliation_status?: string
  income_range?: string
  purchase_horizon?: string
  credit_status?: string
  city?: string
  max_budget?: string | number
  has_down_payment?: boolean | null
  completeness_percentage?: string | number
  [key: string]: unknown
}

export interface Appointment {
  id: string
  appointment_type: string
  status: string
  start_at: string
  end_at: string
  location: string
}

// Endpoint agregado: GET /api/v1/advisor/leads/{lead_id}/workspace/
export interface AdvisorWorkspaceResponse {
  lead: Lead
  profile: LeadProfile | null
  score: LeadScore | null
  recommendations: ProjectRecommendation[]
  next_best_action: string | null
  timeline: LeadEvent[]
  appointments: Appointment[]
  next_actions: {
    decision_type: string | null
    next_action: string | null
    explanation: string | null
  }
}

// Endpoint agregado: GET /api/v1/advisor/inbox/
export interface AdvisorInboxItem {
  assignment_id: string
  lead_id: string
  id: string
  name: string
  first_name: string
  last_name: string
  primary_email: string
  primary_phone: string
  status: LeadStatus
  temperature: LeadTemperature | null
  score: number | null
  grade: string
  current_decision: string
  sla_overdue: boolean
  sla_due_at: string | null
  next_appointment_at: string | null
  created_at: string
}

// RFC 9457 Problem Details error shape used by the backend's exception handler.
export interface ProblemDetails {
  type?: string
  title?: string
  status: number
  detail?: string
  instance?: string
  correlation_id?: string
  errors?: Record<string, string[]>
}
