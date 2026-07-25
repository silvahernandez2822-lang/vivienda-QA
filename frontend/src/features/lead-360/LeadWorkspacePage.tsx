import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, Loader2 } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { getProblemMessage } from '@/api/axios'
import { useLeadWorkspace } from '@/features/lead-360/leadWorkspaceApi'
import { LeadProfileCard } from '@/features/lead-360/LeadProfileCard'
import { ScoreCard } from '@/features/lead-360/ScoreCard'
import { RecommendationsCard } from '@/features/lead-360/RecommendationsCard'
import { NextBestActionCard } from '@/features/lead-360/NextBestActionCard'
import { TimelineFeed } from '@/features/lead-360/TimelineFeed'

export default function LeadWorkspacePage() {
  const { id } = useParams<{ id: string }>()
  const { data, isLoading, isError, error } = useLeadWorkspace(id)

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-24 text-muted-foreground">
        <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Cargando workspace del lead...
      </div>
    )
  }

  if (isError || !data) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-10">
        <Card className="border-destructive/40">
          <CardContent className="p-4 text-sm text-destructive">
            {error ? getProblemMessage(error) : 'No se encontró información para este lead.'}
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-6">
      <div className="mb-4">
        <Button asChild variant="ghost" size="sm">
          <Link to="/inbox">
            <ArrowLeft className="h-4 w-4" /> Volver a la bandeja
          </Link>
        </Button>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[320px_1fr_340px]">
        {/* Columna izquierda: Perfil */}
        <div className="flex flex-col gap-4">
          <LeadProfileCard lead={data.lead} profile={data.profile} />
        </div>

        {/* Columna central: Inteligencia y recomendaciones */}
        <div className="flex flex-col gap-4">
          <NextBestActionCard workspace={data} />
          <ScoreCard score={data.score} />
          <RecommendationsCard recommendations={data.recommendations} />
        </div>

        {/* Columna derecha: Timeline */}
        <div className="flex flex-col gap-4">
          <TimelineFeed events={data.timeline} />
        </div>
      </div>
    </div>
  )
}
