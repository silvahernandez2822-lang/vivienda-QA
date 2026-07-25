import { Card, CardContent } from '@/components/ui/card'
import { BrochureButton } from '@/features/projects/BrochureButton'
import { TalkToAdvisorButton } from '@/features/projects/TalkToAdvisorButton'
import { formatFullCurrency } from '@/utils/formatters'

export function PriceSummaryCard({
  slug,
  name,
  minPrice,
  maxPrice,
  availableUnits,
  brochureUrl,
}: {
  slug: string
  name: string
  minPrice: string | number | null
  maxPrice: string | number | null
  availableUnits: number | null
  brochureUrl: string | null
}) {
  const minLabel = formatFullCurrency(minPrice)
  const maxLabel = formatFullCurrency(maxPrice)

  return (
    <Card className="sticky top-24">
      <CardContent className="flex flex-col gap-5 p-6">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Precio estimado</p>
          {minLabel || maxLabel ? (
            <p className="mt-1 text-2xl font-bold text-foreground">{minLabel ?? maxLabel}</p>
          ) : (
            <p className="mt-1 text-lg font-semibold text-muted-foreground">A consultar con un asesor</p>
          )}
          {minLabel && maxLabel && minLabel !== maxLabel && (
            <p className="text-sm text-muted-foreground">hasta {maxLabel}</p>
          )}
        </div>

        {availableUnits !== null && availableUnits !== undefined && (
          <div className="flex items-center justify-between rounded-xl bg-muted/50 px-4 py-2.5 text-sm">
            <span className="text-muted-foreground">Unidades disponibles</span>
            <span className="font-semibold text-foreground">{availableUnits}</span>
          </div>
        )}

        <div className="flex flex-col gap-2.5">
          <TalkToAdvisorButton projectSlug={slug} projectName={name} />
          <BrochureButton brochureUrl={brochureUrl} />
        </div>

        <p className="text-center text-xs text-muted-foreground">
          Sin compromiso · Respuesta en minutos con nuestra asesora virtual
        </p>
      </CardContent>
    </Card>
  )
}
