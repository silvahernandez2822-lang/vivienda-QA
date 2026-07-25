import { Building2 } from 'lucide-react'

import { EmptyState } from '@/components/common/EmptyState'
import { ErrorState } from '@/components/common/ErrorState'
import { ProjectCard } from '@/features/projects/ProjectCard'
import { ProjectCardSkeleton } from '@/features/projects/ProjectCardSkeleton'
import type { PublicProjectListItem } from '@/types/domain'

export function ProjectsGrid({
  projects,
  isLoading,
  isError,
  onRetry,
  emptyMessage = 'No encontramos proyectos con esos criterios. Intenta con otra búsqueda.',
}: {
  projects: PublicProjectListItem[] | undefined
  isLoading: boolean
  isError: boolean
  onRetry?: () => void
  emptyMessage?: string
}) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, index) => (
          <ProjectCardSkeleton key={index} />
        ))}
      </div>
    )
  }

  if (isError) {
    return (
      <ErrorState
        title="No pudimos cargar los proyectos"
        description="Verifica tu conexión e intenta de nuevo."
        onRetry={onRetry}
      />
    )
  }

  if (!projects || projects.length === 0) {
    return <EmptyState icon={Building2} title="Sin resultados" description={emptyMessage} />
  }

  return (
    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
      {projects.map((project) => (
        <ProjectCard key={project.id} project={project} />
      ))}
    </div>
  )
}
