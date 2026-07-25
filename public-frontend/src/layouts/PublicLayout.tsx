import type { ReactNode } from 'react'

import { Footer } from '@/layouts/Footer'
import { Navbar } from '@/layouts/Navbar'

export function PublicLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  )
}
