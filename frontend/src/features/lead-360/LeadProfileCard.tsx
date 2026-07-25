import { Mail, Phone, Calendar } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { LeadStatusBadge } from '@/components/domain/LeadStatusBadge'
import { TemperatureBadge } from '@/components/domain/TemperatureBadge'
import {
  labelAffiliation,
  labelCreditStatus,
  labelIncomeRange,
  labelPurchaseHorizon,
} from '@/features/lead-360/profileLabels'
import type { Lead, LeadProfile } from '@/types/domain'

function ProfileField({ label, value }: { label: string; value?: string | number | boolean | null }) {
  if (value === null || value === undefined || value === '') return null
  const display = typeof value === 'boolean' ? (value ? 'Sí' : 'No') : value
  return (
    <div className="flex items-center justify-between gap-2 py-1.5 text-sm">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{display}</span>
    </div>
  )
}

export function LeadProfileCard({ lead, profile }: { lead: Lead; profile: LeadProfile | null }) {
  const displayName = lead.full_name || `${lead.first_name} ${lead.last_name}`.trim() || lead.preferred_name || 'Lead sin nombre'

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">{displayName}</CardTitle>
        <div className="flex flex-wrap gap-1.5 pt-1">
          <LeadStatusBadge status={lead.status} />
          <TemperatureBadge temperature={lead.temperature} />
        </div>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        <div className="flex flex-col gap-1.5 border-b pb-3 text-sm">
          {lead.primary_email && (
            <div className="flex items-center gap-2 text-muted-foreground">
              <Mail className="h-3.5 w-3.5" /> {lead.primary_email}
            </div>
          )}
          {lead.primary_phone && (
            <div className="flex items-center gap-2 text-muted-foreground">
              <Phone className="h-3.5 w-3.5" /> {lead.primary_phone}
            </div>
          )}
          <div className="flex items-center gap-2 text-muted-foreground">
            <Calendar className="h-3.5 w-3.5" /> Creado el {new Date(lead.created_at).toLocaleDateString('es-CO')}
          </div>
        </div>

        {profile ? (
          <div className="divide-y">
            <ProfileField label="Afiliación" value={labelAffiliation(profile.affiliation_status)} />
            <ProfileField label="Rango de ingresos" value={labelIncomeRange(profile.income_range)} />
            <ProfileField label="Horizonte de compra" value={labelPurchaseHorizon(profile.purchase_horizon)} />
            <ProfileField label="Estado crediticio" value={labelCreditStatus(profile.credit_status)} />
            <ProfileField label="Ciudad" value={profile.city} />
            <ProfileField
              label="Presupuesto máximo"
              value={
                profile.max_budget
                  ? new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(
                      Number(profile.max_budget),
                    )
                  : undefined
              }
            />
            <ProfileField label="Cuota inicial / ahorro" value={profile.has_down_payment} />
          </div>
        ) : (
          <p className="py-2 text-sm text-muted-foreground">Este lead aún no tiene perfil registrado.</p>
        )}

        {profile?.completeness_percentage !== undefined && (
          <div className="mt-2 flex items-center justify-between rounded-md bg-muted px-3 py-2 text-sm">
            <span className="text-muted-foreground">Completitud del perfil</span>
            <Badge variant="secondary">{profile.completeness_percentage}%</Badge>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
