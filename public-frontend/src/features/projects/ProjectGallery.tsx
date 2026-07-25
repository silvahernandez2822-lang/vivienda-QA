import { useState } from 'react'

import { cn } from '@/utils/cn'

export function ProjectGallery({ images, name }: { images: string[]; name: string }) {
  const [active, setActive] = useState(0)
  if (images.length === 0) return null

  return (
    <div className="flex flex-col gap-3">
      <div className="aspect-[16/9] w-full overflow-hidden rounded-3xl bg-muted">
        <img src={images[active]} alt={`${name} - foto ${active + 1}`} className="h-full w-full object-cover" />
      </div>
      {images.length > 1 && (
        <div className="flex gap-2 overflow-x-auto pb-1">
          {images.map((image, index) => (
            <button
              key={image}
              type="button"
              onClick={() => setActive(index)}
              className={cn(
                'h-16 w-24 shrink-0 overflow-hidden rounded-xl border-2 transition-all',
                active === index ? 'border-primary' : 'border-transparent opacity-70 hover:opacity-100',
              )}
            >
              <img src={image} alt={`${name} - miniatura ${index + 1}`} className="h-full w-full object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
