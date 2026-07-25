import { Building2, MessageCircleHeart, Sparkles, UserCheck } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { SectionHeading } from '@/components/common/SectionHeading'

interface Step {
  icon: LucideIcon
  title: string
  description: string
}

const STEPS: Step[] = [
  {
    icon: Building2,
    title: 'Explora proyectos',
    description: 'Filtra por ciudad, precio y características hasta encontrar el que se ajusta a ti.',
  },
  {
    icon: MessageCircleHeart,
    title: 'Habla con Sofía',
    description: 'Nuestra asesora virtual te conoce, entiende tus necesidades y responde tus dudas al instante.',
  },
  {
    icon: Sparkles,
    title: 'Recibe recomendaciones',
    description: 'Con base en tu perfil, te sugerimos los proyectos y opciones de financiación ideales para ti.',
  },
  {
    icon: UserCheck,
    title: 'Conecta con un asesor',
    description: 'Cuando estés listo, un asesor humano de nuestro equipo continúa contigo hasta la firma.',
  },
]

export function HowItWorks() {
  return (
    <section className="py-20">
      <Container className="flex flex-col gap-12">
        <SectionHeading align="center" eyebrow="Cómo funciona" title="Tu camino hacia un nuevo hogar, en 4 pasos" />

        <div className="grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((step, index) => (
            <div key={step.title} className="relative flex flex-col items-center gap-3 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary text-primary-foreground shadow-soft">
                <step.icon className="h-6 w-6" />
              </div>
              <span className="text-xs font-bold uppercase tracking-wide text-primary">Paso {index + 1}</span>
              <h3 className="font-semibold text-foreground">{step.title}</h3>
              <p className="text-sm text-muted-foreground">{step.description}</p>
            </div>
          ))}
        </div>
      </Container>
    </section>
  )
}
