import { Sparkles } from 'lucide-react'

import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { cn } from '@/utils/cn'

export function ChatAvatar({ size = 'md', online }: { size?: 'sm' | 'md' | 'lg'; online?: boolean }) {
  const sizeClass = size === 'lg' ? 'h-12 w-12' : size === 'sm' ? 'h-7 w-7' : 'h-9 w-9'
  return (
    <div className="relative shrink-0">
      <Avatar className={cn(sizeClass, 'bg-gradient-to-br from-primary to-blue-400')}>
        <AvatarFallback className="bg-transparent text-white">
          <Sparkles className={size === 'lg' ? 'h-6 w-6' : 'h-4 w-4'} />
        </AvatarFallback>
      </Avatar>
      {online && (
        <span className="absolute -bottom-0.5 -right-0.5 block h-2.5 w-2.5 rounded-full border-2 border-background bg-success" />
      )}
    </div>
  )
}
