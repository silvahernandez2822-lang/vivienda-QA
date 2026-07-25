import { Link } from 'react-router-dom'
import { Home } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { Button } from '@/components/ui/button'

export default function NotFoundPage() {
  return (
    <Container className="flex flex-col items-center gap-4 py-32 text-center">
      <span className="text-6xl font-black text-primary">404</span>
      <h1 className="text-2xl font-semibold text-foreground">Esta página no existe</h1>
      <p className="max-w-sm text-muted-foreground">
        Puede que el enlace esté roto o la página se haya movido. Vuelve al inicio para seguir explorando.
      </p>
      <Button asChild size="lg">
        <Link to="/">
          <Home className="h-4 w-4" />
          Volver al inicio
        </Link>
      </Button>
    </Container>
  )
}
