import { useNavigate } from 'react-router-dom'
import { AlertTriangle, ArrowRight, Loader2, RefreshCcw } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { LeadStatusBadge } from '@/components/domain/LeadStatusBadge'
import { ScoreGradeBadge } from '@/components/domain/ScoreGradeBadge'
import { TemperatureBadge } from '@/components/domain/TemperatureBadge'
import { getProblemMessage } from '@/api/axios'
import { useAdvisorInbox } from '@/features/workspace/workspaceApi'
import type { AdvisorInboxItem } from '@/types/domain'

function InboxRow({ item }: { item: AdvisorInboxItem }) {
  const navigate = useNavigate()

  return (
    <Card
      className="cursor-pointer transition-colors hover:border-primary/50"
      onClick={() => navigate(`/leads/${item.lead_id}/workspace`)}
    >
      <CardContent className="flex flex-wrap items-center justify-between gap-3 p-4">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2">
            <p className="truncate font-medium">{item.name || 'Lead sin nombre'}</p>
            {item.sla_overdue && (
              <span className="flex items-center gap-1 text-xs font-medium text-destructive">
                <AlertTriangle className="h-3.5 w-3.5" /> SLA vencido
              </span>
            )}
          </div>
          <p className="truncate text-sm text-muted-foreground">
            {item.primary_email || item.primary_phone || 'Sin contacto registrado'}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <LeadStatusBadge status={item.status} />
          <TemperatureBadge temperature={item.temperature} />
          <ScoreGradeBadge grade={item.grade} />
        </div>

        <Button size="sm" variant="outline">
          Abrir workspace <ArrowRight className="h-4 w-4" />
        </Button>
      </CardContent>
    </Card>
  )
}

export default function InboxPage() {
  const { data, isLoading, isError, error, refetch, isFetching } = useAdvisorInbox()

  return (
    <div className="mx-auto max-w-4xl px-4 py-6">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold">Bandeja del asesor</h1>
          <p className="text-sm text-muted-foreground">Leads asignados que requieren tu atención.</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => refetch()} disabled={isFetching}>
          <RefreshCcw className={isFetching ? 'h-4 w-4 animate-spin' : 'h-4 w-4'} />
          Actualizar
        </Button>
      </div>

      {isLoading && (
        <div className="flex items-center justify-center py-16 text-muted-foreground">
          <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Cargando bandeja...
        </div>
      )}

      {isError && (
        <Card className="border-destructive/40">
          <CardContent className="p-4 text-sm text-destructive">{getProblemMessage(error)}</CardContent>
        </Card>
      )}

      {!isLoading && !isError && data && data.length === 0 && (
        <Card>
          <CardContent className="p-8 text-center text-sm text-muted-foreground">
            No tienes leads asignados por el momento. Cuando el motor de decisiones envíe un lead a un asesor,
            aparecerá aquí.
          </CardContent>
        </Card>
      )}

      <div className="flex flex-col gap-3">
        {data?.map((item) => <InboxRow key={item.assignment_id} item={item} />)}
      </div>
    </div>
  )
}
