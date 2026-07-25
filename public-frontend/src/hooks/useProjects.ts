import { useQuery } from '@tanstack/react-query'

import { fetchProjects } from '@/api/projects'

export function useProjects() {
  return useQuery({
    queryKey: ['public-projects'],
    queryFn: fetchProjects,
    staleTime: 60_000,
  })
}
