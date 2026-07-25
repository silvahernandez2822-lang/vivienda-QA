import { Badge } from '@/components/ui/badge'
import type { LeadStatus } from '@/types/domain'

const STATUS_LABELS: Record<LeadStatus, string> = {
  new: 'Nuevo',
  captured: 'Capturado',
  identified: 'Identificado',
  profiling: 'Perfilando',
  profiled: 'Perfilado',
  qualified: 'Calificado',
  nurturing: 'En nutrición',
  sales_ready: 'Listo para ventas',
  assigned: 'Asignado',
  appointment_scheduled: 'Cita agendada',
  visited: 'Visitó',
  negotiation: 'Negociación',
  won: 'Ganado',
  lost: 'Perdido',
  disqualified: 'Descalificado',
  dormant: 'Inactivo',
}

const STATUS_VARIANTS: Partial<Record<LeadStatus, 'default' | 'secondary' | 'destructive' | 'success' | 'warning' | 'outline'>> = {
  won: 'success',
  lost: 'destructive',
  disqualified: 'destructive',
  dormant: 'outline',
  qualified: 'default',
  sales_ready: 'default',
  negotiation: 'warning',
}

export function LeadStatusBadge({ status }: { status: LeadStatus }) {
  return <Badge variant={STATUS_VARIANTS[status] ?? 'secondary'}>{STATUS_LABELS[status] ?? status}</Badge>
}
