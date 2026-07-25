// Human-readable labels for the controlled enums used by `apps.profiling`
// (see `apps/profiling/enums.py` and `apps/profiling/questions.py` on the backend).

const AFFILIATION_LABELS: Record<string, string> = {
  affiliate: 'Afiliado',
  non_affiliate: 'No afiliado',
  unknown: 'Desconocido',
  eligible_to_affiliate: 'Elegible para afiliarse',
}

const INCOME_RANGE_LABELS: Record<string, string> = {
  up_to_2_smlv: 'Hasta 2 SMLV',
  '2_4_smlv': 'Entre 2 y 4 SMLV',
  '4_8_smlv': 'Entre 4 y 8 SMLV',
  over_8_smlv: 'Más de 8 SMLV',
}

const PURCHASE_HORIZON_LABELS: Record<string, string> = {
  '0_3_months': 'En los próximos 3 meses',
  '3_6_months': 'Entre 3 y 6 meses',
  '6_12_months': 'Entre 6 y 12 meses',
  over_12_months: 'Más de 12 meses',
  exploring: 'Solo explorando',
}

const CREDIT_STATUS_LABELS: Record<string, string> = {
  unknown: 'Desconocido',
  not_evaluated: 'No evaluado',
  self_reported_good: 'Buena (autoreportada)',
  self_reported_issues: 'Con problemas (autoreportada)',
  preapproved: 'Preaprobado',
  needs_recovery: 'Necesita recuperación',
}

function lookup(map: Record<string, string>, value?: string | number | boolean | null) {
  if (value === null || value === undefined || value === '') return value
  return map[String(value)] ?? value
}

export function labelAffiliation(value?: string | number | boolean | null) {
  return lookup(AFFILIATION_LABELS, value)
}

export function labelIncomeRange(value?: string | number | boolean | null) {
  return lookup(INCOME_RANGE_LABELS, value)
}

export function labelPurchaseHorizon(value?: string | number | boolean | null) {
  return lookup(PURCHASE_HORIZON_LABELS, value)
}

export function labelCreditStatus(value?: string | number | boolean | null) {
  return lookup(CREDIT_STATUS_LABELS, value)
}
