import { Download } from 'lucide-react'

import { Button } from '@/components/ui/button'

export function BrochureButton({ brochureUrl }: { brochureUrl: string | null | undefined }) {
  if (!brochureUrl) return null

  return (
    <Button asChild variant="outline" size="lg" className="w-full">
      <a href={brochureUrl} target="_blank" rel="noopener noreferrer">
        <Download className="h-4 w-4" />
        Descargar brochure
      </a>
    </Button>
  )
}
