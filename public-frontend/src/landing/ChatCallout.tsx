import { MessageCircle } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { Button } from '@/components/ui/button'
import { useChat } from '@/hooks/useChat'

export function ChatCallout() {
  const { openChat } = useChat()

  return (
    <section className="py-20">
      <Container>
        <div className="flex flex-col items-center gap-6 rounded-3xl bg-gradient-to-br from-primary to-blue-600 px-8 py-14 text-center text-primary-foreground shadow-2xl">
          <span className="flex h-14 w-14 items-center justify-center rounded-full bg-white/15">
            <MessageCircle className="h-7 w-7" />
          </span>
          <h2 className="max-w-lg text-balance text-3xl font-bold tracking-tight sm:text-4xl">
            ¿No sabes por dónde empezar? Cuéntale a Sofía qué estás buscando
          </h2>
          <p className="max-w-md text-balance text-primary-foreground/85">
            En pocos minutos te ayuda a encontrar el proyecto ideal según tu presupuesto y necesidades.
          </p>
          <Button variant="secondary" size="lg" onClick={openChat}>
            Iniciar conversación
          </Button>
        </div>
      </Container>
    </section>
  )
}
