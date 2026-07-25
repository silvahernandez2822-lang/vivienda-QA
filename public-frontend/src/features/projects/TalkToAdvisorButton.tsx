import { MessageCircle } from 'lucide-react'

import { Button } from '@/components/ui/button'
import { useChat } from '@/hooks/useChat'
import { cn } from '@/utils/cn'

export function TalkToAdvisorButton({
  projectSlug,
  projectName,
  className,
}: {
  projectSlug: string
  projectName: string
  className?: string
}) {
  const { openChat, setActiveProject } = useChat()

  function handleClick() {
    setActiveProject({ slug: projectSlug, name: projectName })
    openChat()
  }

  return (
    <Button size="lg" onClick={handleClick} className={cn('w-full', className)}>
      <MessageCircle className="h-4 w-4" />
      Hablar con un asesor
    </Button>
  )
}
