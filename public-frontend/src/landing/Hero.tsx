import { useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search } from 'lucide-react'

import { Container } from '@/components/common/Container'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

export function Hero() {
  const [search, setSearch] = useState('')
  const navigate = useNavigate()

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    navigate(search.trim() ? `/proyectos?search=${encodeURIComponent(search.trim())}` : '/proyectos')
  }

  return (
    <section className="relative overflow-hidden bg-foreground text-background">
      <div className="absolute inset-0">
        <img
          src="https://picsum.photos/seed/vivienda-hero/1920/1080"
          alt=""
          className="h-full w-full object-cover opacity-40"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-foreground via-foreground/70 to-foreground/30" />
      </div>

      <Container className="relative flex min-h-[560px] flex-col items-center justify-center gap-6 py-24 text-center sm:min-h-[620px]">
        <motion.span
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="rounded-full bg-white/10 px-4 py-1.5 text-xs font-semibold uppercase tracking-wide text-background/90 backdrop-blur"
        >
          + de 30 proyectos verificados en Colombia
        </motion.span>

        <motion.h1
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 }}
          className="max-w-3xl text-balance text-4xl font-extrabold tracking-tight sm:text-5xl lg:text-6xl"
        >
          Encuentra el hogar que estás buscando
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="max-w-xl text-balance text-base text-background/80 sm:text-lg"
        >
          Explora proyectos de vivienda, recibe asesoría personalizada de nuestra asesora virtual y avanza con un
          asesor humano cuando estés listo.
        </motion.p>

        <motion.form
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.15 }}
          onSubmit={handleSubmit}
          className="mt-2 flex w-full max-w-xl flex-col gap-2 rounded-3xl bg-background/95 p-2 shadow-2xl sm:flex-row"
        >
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Busca por ciudad o nombre del proyecto"
              className="border-none pl-10 text-foreground shadow-none focus-visible:ring-0"
            />
          </div>
          <Button type="submit" size="lg" className="shrink-0">
            Buscar proyectos
          </Button>
        </motion.form>
      </Container>
    </section>
  )
}
