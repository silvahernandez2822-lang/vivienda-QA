import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { Container } from '@/components/common/Container'
import { SectionHeading } from '@/components/common/SectionHeading'
import { ProjectFilters } from '@/features/projects/ProjectFilters'
import { ProjectsGrid } from '@/features/projects/ProjectsGrid'
import { useProjects } from '@/hooks/useProjects'

export default function ProjectsPage() {
  const [searchParams] = useSearchParams()
  const [search, setSearch] = useState(searchParams.get('search') ?? '')
  const [city, setCity] = useState('')

  const { data, isLoading, isError, refetch } = useProjects()

  const cities = useMemo(() => {
    const unique = new Set((data ?? []).map((project) => project.city).filter(Boolean))
    return Array.from(unique).sort((a, b) => a.localeCompare(b))
  }, [data])

  const filtered = useMemo(() => {
    if (!data) return data
    const query = search.trim().toLowerCase()
    return data.filter((project) => {
      const matchesCity = !city || project.city === city
      const matchesQuery =
        !query ||
        project.name.toLowerCase().includes(query) ||
        project.city.toLowerCase().includes(query) ||
        project.locality_or_municipality?.toLowerCase().includes(query) ||
        project.department?.toLowerCase().includes(query)
      return matchesCity && matchesQuery
    })
  }, [data, search, city])

  return (
    <div className="py-12">
      <Container className="flex flex-col gap-8">
        <SectionHeading
          eyebrow="Catálogo"
          title="Todos nuestros proyectos"
          description="Explora nuestro catálogo completo y encuentra el proyecto perfecto para ti."
        />

        <ProjectFilters search={search} onSearchChange={setSearch} city={city} onCityChange={setCity} cities={cities} />

        <ProjectsGrid projects={filtered} isLoading={isLoading} isError={isError} onRetry={() => refetch()} />
      </Container>
    </div>
  )
}
