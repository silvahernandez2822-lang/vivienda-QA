import type { ReactNode } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Building2, Inbox, LogOut } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { useAuthStore } from '@/features/auth/useAuth'

export function AppLayout({ children }: { children: ReactNode }) {
  const navigate = useNavigate()
  const username = useAuthStore((state) => state.username)
  const logout = useAuthStore((state) => state.logout)

  function handleLogout() {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="flex min-h-screen flex-col bg-muted/30">
      <header className="flex h-14 items-center justify-between border-b bg-background px-4">
        <Link to="/inbox" className="flex items-center gap-2 font-semibold">
          <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <Building2 className="h-4 w-4" />
          </div>
          Lead Intelligence
        </Link>
        <nav className="flex items-center gap-1">
          <Button asChild variant="ghost" size="sm">
            <Link to="/inbox">
              <Inbox className="h-4 w-4" />
              Inbox
            </Link>
          </Button>
          {username && <span className="mx-2 text-sm text-muted-foreground">{username}</span>}
          <Button variant="ghost" size="sm" onClick={handleLogout}>
            <LogOut className="h-4 w-4" />
            Salir
          </Button>
        </nav>
      </header>
      <main className="flex-1">{children}</main>
    </div>
  )
}
