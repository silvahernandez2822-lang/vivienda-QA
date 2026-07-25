import {
  Brain,
  CalendarClock,
  CheckCircle2,
  Circle,
  ClipboardCheck,
  ClipboardList,
  Copy,
  FileCheck,
  Fingerprint,
  Gauge,
  Gavel,
  Handshake,
  Leaf,
  Megaphone,
  MessageSquare,
  Merge,
  MapPin,
  Pencil,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Trophy,
  UserCheck,
  UserPlus,
  XCircle,
  ArrowRightLeft,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

interface EventMeta {
  icon: LucideIcon
  label: string
  tone: 'default' | 'positive' | 'negative' | 'neutral'
}

const EVENT_META: Record<string, EventMeta> = {
  'lead.created': { icon: UserPlus, label: 'Lead creado', tone: 'default' },
  'lead.identity_added': { icon: Fingerprint, label: 'Identidad agregada', tone: 'neutral' },
  'lead.source_added': { icon: Megaphone, label: 'Fuente registrada', tone: 'neutral' },
  'lead.duplicate_detected': { icon: Copy, label: 'Duplicado detectado', tone: 'negative' },
  'lead.merged': { icon: Merge, label: 'Lead fusionado', tone: 'neutral' },
  'lead.status_changed': { icon: ArrowRightLeft, label: 'Cambio de estado', tone: 'default' },
  'lead.profile_started': { icon: ClipboardList, label: 'Perfilamiento iniciado', tone: 'neutral' },
  'lead.profile_field_recorded': { icon: Pencil, label: 'Dato de perfil registrado', tone: 'neutral' },
  'lead.profile_completed': { icon: ClipboardCheck, label: 'Perfil completado', tone: 'positive' },
  'lead.affiliation_verified': { icon: ShieldCheck, label: 'Afiliación verificada', tone: 'positive' },
  'lead.rule_executed': { icon: Gavel, label: 'Regla evaluada', tone: 'neutral' },
  'lead.score_calculated': { icon: Gauge, label: 'Score calculado', tone: 'default' },
  'lead.recommendations_generated': { icon: Sparkles, label: 'Recomendaciones generadas', tone: 'default' },
  'lead.decision_made': { icon: Brain, label: 'Decisión tomada', tone: 'default' },
  'lead.nurture_enrolled': { icon: Leaf, label: 'Inscrito en nutrición', tone: 'neutral' },
  'lead.nurture_step_completed': { icon: CheckCircle2, label: 'Paso de nutrición completado', tone: 'positive' },
  'lead.assigned': { icon: UserCheck, label: 'Asignado a asesor', tone: 'positive' },
  'lead.appointment_scheduled': { icon: CalendarClock, label: 'Cita agendada', tone: 'positive' },
  'lead.visit_completed': { icon: MapPin, label: 'Visita completada', tone: 'positive' },
  'lead.negotiation_started': { icon: Handshake, label: 'Negociación iniciada', tone: 'default' },
  'lead.won': { icon: Trophy, label: 'Lead ganado', tone: 'positive' },
  'lead.lost': { icon: XCircle, label: 'Lead perdido', tone: 'negative' },
  'lead.synced_to_crm': { icon: RefreshCw, label: 'Sincronizado con CRM', tone: 'neutral' },
  'lead.consent_recorded': { icon: FileCheck, label: 'Consentimiento registrado', tone: 'neutral' },
  'lead.interaction_recorded': { icon: MessageSquare, label: 'Interacción registrada', tone: 'neutral' },
}

const DEFAULT_META: EventMeta = { icon: Circle, label: 'Evento', tone: 'neutral' }

export function getEventMeta(eventType: string): EventMeta {
  return EVENT_META[eventType] ?? DEFAULT_META
}
