import { useEffect, useRef } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { ChevronDown, WifiOff, X } from 'lucide-react'

import { ChatAvatar } from '@/chat/ChatAvatar'
import { ChatInputBar } from '@/chat/ChatInputBar'
import { ChatMessageBubble } from '@/chat/ChatMessageBubble'
import { TypingIndicator } from '@/chat/TypingIndicator'
import { useChat } from '@/hooks/useChat'
import { useIsMobile } from '@/hooks/useMediaQuery'

export function ChatPanel() {
  const {
    isOpen,
    isConnecting,
    isSending,
    isOffline,
    error,
    messages,
    closeChat,
    sendMessage,
    retryLastMessage,
    dismissError,
  } = useChat()
  const isMobile = useIsMobile()
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!isOpen) return
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, isSending, isOpen])

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          role="dialog"
          aria-label="Chat con asesor virtual"
          initial={isMobile ? { y: '100%' } : { opacity: 0, y: 24, scale: 0.97 }}
          animate={isMobile ? { y: 0 } : { opacity: 1, y: 0, scale: 1 }}
          exit={isMobile ? { y: '100%' } : { opacity: 0, y: 24, scale: 0.97 }}
          transition={{ duration: 0.25, ease: 'easeOut' }}
          className="fixed inset-0 z-50 flex flex-col bg-background sm:inset-auto sm:bottom-6 sm:right-6 sm:h-[640px] sm:max-h-[85vh] sm:w-[400px] sm:rounded-3xl sm:border sm:border-border/60 sm:shadow-2xl"
        >
          {/* Header */}
          <div className="flex items-center justify-between gap-3 border-b border-border/60 bg-gradient-to-r from-primary to-blue-500 px-4 py-3 text-primary-foreground sm:rounded-t-3xl">
            <div className="flex items-center gap-3">
              <ChatAvatar online />
              <div className="flex flex-col leading-tight">
                <span className="text-sm font-semibold">Sofía · Asesora virtual</span>
                <span className="text-xs text-primary-foreground/80">
                  {isConnecting ? 'Conectando...' : 'En línea'}
                </span>
              </div>
            </div>
            <button
              type="button"
              onClick={closeChat}
              aria-label="Cerrar chat"
              className="flex h-8 w-8 items-center justify-center rounded-full text-primary-foreground/90 transition-colors hover:bg-white/15"
            >
              {isMobile ? <ChevronDown className="h-5 w-5" /> : <X className="h-4 w-4" />}
            </button>
          </div>

          {isOffline && (
            <div className="flex items-center justify-center gap-2 bg-warning/10 px-4 py-2 text-xs font-medium text-warning">
              <WifiOff className="h-3.5 w-3.5" />
              Sin conexión a internet. Los mensajes se enviarán al reconectar.
            </div>
          )}

          {/* Messages */}
          <div
            ref={scrollRef}
            className="chat-scroll flex-1 space-y-3 overflow-y-auto bg-muted/20 px-3 py-4"
          >
            {isConnecting && messages.length === 0 && (
              <div className="flex h-full items-center justify-center">
                <TypingIndicator />
              </div>
            )}

            {messages.map((message) => (
              <ChatMessageBubble
                key={message.id}
                message={message}
                onRetry={message.status === 'error' ? retryLastMessage : undefined}
              />
            ))}

            {isSending && <TypingIndicator />}
          </div>

          {error && (
            <div className="flex items-center justify-between gap-2 border-t border-destructive/20 bg-destructive/5 px-4 py-2 text-xs text-destructive">
              <span>{error}</span>
              <button type="button" onClick={dismissError} className="font-medium underline">
                Cerrar
              </button>
            </div>
          )}

          <ChatInputBar disabled={isConnecting} onSend={sendMessage} />
        </motion.div>
      )}
    </AnimatePresence>
  )
}
