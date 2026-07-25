import { useQuery } from '@tanstack/react-query'

import { api } from '@/api/axios'
import type { AdvisorInboxItem } from '@/types/domain'

async function fetchAdvisorInbox(): Promise<AdvisorInboxItem[]> {
  const { data } = await api.get<AdvisorInboxItem[]>('advisor/inbox/')
  return data
}

export function useAdvisorInbox() {
  return useQuery({
    queryKey: ['advisor-inbox'],
    queryFn: fetchAdvisorInbox,
    refetchInterval: 30_000,
  })
}
