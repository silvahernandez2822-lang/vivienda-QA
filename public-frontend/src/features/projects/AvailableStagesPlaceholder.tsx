import { Layers } from 'lucide-react'

import { Card, CardContent } from '@/components/ui/card'

/** Real "available stages / units" (etapas, torres, apartamentos disponibles)
 * will come from the backend's inventory module once it exists — the
 * layout is ready for it, this only shows a placeholder so we never
 * hardcode fake unit data. */
export function AvailableStagesPlaceholder() {
  return (
    <Card className="border-dashed bg-muted/20">
      <CardContent className="flex items-center gap-4 p-6">
        <div className="flex h-11 w-11 items-center justify-center rounded-full bg-primary/10 text-primary">
          <Layers className="h-5 w-5" />
        </div>
        <div>
          <p className="text-sm font-semibold text-foreground">Etapas y unidades disponibles</p>
          <p className="text-sm text-muted-foreground">
            Nuestro asesor te compartirá la disponibilidad actualizada de etapas y unidades para este proyecto.
          </p>
        </div>
      </CardContent>
    </Card>
  )
}
