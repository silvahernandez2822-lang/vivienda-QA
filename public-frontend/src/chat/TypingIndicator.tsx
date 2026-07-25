import { motion } from 'framer-motion'

import { ChatAvatar } from '@/chat/ChatAvatar'

export function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className="flex items-end gap-2"
    >
      <ChatAvatar size="sm" />
      <div className="relative flex items-center gap-1 rounded-2xl bg-bubble-in px-4 py-3">
        <span className="h-2 w-2 animate-typing rounded-full bg-bubble-in-foreground/50 [animation-delay:-0.3s]" />
        <span className="h-2 w-2 animate-typing rounded-full bg-bubble-in-foreground/50 [animation-delay:-0.15s]" />
        <span className="h-2 w-2 animate-typing rounded-full bg-bubble-in-foreground/50" />
      </div>
    </motion.div>
  )
}
