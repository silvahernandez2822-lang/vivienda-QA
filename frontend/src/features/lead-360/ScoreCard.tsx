import { Gauge, Minus, Plus } from 'lucide-react'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ScoreGradeBadge } from '@/components/domain/ScoreGradeBadge'
import { cn } from '@/lib/utils'
import type { LeadScore } from '@/types/domain'

export function ScoreCard({ score }: { score: LeadScore | null }) {
  if (!score) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-base">
            <Gauge className="h-4 w-4" /> Score
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">Aún no se ha calculado un score para este lead.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2 text-base">
          <Gauge className="h-4 w-4" /> Score
        </CardTitle>
        <div className="flex items-center gap-2">
          <span className="text-2xl font-bold tabular-nums">{Number(score.value ?? 0).toFixed(0)}</span>
          <ScoreGradeBadge grade={score.grade} />
        </div>
      </CardHeader>
      <CardContent>
        <p className="mb-2 text-xs font-medium uppercase text-muted-foreground">Factores explicativos</p>
        <ul className="flex flex-col gap-2">
          {score.factors.map((factor) => (
            <li
              key={factor.code}
              className={cn(
                'flex items-start gap-2 rounded-md border px-3 py-2 text-sm',
                factor.direction === 'positive' ? 'border-success/30 bg-success/5' : 'border-destructive/30 bg-destructive/5',
              )}
            >
              <span
                className={cn(
                  'mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-white',
                  factor.direction === 'positive' ? 'bg-success' : 'bg-destructive',
                )}
              >
                {factor.direction === 'positive' ? <Plus className="h-3 w-3" /> : <Minus className="h-3 w-3" />}
              </span>
              <div className="flex-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{factor.label}</span>
                  <span
                    className={cn(
                      'shrink-0 font-mono text-xs',
                      factor.direction === 'positive' ? 'text-success' : 'text-destructive',
                    )}
                  >
                    {factor.contribution > 0 ? '+' : ''}
                    {factor.contribution}
                  </span>
                </div>
                <p className="text-xs text-muted-foreground">{factor.explanation}</p>
              </div>
            </li>
          ))}
          {score.factors.length === 0 && (
            <li className="text-sm text-muted-foreground">Sin factores registrados para este cálculo.</li>
          )}
        </ul>
      </CardContent>
    </Card>
  )
}
