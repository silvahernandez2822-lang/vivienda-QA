import { BadgeCheck, Handshake, PiggyBank, ShieldCheck } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { SectionHeading } from '@/components/common/SectionHeading'

interface Benefit {
  icon: LucideIcon
  title: string
  description: string
}

const BENEFITS: Benefit[] = [
  {
    icon: BadgeCheck,
    title: 'Proyectos verificados',
    description: 'Cada proyecto que ves aquí está validado directamente con las constructoras.',
  },
  {
    icon: Handshake,
    title: 'Asesoría de principio a fin',
    description: 'Desde tu primera pregunta hasta la firma, siempre acompañado por un experto.',
  },
  {
    icon: PiggyBank,
    title: 'Simulación financiera',
    description: 'Descubre si aplicas a subsidios y cuál es tu capacidad de compra real.',
  },
  {
    icon: ShieldCheck,
    title: 'Proceso seguro',
    description: 'Tu información está protegida y solo se usa para ayudarte a encontrar tu hogar.',
  },
]

export function Benefits() {
  return (
    <section className="border-y border-border/60 bg-muted/30 py-20">
      <Container className="flex flex-col gap-10">
        <SectionHeading
          align="center"
          eyebrow="¿Por qué elegirnos?"
          title="Todo lo que necesitas para comprar con confianza"
        />

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {BENEFITS.map((benefit) => (
            <div
              key={benefit.title}
              className="flex flex-col items-center gap-3 rounded-2xl bg-background p-6 text-center shadow-card"
            >
              <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
                <benefit.icon className="h-6 w-6" />
              </div>
              <h3 className="font-semibold text-foreground">{benefit.title}</h3>
              <p className="text-sm text-muted-foreground">{benefit.description}</p>
            </div>
          ))}
        </div>
      </Container>
    </section>
  )
}
