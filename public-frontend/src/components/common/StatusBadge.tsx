import { Badge } from '@/components/ui/badge'
import type { ProjectStatus } from '@/types/domain'
import { PROJECT_STATUS_LABEL, PROJECT_STATUS_VARIANT } from '@/utils/formatters'

export function StatusBadge({ status }: { status: ProjectStatus }) {
  return <Badge variant={PROJECT_STATUS_VARIANT[status] ?? 'default'}>{PROJECT_STATUS_LABEL[status] ?? status}</Badge>
}
