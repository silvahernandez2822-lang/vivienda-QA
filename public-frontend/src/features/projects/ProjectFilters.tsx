import { Search, X } from 'lucide-react'

import { Input } from '@/components/ui/input'

export function ProjectFilters({
  search,
  onSearchChange,
  city,
  onCityChange,
  cities,
}: {
  search: string
  onSearchChange: (value: string) => void
  city: string
  onCityChange: (value: string) => void
  cities: string[]
}) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
      <div className="relative flex-1">
        <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          value={search}
          onChange={(event) => onSearchChange(event.target.value)}
          placeholder="Busca por nombre o ubicación..."
          className="pl-10"
        />
        {search && (
          <button
            type="button"
            onClick={() => onSearchChange('')}
            aria-label="Limpiar búsqueda"
            className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      <select
        value={city}
        onChange={(event) => onCityChange(event.target.value)}
        className="h-11 rounded-full border border-input bg-background px-4 text-sm text-foreground shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring sm:w-56"
      >
        <option value="">Todas las ciudades</option>
        {cities.map((cityOption) => (
          <option key={cityOption} value={cityOption}>
            {cityOption}
          </option>
        ))}
      </select>
    </div>
  )
}
