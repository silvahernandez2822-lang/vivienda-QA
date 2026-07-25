import { Link } from 'react-router-dom'

import { Container } from '@/components/common/Container'
import { SectionHeading } from '@/components/common/SectionHeading'
import { Button } from '@/components/ui/button'
import { ProjectsGrid } from '@/features/projects/ProjectsGrid'
import { useProjects } from '@/hooks/useProjects'

const FEATURED_COUNT = 6

export function FeaturedProjects() {
  const { data, isLoading, isError, refetch } = useProjects()
  const featured = data?.slice(0, FEATURED_COUNT)

  return (
    <section className="py-20">
      <Container className="flex flex-col gap-10">
        <SectionHeading
          eyebrow="Proyectos destacados"
          title="Vivienda pensada para cada etapa de tu vida"
          description="Selecciona un proyecto y conversa con nuestra asesora virtual para conocer si aplicas a subsidios, financiación y más."
          action={
            <Button asChild variant="outline">
              <Link to="/proyectos">Ver todos los proyectos</Link>
            </Button>
          }
        />

        <ProjectsGrid projects={featured} isLoading={isLoading} isError={isError} onRetry={() => refetch()} />
      </Container>
    </section>
  )
}
