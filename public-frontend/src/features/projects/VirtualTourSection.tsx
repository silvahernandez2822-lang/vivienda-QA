import { View } from 'lucide-react'

import { Button } from '@/components/ui/button'

export function VirtualTourSection({ tourUrls }: { tourUrls: string[] }) {
  if (tourUrls.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 rounded-2xl border border-dashed border-border bg-muted/30 px-6 py-10 text-center">
        <View className="h-8 w-8 text-muted-foreground" />
        <p className="text-sm text-muted-foreground">
          El recorrido virtual 360° de este proyecto estará disponible próximamente.
        </p>
      </div>
    )
  }

  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {tourUrls.map((url, index) => (
        <Button key={url} asChild variant="secondary" size="lg" className="justify-start">
          <a href={url} target="_blank" rel="noopener noreferrer">
            <View className="h-4 w-4" />
            Recorrido virtual {tourUrls.length > 1 ? index + 1 : ''}
          </a>
        </Button>
      ))}
    </div>
  )
}
