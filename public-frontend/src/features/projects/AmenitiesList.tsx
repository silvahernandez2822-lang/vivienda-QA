import { CheckCircle2 } from 'lucide-react'

function normalizeAmenities(amenities: string[] | Record<string, unknown> | null | undefined): string[] {
  if (!amenities) return []
  if (Array.isArray(amenities)) return amenities.filter((item): item is string => typeof item === 'string')
  return Object.entries(amenities)
    .filter(([, value]) => Boolean(value))
    .map(([key]) => key.replace(/_/g, ' '))
}

export function AmenitiesList({ amenities }: { amenities: string[] | Record<string, unknown> | null | undefined }) {
  const items = normalizeAmenities(amenities)
  if (items.length === 0) {
    return (
      <p className="text-sm text-muted-foreground">
        Nuestro asesor te compartirá el listado completo de amenidades de este proyecto.
      </p>
    )
  }

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
      {items.map((item) => (
        <div key={item} className="flex items-center gap-2.5 text-sm text-foreground">
          <CheckCircle2 className="h-4 w-4 shrink-0 text-primary" />
          <span className="capitalize">{item}</span>
        </div>
      ))}
    </div>
  )
}
