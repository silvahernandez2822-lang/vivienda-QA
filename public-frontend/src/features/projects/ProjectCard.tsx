import { Link } from 'react-router-dom'
import { FileText, MapPin, View } from 'lucide-react'
import { motion } from 'framer-motion'

import { StatusBadge } from '@/components/common/StatusBadge'
import type { PublicProjectListItem } from '@/types/domain'
import { formatLocation, formatPriceRange } from '@/utils/formatters'

export function ProjectCard({ project }: { project: PublicProjectListItem }) {
  const priceLabel = formatPriceRange(project.min_price, project.max_price)
  const location = formatLocation(project.locality_or_municipality, project.city)

  return (
    <motion.div whileHover={{ y: -4 }} transition={{ duration: 0.2 }}>
      <Link
        to={`/proyectos/${project.slug}`}
        className="group flex h-full flex-col overflow-hidden rounded-2xl border border-border/60 bg-card shadow-card transition-shadow hover:shadow-xl"
      >
        <div className="relative aspect-[4/3] overflow-hidden bg-muted">
          <img
            src={project.cover_image}
            alt={project.name}
            loading="lazy"
            className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
          />
          <div className="absolute left-3 top-3">
            <StatusBadge status={project.status} />
          </div>
          {(project.has_brochure || project.has_virtual_tour) && (
            <div className="absolute bottom-3 right-3 flex gap-1.5">
              {project.has_virtual_tour && (
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-background/90 text-foreground shadow-sm">
                  <View className="h-3.5 w-3.5" />
                </span>
              )}
              {project.has_brochure && (
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-background/90 text-foreground shadow-sm">
                  <FileText className="h-3.5 w-3.5" />
                </span>
              )}
            </div>
          )}
        </div>

        <div className="flex flex-1 flex-col gap-2 p-4">
          <h3 className="line-clamp-1 text-base font-semibold text-foreground">{project.name}</h3>
          {location && (
            <span className="flex items-center gap-1.5 text-sm text-muted-foreground">
              <MapPin className="h-3.5 w-3.5 shrink-0" />
              <span className="line-clamp-1">{location}</span>
            </span>
          )}
          <div className="mt-auto flex items-center justify-between pt-2">
            <span className="text-sm font-medium text-foreground">{priceLabel ?? 'Precio a consultar'}</span>
            <span className="text-sm font-semibold text-primary group-hover:underline">Ver proyecto →</span>
          </div>
        </div>
      </Link>
    </motion.div>
  )
}
