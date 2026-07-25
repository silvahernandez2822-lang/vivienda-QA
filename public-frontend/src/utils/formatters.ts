import type { ProjectStatus } from '@/types/domain'

const copFormatter = new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency: 'COP',
  maximumFractionDigits: 0,
})

/** Formats a peso amount compactly, e.g. $320.000.000 -> "$320M". Falls back
 * to the full formatted value for smaller numbers. */
export function formatCurrencyCompact(value: string | number | null | undefined): string | null {
  if (value === null || value === undefined || value === '') return null
  const amount = typeof value === 'string' ? Number(value) : value
  if (!Number.isFinite(amount) || amount <= 0) return null

  if (amount >= 1_000_000) {
    const millions = amount / 1_000_000
    const rounded = millions >= 100 ? Math.round(millions) : Math.round(millions * 10) / 10
    return `$${rounded.toLocaleString('es-CO')}M`
  }
  return copFormatter.format(amount)
}

export function formatPriceRange(
  min: string | number | null | undefined,
  max: string | number | null | undefined,
): string | null {
  const minLabel = formatCurrencyCompact(min)
  const maxLabel = formatCurrencyCompact(max)
  if (minLabel && maxLabel && minLabel !== maxLabel) return `Desde ${minLabel} hasta ${maxLabel}`
  if (minLabel) return `Desde ${minLabel}`
  if (maxLabel) return `Hasta ${maxLabel}`
  return null
}

export function formatFullCurrency(value: string | number | null | undefined): string | null {
  if (value === null || value === undefined || value === '') return null
  const amount = typeof value === 'string' ? Number(value) : value
  if (!Number.isFinite(amount) || amount <= 0) return null
  return copFormatter.format(amount)
}

export function formatChatTime(isoDate: string): string {
  try {
    return new Intl.DateTimeFormat('es-CO', { hour: '2-digit', minute: '2-digit' }).format(new Date(isoDate))
  } catch {
    return ''
  }
}

/** Joins location parts while dropping consecutive duplicates — several
 * catalog rows have `city` and `locality_or_municipality` set to the exact
 * same value (see `import_projects_catalog`'s forward-fill of merged
 * Excel cells), which would otherwise render as "X, X". */
export function formatLocation(...parts: (string | null | undefined)[]): string {
  const seen = new Set<string>()
  const result: string[] = []
  for (const part of parts) {
    const trimmed = part?.trim()
    if (!trimmed) continue
    const key = trimmed.toLowerCase()
    if (seen.has(key)) continue
    seen.add(key)
    result.push(trimmed)
  }
  return result.join(', ')
}

export function initials(name: string): string {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join('')
}

export const PROJECT_STATUS_LABEL: Record<ProjectStatus, string> = {
  active: 'Disponible',
  paused: 'En pausa',
  sold_out: 'Agotado',
  coming_soon: 'Próximamente',
  archived: 'No disponible',
}

export const PROJECT_STATUS_VARIANT: Record<ProjectStatus, 'success' | 'warning' | 'muted' | 'default'> = {
  active: 'success',
  paused: 'warning',
  sold_out: 'muted',
  coming_soon: 'default',
  archived: 'muted',
}
