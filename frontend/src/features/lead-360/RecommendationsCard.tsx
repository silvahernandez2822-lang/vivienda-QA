import { AlertTriangle, Building, CheckCircle2 } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { cn } from '@/lib/utils'
import type { ProjectRecommendation } from '@/types/domain'

export function RecommendationsCard({ recommendations }: { recommendations: ProjectRecommendation[] }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Building className="h-4 w-4" /> Proyectos recomendados
        </CardTitle>
      </CardHeader>
      <CardContent>
        {recommendations.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No hay recomendaciones de proyectos generadas todavía para este lead.
          </p>
        ) : (
          <ul className="flex flex-col gap-3">
            {recommendations.map((rec) => (
              <li key={rec.project_id} className="rounded-md border p-3">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{rec.name}</span>
                  <Badge variant={rec.eligible === false ? 'destructive' : 'success'}>
                    {Number(rec.compatibility_score).toFixed(0)}% compatible
                  </Badge>
                </div>

                {rec.reasons.length > 0 && (
                  <ul className="mt-2 flex flex-col gap-1">
                    {rec.reasons.map((reason, idx) => (
                      <li key={idx} className="flex items-start gap-1.5 text-xs text-muted-foreground">
                        <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" /> {reason}
                      </li>
                    ))}
                  </ul>
                )}

                {rec.blockers.length > 0 && (
                  <ul className={cn('mt-2 flex flex-col gap-1 rounded-md bg-destructive/5 p-2')}>
                    {rec.blockers.map((blocker, idx) => (
                      <li key={idx} className="flex items-start gap-1.5 text-xs font-medium text-destructive">
                        <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" /> {blocker}
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  )
}
