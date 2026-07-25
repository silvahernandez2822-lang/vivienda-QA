import { Link } from 'react-router-dom'
import { Home, Mail, MapPin, Phone } from 'lucide-react'

import { Container } from '@/components/common/Container'

export function Footer() {
  return (
    <footer className="border-t border-border/60 bg-muted/30">
      <Container className="grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
        <div className="flex flex-col gap-3">
          <Link to="/" className="flex items-center gap-2 font-bold text-foreground">
            <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-primary text-primary-foreground">
              <Home className="h-4 w-4" />
            </span>
            <span className="text-lg tracking-tight">Vivienda</span>
          </Link>
          <p className="max-w-xs text-sm text-muted-foreground">
            Encuentra el proyecto de vivienda ideal para ti y tu familia, con acompañamiento personalizado de
            principio a fin.
          </p>
        </div>

        <div className="flex flex-col gap-3">
          <h4 className="text-sm font-semibold text-foreground">Explorar</h4>
          <Link to="/" className="text-sm text-muted-foreground hover:text-foreground">
            Inicio
          </Link>
          <Link to="/proyectos" className="text-sm text-muted-foreground hover:text-foreground">
            Proyectos
          </Link>
        </div>

        <div className="flex flex-col gap-3">
          <h4 className="text-sm font-semibold text-foreground">Empresa</h4>
          <span className="text-sm text-muted-foreground">Sobre nosotros</span>
          <span className="text-sm text-muted-foreground">Trabaja con nosotros</span>
          <span className="text-sm text-muted-foreground">Términos y condiciones</span>
        </div>

        <div className="flex flex-col gap-3">
          <h4 className="text-sm font-semibold text-foreground">Contacto</h4>
          <span className="flex items-center gap-2 text-sm text-muted-foreground">
            <Phone className="h-4 w-4" /> +57 300 000 0000
          </span>
          <span className="flex items-center gap-2 text-sm text-muted-foreground">
            <Mail className="h-4 w-4" /> hola@vivienda.co
          </span>
          <span className="flex items-center gap-2 text-sm text-muted-foreground">
            <MapPin className="h-4 w-4" /> Bogotá D.C., Colombia
          </span>
        </div>
      </Container>

      <Container className="flex flex-col gap-2 border-t border-border/60 py-6 text-xs text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
        <span>© {new Date().getFullYear()} Vivienda. Todos los derechos reservados.</span>
        <span>Hecho con ♥ para ayudarte a encontrar tu próximo hogar.</span>
      </Container>
    </footer>
  )
}
