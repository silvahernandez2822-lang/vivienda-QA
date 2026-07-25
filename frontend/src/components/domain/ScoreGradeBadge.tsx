import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'

const GRADE_STYLES: Record<string, string> = {
  A: 'bg-success text-success-foreground border-transparent',
  B: 'bg-primary text-primary-foreground border-transparent',
  C: 'bg-warning text-warning-foreground border-transparent',
  D: 'bg-destructive text-destructive-foreground border-transparent',
}

export function ScoreGradeBadge({ grade, className }: { grade?: string | null; className?: string }) {
  if (!grade) {
    return (
      <Badge variant="outline" className={className}>
        Sin score
      </Badge>
    )
  }

  return (
    <Badge className={cn(GRADE_STYLES[grade] ?? 'bg-muted text-muted-foreground', className)}>
      Grado {grade}
    </Badge>
  )
}
