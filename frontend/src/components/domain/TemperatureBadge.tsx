import { Flame, Snowflake, Thermometer } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import type { LeadTemperature } from '@/types/domain'

export function TemperatureBadge({ temperature }: { temperature: LeadTemperature | null }) {
  if (!temperature) {
    return (
      <Badge variant="outline" className="gap-1">
        <Thermometer className="h-3 w-3" /> Sin dato
      </Badge>
    )
  }

  if (temperature === 'hot') {
    return (
      <Badge variant="destructive" className="gap-1">
        <Flame className="h-3 w-3" /> Caliente
      </Badge>
    )
  }

  if (temperature === 'warm') {
    return (
      <Badge variant="warning" className="gap-1">
        <Thermometer className="h-3 w-3" /> Tibio
      </Badge>
    )
  }

  return (
    <Badge variant="secondary" className="gap-1">
      <Snowflake className="h-3 w-3" /> Frío
    </Badge>
  )
}
