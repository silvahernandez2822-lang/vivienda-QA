import { useEffect } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, MapPin } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { ErrorState } from '@/components/common/ErrorState'
import { StatusBadge } from '@/components/common/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { AmenitiesList } from '@/features/projects/AmenitiesList'
import { AvailableStagesPlaceholder } from '@/features/projects/AvailableStagesPlaceholder'
import { PriceSummaryCard } from '@/features/projects/PriceSummaryCard'
import { ProjectGallery } from '@/features/projects/ProjectGallery'
import { VirtualTourSection } from '@/features/projects/VirtualTourSection'
import { useChat } from '@/hooks/useChat'
import { useProject } from '@/hooks/useProject'
import { formatLocation } from '@/utils/formatters'

export default function ProjectDetailPage() {
  const { slug } = useParams<{ slug: string }>()
  const { data: project, isLoading, isError, refetch } = useProject(slug)
  const { setActiveProject } = useChat()

  useEffect(() => {
    if (project) setActiveProject({ slug: project.slug, name: project.name })
    return () => setActiveProject(null)
  }, [project, setActiveProject])

  if (isLoading) {
    return (
      <Container className="flex flex-col gap-6 py-12">
        <Skeleton className="aspect-[16/9] w-full rounded-3xl" />
        <Skeleton className="h-8 w-1/2" />
        <Skeleton className="h-4 w-1/3" />
      </Container>
    )
  }

  if (isError || !project) {
    return (
      <Container className="py-12">
        <ErrorState
          title="No encontramos este proyecto"
          description="El proyecto que buscas no existe o ya no está disponible."
          onRetry={() => refetch()}
        />
      </Container>
    )
  }

  const location = formatLocation(project.locality_or_municipality, project.city, project.department)

  return (
    <div className="py-8 sm:py-12">
      <Container className="flex flex-col gap-8">
        <Link
          to="/proyectos"
          className="flex items-center gap-1.5 text-sm font-medium text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" />
          Volver a proyectos
        </Link>

        <div className="grid grid-cols-1 gap-10 lg:grid-cols-[1fr_360px]">
          <div className="flex flex-col gap-8">
            <ProjectGallery images={[project.cover_image, ...project.gallery]} name={project.name} />

            <div className="flex flex-col gap-3">
              <div className="flex flex-wrap items-center gap-3">
                <StatusBadge status={project.status} />
                {location && (
                  <span className="flex items-center gap-1.5 text-sm text-muted-foreground">
                    <MapPin className="h-4 w-4" />
                    {location}
                  </span>
                )}
              </div>
              <h1 className="text-balance text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
                {project.name}
              </h1>
              {project.description && (
                <p className="text-balance leading-relaxed text-muted-foreground">{project.description}</p>
              )}
            </div>

            <section className="flex flex-col gap-4">
              <h2 className="text-xl font-semibold text-foreground">Amenidades y beneficios</h2>
              <AmenitiesList amenities={project.amenities} />
            </section>

            <section className="flex flex-col gap-4">
              <h2 className="text-xl font-semibold text-foreground">Recorrido virtual</h2>
              <VirtualTourSection tourUrls={project.virtual_tour_urls} />
            </section>

            <section className="flex flex-col gap-4">
              <h2 className="text-xl font-semibold text-foreground">Disponibilidad</h2>
              <AvailableStagesPlaceholder />
            </section>
          </div>

          <div className="lg:self-start">
            <PriceSummaryCard
              slug={project.slug}
              name={project.name}
              minPrice={project.min_price}
              maxPrice={project.max_price}
              availableUnits={project.available_units}
              brochureUrl={project.brochure_url}
            />
          </div>
        </div>
      </Container>
    </div>
  )
}
