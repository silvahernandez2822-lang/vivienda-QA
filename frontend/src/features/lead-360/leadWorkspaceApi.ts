import { useQuery } from '@tanstack/react-query'

import { api } from '@/api/axios'
import type { AdvisorWorkspaceResponse } from '@/types/domain'

async function fetchLeadWorkspace(leadId: string): Promise<AdvisorWorkspaceResponse> {
  const { data } = await api.get<AdvisorWorkspaceResponse>(`advisor/leads/${leadId}/workspace/`)
  return data
}

export function useLeadWorkspace(leadId: string | undefined) {
  return useQuery({
    queryKey: ['lead-workspace', leadId],
    queryFn: () => fetchLeadWorkspace(leadId as string),
    enabled: Boolean(leadId),
  })
}
