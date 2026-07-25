import { Link, NavLink } from 'react-router-dom'
import { Home, MessageCircle } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { Container } from '@/components/common/Container'
import { useChat } from '@/hooks/useChat'
import { cn } from '@/utils/cn'

export function Navbar() {
  const { openChat } = useChat()

  return (
    <header className="sticky top-0 z-40 border-b border-border/60 bg-background/80 backdrop-blur-md">
      <Container className="flex h-16 items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-foreground">
          <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-primary text-primary-foreground">
            <Home className="h-4 w-4" />
          </span>
          <span className="text-lg tracking-tight">Vivienda</span>
        </Link>

        <nav className="hidden items-center gap-8 text-sm font-medium sm:flex">
          <NavLink
            to="/"
            className={({ isActive }) =>
              cn('text-muted-foreground transition-colors hover:text-foreground', isActive && 'text-foreground')
            }
          >
            Inicio
          </NavLink>
          <NavLink
            to="/proyectos"
            className={({ isActive }) =>
              cn('text-muted-foreground transition-colors hover:text-foreground', isActive && 'text-foreground')
            }
          >
            Proyectos
          </NavLink>
        </nav>

        <Button size="sm" onClick={openChat} className="gap-2">
          <MessageCircle className="h-4 w-4" />
          <span className="hidden sm:inline">Habla con un asesor</span>
          <span className="sm:hidden">Asesor</span>
        </Button>
      </Container>
    </header>
  )
}
