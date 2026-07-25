import { useQuery } from '@tanstack/react-query'

import { fetchProjectBySlug } from '@/api/projects'

export function useProject(slug: string | undefined) {
  return useQuery({
    queryKey: ['public-project', slug],
    queryFn: () => fetchProjectBySlug(slug as string),
    enabled: Boolean(slug),
    staleTime: 60_000,
    retry: 1,
  })
}
