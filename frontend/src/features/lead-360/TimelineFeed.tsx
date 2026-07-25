import { History } from 'lucide-react'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ScrollArea } from '@/components/ui/scroll-area'
import { cn } from '@/lib/utils'
import { getEventMeta } from '@/features/lead-360/eventTypeMeta'
import type { LeadEvent } from '@/types/domain'

function describePayload(payload: Record<string, unknown>): string | null {
  if (!payload || Object.keys(payload).length === 0) return null
  if (typeof payload.from === 'string' && typeof payload.to === 'string') {
    return `${payload.from} → ${payload.to}`
  }
  if (typeof payload.channel === 'string') return payload.channel
  if (typeof payload.field_name === 'string') return payload.field_name
  if (typeof payload.score === 'number') return `Score: ${payload.score}`
  return null
}

function TimelineItem({ event }: { event: LeadEvent }) {
  const meta = getEventMeta(event.event_type)
  const Icon = meta.icon
  const detail = describePayload(event.payload)

  const toneClasses =
    meta.tone === 'positive'
      ? 'bg-success text-success-foreground'
      : meta.tone === 'negative'
        ? 'bg-destructive text-destructive-foreground'
        : meta.tone === 'default'
          ? 'bg-primary text-primary-foreground'
          : 'bg-muted-foreground/20 text-muted-foreground'

  return (
    <li className="timeline-connector flex gap-3 pb-4">
      <span className={cn('flex h-7 w-7 shrink-0 items-center justify-center rounded-full', toneClasses)}>
        <Icon className="h-3.5 w-3.5" />
      </span>
      <div className="flex-1">
        <p className="text-sm font-medium">{meta.label}</p>
        {detail && <p className="text-xs text-muted-foreground">{detail}</p>}
        <p className="text-xs text-muted-foreground/70">
          {new Date(event.occurred_at).toLocaleString('es-CO', { dateStyle: 'medium', timeStyle: 'short' })}
        </p>
      </div>
    </li>
  )
}

export function TimelineFeed({ events }: { events: LeadEvent[] }) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <History className="h-4 w-4" /> Timeline
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 overflow-hidden">
        <ScrollArea className="h-[560px] pr-3">
          {events.length === 0 ? (
            <p className="text-sm text-muted-foreground">Sin eventos registrados todavía.</p>
          ) : (
            <ul>
              {events.map((event) => (
                <TimelineItem key={event.id} event={event} />
              ))}
            </ul>
          )}
        </ScrollArea>
      </CardContent>
    </Card>
  )
}
