import { Compass } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import type { AdvisorWorkspaceResponse } from '@/types/domain'

const ACTION_LABELS: Record<string, string> = {
  request_missing_data: 'Solicitar datos faltantes',
  recommend_projects: 'Recomendar proyectos',
  send_to_advisor: 'Enviar a asesor',
  schedule_visit: 'Agendar visita',
  enroll_nurture: 'Inscribir en nutrición',
  reprofile_later: 'Reperfilar más adelante',
  pause_contact: 'Pausar contacto',
  mark_not_eligible: 'Marcar como no elegible',
  manual_review: 'Revisión manual',
}

export function NextBestActionCard({ workspace }: { workspace: AdvisorWorkspaceResponse }) {
  const decisionType = workspace.next_actions?.decision_type
  const nextAction = workspace.next_best_action
  const explanation = workspace.next_actions?.explanation

  if (!nextAction && !decisionType) {
    return (
      <Card className="border-primary/30 bg-primary/5">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Compass className="h-4 w-4" /> Siguiente mejor acción
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            El motor de decisiones aún no ha evaluado este lead. Ejecuta la evaluación desde el backend
            (<code>POST /leads/&#123;id&#125;/decisions/evaluate/</code>) para obtener una recomendación.
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="border-primary/30 bg-primary/5">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Compass className="h-4 w-4" /> Siguiente mejor acción
        </CardTitle>
      </CardHeader>
      <CardContent className="flex flex-col gap-2">
        <div className="flex items-center gap-2">
          <Badge className="text-sm">{ACTION_LABELS[nextAction ?? ''] ?? nextAction ?? decisionType}</Badge>
        </div>
        {explanation && <p className="text-sm text-muted-foreground">{explanation}</p>}
      </CardContent>
    </Card>
  )
}
