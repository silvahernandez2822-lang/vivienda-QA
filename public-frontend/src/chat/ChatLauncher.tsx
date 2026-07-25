import { AnimatePresence, motion } from 'framer-motion'
import { MessageCircle } from 'lucide-react'

import { useChat } from '@/hooks/useChat'

export function ChatLauncher() {
  const { isOpen, toggleChat, reachedAdvisorStage } = useChat()

  return (
    <AnimatePresence>
      {!isOpen && (
        <motion.button
          type="button"
          onClick={toggleChat}
          aria-label="Abrir chat con asesor virtual"
          initial={{ opacity: 0, scale: 0.6 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.6 }}
          whileTap={{ scale: 0.92 }}
          className="fixed bottom-6 right-6 z-50 flex h-14 w-14 items-center justify-center rounded-full bg-primary text-primary-foreground shadow-2xl"
        >
          {reachedAdvisorStage && (
            <span className="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-success text-[10px] font-bold text-success-foreground">
              ✓
            </span>
          )}
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary/40" />
          <MessageCircle className="relative h-6 w-6" />
        </motion.button>
      )}
    </AnimatePresence>
  )
}
